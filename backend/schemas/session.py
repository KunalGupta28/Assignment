from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class ResumeUploadResponse(BaseModel):
    extracted_skills: Dict[str, Any]
    resume_text: str

class SessionCreate(BaseModel):
    role: str
    candidate_name: Optional[str] = None
    resume_text: str
    extracted_skills: Dict[str, Any]

class SessionResponse(BaseModel):
    id: str
    role: str
    candidate_name: Optional[str]
    status: str
