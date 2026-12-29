import os

import pytest

import database
import main
from models import Resume


def make_pdf(text="Python and SQL developer"):
    stream = b"BT /F1 12 Tf 50 700 Td (" + text.encode() + b") Tj ET"
    objects = [
        b"<</Type/Catalog/Pages 2 0 R>>",
        b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
        b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R"
        b"/Resources<</Font<</F1 5 0 R>>>>>>",
        b"<</Length %d>>stream\n" % len(stream) + stream + b"\nendstream",
        b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>",
    ]
    pdf, offsets = b"%PDF-1.4\n", []
    for number, body in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf += b"%d 0 obj" % number + body + b"endobj\n"
    xref = len(pdf)
    pdf += b"xref\n0 6\n0000000000 65535 f \n"
    pdf += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    return pdf + b"trailer<</Size 6/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % xref


def upload(client, headers, content, name="resume.pdf", kind="application/pdf"):
    return client.post(
        "/resume/upload", headers=headers, files={"file": (name, content, kind)}
    )


def assert_nothing_saved():
    assert os.listdir(main.UPLOAD_DIR) == []
    with database.SessionLocal() as db:
        assert db.query(Resume).count() == 0


def test_small_pdf_is_saved_and_read(client, auth):
    content = make_pdf()
    response = upload(client, auth(), content)
    assert response.status_code == 200
    assert response.json()["filename"] == "resume.pdf"
    with database.SessionLocal() as db:
        resume = db.get(Resume, response.json()["resume_id"])
        assert "Python and SQL developer" in resume.resume_text
        with open(resume.file_path, "rb") as saved:
            assert saved.read() == content


def test_same_filename_does_not_overwrite(client, auth):
    headers = auth()
    upload(client, headers, make_pdf("First"))
    upload(client, headers, make_pdf("Second"))
    assert len(os.listdir(main.UPLOAD_DIR)) == 2


def test_path_in_filename_stays_in_upload_folder(client, auth):
    assert upload(client, auth(), make_pdf(), name="x/../../evil.pdf").status_code == 200
    assert len(os.listdir(main.UPLOAD_DIR)) == 1


@pytest.mark.parametrize(
    "content, kind, status",
    [
        (b"hello", "text/plain", 400),
        (b"", "application/pdf", 400),
        (b"junk" * 5000, "application/pdf", 400),
        (make_pdf(""), "application/pdf", 400),
        (b"x" * (main.MAX_UPLOAD_BYTES + 1), "application/pdf", 413),
    ],
    ids=["not-pdf", "empty", "corrupt", "no-text", "too-large"],
)
def test_bad_files_are_rejected_and_not_saved(client, auth, content, kind, status):
    response = upload(client, auth(), content, kind=kind)
    assert response.status_code == status
    assert isinstance(response.json()["detail"], str)
    assert_nothing_saved()


def test_file_is_removed_if_database_save_fails(client, auth, monkeypatch):
    headers = auth()

    def fail(self):
        raise RuntimeError("database down")

    with monkeypatch.context() as patch:
        patch.setattr(main.Session, "commit", fail)
        assert upload(client, headers, make_pdf()).status_code == 500
    assert_nothing_saved()


def test_upload_requires_login(client):
    assert upload(client, {}, make_pdf()).status_code == 401


def test_cannot_analyze_another_users_resume(client, auth):
    resume_id = upload(client, auth(), make_pdf()).json()["resume_id"]
    response = client.post(
        f"/resume/analyze/{resume_id}",
        headers=auth("other@example.com"),
        json={"target_role": "Data Scientist"},
    )
    assert response.status_code == 404


def test_resume_list_is_private_and_newest_first(client, auth):
    headers = auth()
    upload(client, headers, make_pdf(), name="first.pdf")
    upload(client, headers, make_pdf(), name="second.pdf")

    resumes = client.get("/resumes", headers=headers).json()
    assert [item["filename"] for item in resumes] == ["second.pdf", "first.pdf"]
    assert set(resumes[0]) == {"id", "filename", "uploaded_at"}
    assert resumes[0]["uploaded_at"].endswith("Z")

    assert client.get("/resumes", headers=auth("other@example.com")).json() == []
    assert client.get("/resumes").status_code == 401
