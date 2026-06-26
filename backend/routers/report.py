from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession
from database import get_db
from models.session import Session
from models.interview import Question, Answer
from schemas.interview import ReportResponse
from services.report_generator import generate_summary

router = APIRouter()

@router.get("/{session_id}", response_model=ReportResponse)
def get_report(session_id: str, db: DBSession = Depends(get_db)):
    session = db.query(Session).filter(Session.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    questions = db.query(Question).filter(Question.session_id == session_id).order_by(Question.order_index).all()
    
    qa_pairs = []
    for q in questions:
        ans = db.query(Answer).filter(Answer.question_id == q.id).first()
        if ans:
            qa_pairs.append({
                "question": q.question_text,
                "answer": ans.answer_text,
                "feedback": ans.llm_feedback
            })
            
    summary = generate_summary(qa_pairs) if qa_pairs else "No answers provided."
            
    return ReportResponse(
        session_id=session.id,
        candidate_name=session.candidate_name,
        role=session.role,
        total_questions=len(questions),
        qa_pairs=qa_pairs,
        overall_summary=summary
    )
