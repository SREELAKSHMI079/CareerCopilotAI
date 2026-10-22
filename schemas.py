from pydantic import BaseModel
class UserCreate(BaseModel):
    full_name:str
    email:str
    password:str

class UserLogin(BaseModel):
    email:str
    password:str

class ResumeAnalysisRequest(BaseModel):
    target_role: str

class JobDescriptionAnalysis(BaseModel):
    required_skills: list[str]
    preferred_skills: list[str]
    responsibilities: list[str]
    qualifications: list[str]

class ResumeSkillAnalysis(BaseModel):
    skills: list[str]

class JobAnalysisRequest(BaseModel):
    resume_id: int
    job_description: str