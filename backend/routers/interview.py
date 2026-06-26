from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession
from database import get_db
from models.session import Session
from models.interview import Question, Answer
from schemas.interview import QuestionResponse, AnswerSubmit, InterviewStatus
from rag.retriever import get_retriever
from services.question_generator import generate_questions, generate_adaptive_question
from services.answer_evaluator import evaluate_answer
import json

router = APIRouter()

@router.post("/start", response_model=QuestionResponse)
def start_interview(session_id: str, db: DBSession = Depends(get_db)):
    # Get session
    session = db.query(Session).filter(Session.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    if session.status == "completed":
        raise HTTPException(status_code=400, detail="Interview already completed")

    # Check if questions already exist
    existing_questions = db.query(Question).filter(Question.session_id == session_id).order_by(Question.order_index).all()
    if existing_questions:
        # Return the first unanswered question
        for q in existing_questions:
            if not db.query(Answer).filter(Answer.question_id == q.id).first():
                return q
        raise HTTPException(status_code=400, detail="All questions answered")

    # Generate questions
    try:
        skills = json.loads(session.extracted_skills)
        # Dynamic RAG Query based on skills and role
        query_str = f"Technical concepts for {session.role} involving {', '.join(skills.get('skills', []))}"
        
        context_chunks = get_retriever().retrieve(query=query_str, role=session.role)
        questions_data = generate_questions(role=session.role, resume_skills=skills, context_chunks=context_chunks)
        
        db_questions = []
        for q_data in questions_data:
            db_question = Question(
                session_id=session_id,
                question_text=q_data["question_text"],
                rag_chunks_used=q_data["rag_chunks_used"],
                order_index=q_data["order_index"]
            )
            db.add(db_question)
            db_questions.append(db_question)
            
        session.status = "in_progress"
        db.commit()
        
        return db_questions[0]
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to generate questions: {str(e)}")

@router.post("/answer", response_model=dict) # Returns next question or completed status
def submit_answer(payload: AnswerSubmit, db: DBSession = Depends(get_db)):
    # Check question
    question = db.query(Question).filter(Question.id == payload.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
        
    # Evaluate answer
    feedback = evaluate_answer(question.question_text, payload.answer_text)
    
    # Store answer
    db_answer = Answer(
        question_id=payload.question_id,
        session_id=payload.session_id,
        answer_text=payload.answer_text,
        llm_feedback=feedback
    )
    db.add(db_answer)
    db.commit()
    
    # Count how many answers have been submitted so far
    answered_count = db.query(Answer).filter(Answer.session_id == payload.session_id).count()
    
    # Check if there are subsequent questions remaining
    has_remaining = db.query(Question).filter(
        Question.session_id == payload.session_id,
        Question.order_index > question.order_index
    ).first() is not None
    
    # Adaptive questioning: after every 2 answers (e.g. answered_count % 2 == 0),
    # generate a dynamic follow-up probing weak areas and insert as the next question.
    if answered_count % 2 == 0 and has_remaining:
        try:
            # Shift all subsequent questions' order_index by 1 to make room for follow-up
            db.query(Question).filter(
                Question.session_id == payload.session_id,
                Question.order_index > question.order_index
            ).update({Question.order_index: Question.order_index + 1})
            db.commit()
            
            # Fetch session
            session = db.query(Session).filter(Session.id == payload.session_id).first()
            skills = json.loads(session.extracted_skills)
            
            # Fetch Q&A history
            qas = db.query(Question, Answer).join(Answer, Question.id == Answer.question_id).filter(
                Question.session_id == payload.session_id
            ).order_by(Question.order_index).all()
            
            qa_history = []
            for q_obj, a_obj in qas:
                qa_history.append({
                    "question": q_obj.question_text,
                    "answer": a_obj.answer_text,
                    "feedback": a_obj.llm_feedback
                })
            
            # Formulate RAG query using the latest feedback or overall context
            query_str = f"Technical concepts for {session.role} involving {', '.join(skills.get('skills', []))}"
            context_chunks = get_retriever().retrieve(query=query_str, role=session.role)
            
            # Generate adaptive follow-up question
            adaptive_q_data = generate_adaptive_question(
                role=session.role,
                resume_skills=skills,
                qa_history=qa_history,
                context_chunks=context_chunks
            )
            
            # Insert adaptive question as the next question
            new_question = Question(
                session_id=payload.session_id,
                question_text=adaptive_q_data["question_text"],
                rag_chunks_used=json.dumps([c["id"] for c in context_chunks]),
                order_index=question.order_index + 1
            )
            db.add(new_question)
            db.commit()
            print(f"[InterviewRouter] Generated adaptive question: {new_question.question_text[:100]}...")
        except Exception as e:
            # Rollback and log, but do not fail the interview flow. We will fallback to the existing next question.
            db.rollback()
            print(f"[InterviewRouter] Failed to inject adaptive question: {e}")
            
    # Get next question
    next_question = db.query(Question).filter(
        Question.session_id == payload.session_id,
        Question.order_index > question.order_index
    ).order_by(Question.order_index).first()
    
    if next_question:
        return {"status": "next_question", "question": {"id": next_question.id, "question_text": next_question.question_text, "order_index": next_question.order_index}}
    else:
        # Complete session
        session = db.query(Session).filter(Session.id == payload.session_id).first()
        session.status = "completed"
        db.commit()
        return {"status": "completed"}

@router.get("/status/{session_id}", response_model=InterviewStatus)
def get_status(session_id: str, db: DBSession = Depends(get_db)):
    session = db.query(Session).filter(Session.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    total_q = db.query(Question).filter(Question.session_id == session_id).count()
    answered_q = db.query(Answer).filter(Answer.session_id == session_id).count()
    
    return InterviewStatus(
        session_id=session_id,
        current_question_index=answered_q + 1 if answered_q < total_q else total_q,
        total_questions=total_q,
        is_completed=session.status == "completed"
    )
