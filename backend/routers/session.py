from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession
from database import get_db
from models.session import Session
from schemas.session import SessionCreate, SessionResponse
import json

router = APIRouter()

@router.post("/create", response_model=SessionResponse)
def create_session(session_data: SessionCreate, db: DBSession = Depends(get_db)):
    try:
        db_session = Session(
            candidate_name=session_data.candidate_name,
            role=session_data.role,
            resume_text=session_data.resume_text,
            extracted_skills=json.dumps(session_data.extracted_skills),
            status="started"
        )
        db.add(db_session)
        db.commit()
        db.refresh(db_session)
        return db_session
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating session: {str(e)}")
