import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy
import pytest
from qdrant_client import QdrantClient

from rag import embeddings, rag_service, vector_store
from rag.chunking import create_chunks, get_topic, load_document


def topics():
    return create_chunks(load_document(vector_store.DOCUMENT_PATH))


def encode(chunks):
    return numpy.eye(len(chunks), 32)


def result(topic, text, score):
    return SimpleNamespace(score=score, payload={"topic": topic, "text": text})


@pytest.fixture
def search(monkeypatch):
    def _set(*results):
        monkeypatch.setattr(
            rag_service, "search_knowledge", lambda query, top_k: list(results)
        )
    return _set


def test_each_topic_is_one_chunk_with_its_heading():
    names = [get_topic(chunk) for chunk in topics()]
    assert {"PYTHON", "AWS", "AZURE", "KUBERNETES"} <= set(names)
    assert len(names) == len(set(names)) == 16
    assert all(name.isupper() for name in names)


def test_exact_topic_is_used_alone(search):
    search(
        result("AZURE", "Runs Kubernetes", 0.9),
        result("KUBERNETES", "Runs containers", 0.3),
    )
    found = rag_service.find_evidence("k8s")
    assert [item.payload["topic"] for item in found] == ["KUBERNETES"]


def test_unrelated_and_weak_results_are_dropped(search):
    search(
        result("PYTHON", "NumPy and pandas", 0.9),  # never mentions the skill
        result("AWS", "Includes EC2", 0.1),  # mentions it, but a weak match
    )
    assert rag_service.find_evidence("azure") == []
    assert rag_service.find_evidence("ec2") == []


def test_skill_covered_inside_another_topic(search):
    search(result("AWS", "Includes EC2", 0.5))
    assert len(rag_service.find_evidence("ec2")) == 1


def test_no_evidence_gives_general_guidance_without_context(search, gemini):
    search(result("PYTHON", "NumPy and pandas", 0.9))
    guidance = rag_service.get_skill_guidance("figma")
    assert guidance == {"text": "AI text", "sources": []}
    assert "NumPy" not in gemini.calls[0]["input"]


def test_index_is_built_only_when_missing():
    client = QdrantClient(":memory:")
    assert vector_store.ensure_index(client, encode) is True
    assert client.count(vector_store.COLLECTION_NAME).count == 16
    assert vector_store.ensure_index(client, encode) is False


def test_empty_index_is_rebuilt():
    client = QdrantClient(":memory:")
    vector_store.build_index(client, encode)
    client.delete(vector_store.COLLECTION_NAME, points_selector=list(range(16)))
    assert vector_store.ensure_index(client, encode) is True


def test_failed_rebuild_keeps_the_old_index():
    client = QdrantClient(":memory:")
    vector_store.build_index(client, encode)

    def broken(chunks):
        raise RuntimeError("model failed")

    with pytest.raises(RuntimeError):
        vector_store.build_index(client, broken)
    assert client.count(vector_store.COLLECTION_NAME).count == 16


def run_app_code(code):
    """Run code in a new process, with the real RAG modules instead of stubs."""
    return subprocess.run(
        [sys.executable, "-B", "-c", code],
        cwd=Path(__file__).resolve().parent.parent,
        env={**os.environ, "DATABASE_URL": "sqlite://"},
        capture_output=True,
        text=True,
    )


def test_startup_does_not_load_embedding_or_index_libraries():
    """These use most of the memory, so they must wait for the first search."""
    result = run_app_code(
        "import sys, main\n"
        "heavy = {'torch', 'transformers', 'sentence_transformers',"
        " 'onnxruntime', 'tokenizers', 'qdrant_client'}\n"
        "print('loaded:', sorted(heavy & set(sys.modules)))"
    )
    assert "loaded: []" in result.stdout, result.stderr


def test_failed_index_build_releases_the_index_for_a_retry(tmp_path):
    result = run_app_code(
        "from rag import retrieve\n"
        f"retrieve.QDRANT_PATH = {str(tmp_path / 'index')!r}\n"
        "def broken(texts): raise RuntimeError('download failed')\n"
        "retrieve.encode = broken\n"
        "for _ in range(2):\n"
        "    try: retrieve.search_knowledge('docker')\n"
        "    except RuntimeError as error: print(error)\n"
    )
    assert result.stdout.count("download failed") == 2, result.stderr


@pytest.mark.skipif(
    not os.path.exists(os.path.join(embeddings.MODEL_DIR, "onnx", "model.onnx")),
    reason="run python -m rag.vector_store to download the model",
)
def test_real_embeddings_rank_the_right_topic_first():
    vectors = embeddings.encode(topics())
    assert vectors.shape == (16, 384)
    assert numpy.allclose(numpy.linalg.norm(vectors, axis=1), 1)
    names = [get_topic(chunk) for chunk in topics()]
    for skill in ("azure", "kubernetes", "docker"):
        best = numpy.argmax(vectors @ embeddings.encode([skill])[0])
        assert names[best] == skill.upper()
