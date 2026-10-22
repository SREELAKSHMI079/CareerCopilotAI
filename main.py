import re
import os
import time


from pypdf import PdfReader
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from database import engine, Base, SessionLocal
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
from rag.rag_service import get_skill_guidance

from jd_service import analyze_job_description
from resume_skill_service import extract_resume_skills
from job_matching import match_job_skills
from job_score import calculate_job_match_score
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind=engine)
app=FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


@app.post("/register")
def register_user(user: UserCreate):
    db=SessionLocal()
    new_user=User(
        full_name=user.full_name,
        email=user.email,
        password_hash=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {
        "message":"REGISTRATION SUCCESSFULL"
    }
@app.post("/login")
def login_user(user: OAuth2PasswordRequestForm = Depends()):
    db=SessionLocal()
    existing_user = db.query(User).filter(User.email == user.username).first()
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
def get_current_user(token: str = Depends(oauth2_scheme)):
    email = verify_access_token(token)

    db = SessionLocal()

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
    token: str = Depends(oauth2_scheme)
):
    email = verify_access_token(token)

    db = SessionLocal()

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
    file_path = os.path.join(
    UPLOAD_DIR,
    f"{existing_user.id}_{file.filename}"
)
    with open(file_path, "wb") as buffer:
        buffer.write(file.file.read())
        reader = PdfReader(file_path)
        resume_text = ""
        for page in reader.pages:
            text = page.extract_text()
            if text:
                resume_text += text+"\n"
        new_resume = Resume(
            user_id=existing_user.id,
            filename=file.filename,
            file_path=file_path,
            resume_text=resume_text
        )
        db.add(new_resume)
        db.commit()
        db.refresh(new_resume)

            
    return {
        "message": "Resume uploaded successfully",
        "resume_id": new_resume.id,
        "filename": new_resume.filename,
        "text_length": len(resume_text)
    }

@app.post("/resume/analyze/{resume_id}")
def analyze_resume(
    resume_id: int,
    request: ResumeAnalysisRequest,
    token: str = Depends(oauth2_scheme)
):
    email = verify_access_token(token)

    db = SessionLocal()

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

    resume_text = resume.resume_text.lower()
    found_skills=[]
    for skill in required_skills:
        skill_pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(skill_pattern, resume_text):
            found_skills.append(skill)
    missing_skills = []
    for skill in required_skills:
        if skill not in found_skills:
            missing_skills.append(skill)
    recommendations = []
    for skill in missing_skills:
        recommendations.append(f"Consider learning {skill} to improve your chances for the {target_role} role.")
    rag_guidance = {}

    for skill in missing_skills:
        rag_guidance[skill] = get_skill_guidance(skill)

    ai_analysis = (
        "Your resume has been analyzed against the selected target role. "
        "The skill analysis above highlights the technologies already present "
        "in your resume and the skills that could strengthen your profile. "
        "AI-generated detailed recommendations will be available when the "
        "AI service is available."
    )

    return {
        "resume_id": resume.id,
        "filename": resume.filename,
        "text_length": len(resume.resume_text),
        "target_role": target_role,
        "required_skills": required_skills,
        "found_skills": found_skills,
        "missing_skills": missing_skills,
        "recommendations": recommendations,
        "ai_analysis": ai_analysis,
        "rag_guidance": rag_guidance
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

        # 1. Extract skills from resume
        print("[Job Match] Starting resume skill extraction...")
        start = time.perf_counter()

        resume_analysis = extract_resume_skills(
            resume.resume_text
        )

        print(
            f"[Job Match] Resume extraction took "
            f"{time.perf_counter() - start:.2f}s"
        )

        if isinstance(resume_analysis, dict) and "error" in resume_analysis:
            raise HTTPException(
                status_code=503,
                detail=resume_analysis["error"]
            )

        resume_skills = resume_analysis.skills

        # 2. Extract skills from job description
        print("[Job Match] Starting job description analysis...")
        start = time.perf_counter()

        job_analysis = analyze_job_description(
            request.job_description
        )

        print(
            f"[Job Match] Job description analysis took "
            f"{time.perf_counter() - start:.2f}s"
        )

        if isinstance(job_analysis, dict) and "error" in job_analysis:
            raise HTTPException(
                status_code=503,
                detail=job_analysis["error"]
            )

        required_skills = job_analysis.required_skills
        preferred_skills = job_analysis.preferred_skills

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

        rag_guidance = {}

        for skill in missing_skills[:3]:
            print(f"[Job Match] Getting RAG guidance for: {skill}")
            start = time.perf_counter()

            try:
                rag_guidance[skill] = get_skill_guidance(skill)

                print(
                    f"[Job Match] RAG for {skill} took "
                    f"{time.perf_counter() - start:.2f}s"
                )
            except Exception as e:
                print(f"[Job Match] RAG failed for {skill}: {e}")
                rag_guidance[skill] = (
                    "Learning guidance is temporarily unavailable."
                )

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
            "rag_guidance": rag_guidance
        }

    finally:
        db.close()
