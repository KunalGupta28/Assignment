from pydantic import BaseModel
from typing import Optional, List

class QuestionResponse(BaseModel):
    id: str
    session_id: str
    question_text: str
    order_index: int

class AnswerSubmit(BaseModel):
    session_id: str
    question_id: str
    answer_text: str

class InterviewStatus(BaseModel):
    session_id: str
    current_question_index: int
    total_questions: int
    is_completed: bool

class ReportResponse(BaseModel):
    session_id: str
    candidate_name: Optional[str]
    role: str
    total_questions: int
    qa_pairs: List[dict]
    overall_summary: str
