import uuid
import datetime
import json
from sqlalchemy import Column, String, DateTime, Text
from database import Base

class Session(Base):
    __tablename__ = "sessions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    candidate_name = Column(String, nullable=True)
    role = Column(String, nullable=False)
    resume_text = Column(Text, nullable=False)
    extracted_skills = Column(Text, nullable=False) # Store as JSON string
    status = Column(String, default="started") # started, in_progress, completed
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
