import os
import uuid
from io import BytesIO

from pypdf import PdfReader
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import engine, Base, SessionLocal, get_db
import models

from models import User, Resume

from schemas import (
    UserCreate,
    UserLogin,
    ResumeAnalysisRequest,
    JobAnalysisRequest
)

from auth import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token
)

from role_skills import ROLE_SKILLS
from ai_service import analyze_resume_with_ai
from gemini_client import run_parallel
from rag.rag_service import get_skill_guidance

from jd_service import analyze_job_description
from resume_skill_service import extract_resume_skills
from job_matching import match_job_skills, text_mentions_skill
from job_score import calculate_job_match_score
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind=engine)
app=FastAPI()

LOCAL_ORIGINS = (
    "http://localhost:5173,http://127.0.0.1:5173,"
    "http://localhost:5174,http://127.0.0.1:5174"
)


def get_cors_origins():
    """Frontend addresses from CORS_ORIGINS, separated by commas."""
    origins = os.getenv("CORS_ORIGINS") or LOCAL_ORIGINS
    # Browsers send origins without a trailing slash
    return [
        origin.strip().rstrip("/")
        for origin in origins.split(",") if origin.strip()
    ]


app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_GUIDANCE_SKILLS = 3
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def extract_pdf_text(content: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(content))
        pages = [page.extract_text() or "" for page in reader.pages]
    except Exception:
        # pypdf raises many different error types for damaged files
        raise HTTPException(
            status_code=400,
            detail="This PDF could not be read. It may be damaged or password-protected."
        )

    # PostgreSQL text columns cannot store NUL characters
    text = "\n".join(page for page in pages if page).replace("\x00", "")

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="No text was found in this PDF. Scanned resumes are not supported."
        )

    return text


@app.post("/register")
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    email_taken = HTTPException(
        status_code=409,
        detail="An account with this email already exists"
    )

    if db.query(User).filter(func.lower(User.email) == user.email).first():
        raise email_taken

    new_user=User(
        full_name=user.full_name,
        email=user.email,
        password_hash=hash_password(user.password)
    )

    db.add(new_user)
    try:
        db.commit()
    except IntegrityError:
        # Another request registered the same email after the check above
        db.rollback()
        raise email_taken

    return {
        "message":"REGISTRATION SUCCESSFULL"
    }
@app.post("/login")
def login_user(
    user: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    email = user.username.strip().lower()
    existing_user = db.query(User).filter(func.lower(User.email) == email).first()
    if existing_user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )
    if not verify_password(
        user.password,
        existing_user.password_hash
    ):
        raise HTTPException(status_code=401,detail="Invalid email or password"
        )
    access_token=create_access_token(data={"sub": existing_user.email})
    return {
        "access_token":access_token,
        "token_type":"bearer"
    }
@app.get("/me")
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    email = verify_access_token(token)

    existing_user = db.query(User).filter(
        User.email == email
    ).first()


    if existing_user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return {
        "full_name": existing_user.full_name,
        "email": existing_user.email
    }
@app.post("/resume/upload")
def upload_resume(
    file: UploadFile = File(...),
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    email = verify_access_token(token)

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    content = file.file.read(MAX_UPLOAD_BYTES + 1)

    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Resume must be 10 MB or smaller"
        )

    # Read the PDF before saving anything, so bad files leave nothing behind
    resume_text = extract_pdf_text(content)

    # A unique name on disk means an upload never replaces an earlier one
    file_path = os.path.join(
        UPLOAD_DIR,
        f"{existing_user.id}_{uuid.uuid4().hex}.pdf"
    )

    try:
        with open(file_path, "xb") as buffer:
            buffer.write(content)

        new_resume = Resume(
            user_id=existing_user.id,
            filename=file.filename,
            file_path=file_path,
            resume_text=resume_text
        )
        db.add(new_resume)
        db.commit()
    except Exception:
        db.rollback()
        # Remove only the file this request created
        if os.path.exists(file_path):
            os.remove(file_path)
        raise

    db.refresh(new_resume)

    return {
        "message": "Resume uploaded successfully",
        "resume_id": new_resume.id,
        "filename": new_resume.filename,
        "text_length": len(resume_text)
    }

@app.get("/resumes")
def list_resumes(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    email = verify_access_token(token)

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    resumes = db.query(
        Resume.id, Resume.filename, Resume.uploaded_at
    ).filter(
        Resume.user_id == existing_user.id
    ).order_by(Resume.id.desc()).all()

    return [
        {
            "id": resume.id,
            "filename": resume.filename,
            # Stored as UTC without a timezone, so mark it for the browser
            "uploaded_at": (
                resume.uploaded_at.isoformat() + "Z"
                if resume.uploaded_at else None
            )
        }
        for resume in resumes
    ]


def guidance_tasks(skills):
    return {
        skill: lambda skill=skill: get_skill_guidance(skill)
        for skill in skills[:MAX_GUIDANCE_SKILLS]
    }


def guidance_fields(results, errors):
    return {
        "rag_guidance": {
            skill: guidance["text"] for skill, guidance in results.items()
        },
        # Empty when the knowledge base has nothing about the skill
        "guidance_sources": {
            skill: guidance["sources"] for skill, guidance in results.items()
        },
        "guidance_errors": {
            skill: error.message for skill, error in errors.items()
        }
    }


@app.post("/resume/analyze/{resume_id}")
def analyze_resume(
    resume_id: int,
    request: ResumeAnalysisRequest,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    email = verify_access_token(token)

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    resume = db.query(models.Resume).filter(models.Resume.id == resume_id,
        models.Resume.user_id == existing_user.id
    ).first()

    if resume is None:
        raise HTTPException(
            status_code=404,
            detail="No resume found"
        )
    target_role = request.target_role
    if target_role not in ROLE_SKILLS:
        raise HTTPException(
            status_code=400,
            detail="Invalid target role"
        )
    required_skills = ROLE_SKILLS[target_role]

    # Give the connection back before the slow AI calls
    db.close()

    resume_text = resume.resume_text or ""
    found_skills=[]
    for skill in required_skills:
        if text_mentions_skill(resume_text, skill):
            found_skills.append(skill)
    missing_skills = []
    for skill in required_skills:
        if skill not in found_skills:
            missing_skills.append(skill)
    recommendations = []
    for skill in missing_skills:
        recommendations.append(f"Consider learning {skill} to improve your chances for the {target_role} role.")

    analysis_key = "__analysis__"
    results, errors = run_parallel({
        analysis_key: lambda: analyze_resume_with_ai(resume_text, target_role),
        **guidance_tasks(missing_skills)
    })
    ai_analysis = results.pop(analysis_key, None)
    ai_error = errors.pop(analysis_key, None)

    return {
        "resume_id": resume.id,
        "filename": resume.filename,
        "text_length": len(resume_text),
        "target_role": target_role,
        "required_skills": required_skills,
        "found_skills": found_skills,
        "missing_skills": missing_skills,
        "recommendations": recommendations,
        # None when the AI call failed; ai_error then says why
        "ai_analysis": ai_analysis,
        "ai_error": ai_error.message if ai_error else None,
        **guidance_fields(results, errors)
    }


@app.post("/job/analyze")
def analyze_job(
    request: JobAnalysisRequest,
    token: str = Depends(oauth2_scheme)
):
    email = verify_access_token(token)
    db = SessionLocal()

    try:
        existing_user = db.query(User).filter(
            User.email == email
        ).first()

        if existing_user is None:
            raise HTTPException(
                status_code=401,
                detail="User not found"
            )

        # Find the user's resume
        resume = db.query(Resume).filter(
            Resume.id == request.resume_id,
            Resume.user_id == existing_user.id
        ).first()

        if resume is None:
            raise HTTPException(
                status_code=404,
                detail="No resume found"
            )

        if not resume.resume_text:
            raise HTTPException(
                status_code=400,
                detail="Resume does not contain extracted text"
            )

        # Give the connection back before the slow AI calls
        db.close()

        # 1-2. Extract skills from the resume and job description together
        analyses, errors = run_parallel({
            "resume": lambda: extract_resume_skills(resume.resume_text),
            "job": lambda: analyze_job_description(request.job_description)
        })

        for error in errors.values():
            raise HTTPException(
                status_code=error.status_code,
                detail=error.message
            )

        resume_skills = analyses["resume"].skills
        required_skills = analyses["job"].required_skills
        preferred_skills = analyses["job"].preferred_skills

        if not required_skills and not preferred_skills:
            raise HTTPException(
                status_code=422,
                detail="No skills were found in this job description, so it cannot be scored."
            )

        # 3. Match resume skills with job description
        skill_match = match_job_skills(
            resume_skills,
            required_skills,
            preferred_skills
        )

        # 4. Calculate match score
        matched_required = len(
            skill_match["matched_required_skills"]
        )
        total_required = len(required_skills)

        matched_preferred = len(
            skill_match["matched_preferred_skills"]
        )
        total_preferred = len(preferred_skills)

        match_score = calculate_job_match_score(
            matched_required,
            total_required,
            matched_preferred,
            total_preferred
        )

        # 5. Generate RAG guidance for up to 3 missing skills
        missing_skills = (
            skill_match["missing_required_skills"]
            + skill_match["missing_preferred_skills"]
        )

        results, errors = run_parallel(guidance_tasks(missing_skills))

        # 6. Return complete job analysis
        return {
            "resume_id": resume.id,
            "filename": resume.filename,
            "match_score": match_score,
            "resume_skills": resume_skills,
            "required_skills": required_skills,
            "preferred_skills": preferred_skills,
            "matched_required_skills":
                skill_match["matched_required_skills"],
            "missing_required_skills":
                skill_match["missing_required_skills"],
            "matched_preferred_skills":
                skill_match["matched_preferred_skills"],
            "missing_preferred_skills":
                skill_match["missing_preferred_skills"],
            **guidance_fields(results, errors)
        }

    finally:
        db.close()
