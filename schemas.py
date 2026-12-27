import re

from pydantic import BaseModel, field_validator

EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s.]+(\.[^@\s.]+)+")
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_BYTES = 72  # bcrypt ignores anything past 72 bytes


class UserCreate(BaseModel):
    full_name:str
    email:str
    password:str

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value):
        value = value.strip()
        if not value or "\x00" in value:
            raise ValueError("Full name is required")
        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        value = value.strip().lower()
        if "\x00" in value or not EMAIL_PATTERN.fullmatch(value):
            raise ValueError("Enter a valid email address")
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < MIN_PASSWORD_LENGTH:
            raise ValueError(
                f"Password must be at least {MIN_PASSWORD_LENGTH} characters"
            )
        if len(value.encode("utf-8")) > MAX_PASSWORD_BYTES:
            raise ValueError(
                f"Password must be at most {MAX_PASSWORD_BYTES} bytes"
            )
        if "\x00" in value:
            raise ValueError("Password contains an invalid character")
        return value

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

    @field_validator("job_description")
    @classmethod
    def validate_job_description(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Job description is required")
        return value
