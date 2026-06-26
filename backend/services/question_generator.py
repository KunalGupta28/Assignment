from google import genai
from config import settings
import json
import re
import traceback

# Initialize the new Gemini client
client = genai.Client(api_key=settings.GEMINI_API_KEY)

MODEL_NAME = "gemini-2.0-flash"

def generate_questions(role: str, resume_skills: dict, context_chunks: list[dict], num_questions: int = settings.MAX_QUESTIONS) -> list[dict]:
    """Generates interview questions using Gemini based on context and resume."""
    
    context_text = "\n\n".join([f"Source ({c['metadata']['source_book']}):\n{c['text']}" for c in context_chunks])
    
    skills_str = ", ".join(resume_skills.get("skills", []))
    exp_str = resume_skills.get("years_experience", "Not explicitly stated")
    
    prompt = f"""
    You are an expert technical interviewer for the role of {role}.
    Your task is to generate {num_questions} dynamic interview questions for a candidate.
    
    Candidate Background:
    - Skills: {skills_str}
    - Experience: {exp_str}
    
    Knowledge Base Context (use this to ground your technical questions):
    {context_text}
    
    Instructions:
    1. Generate exactly {num_questions} questions.
    2. Mix conceptual questions with applied/scenario-based questions.
    3. Influence the difficulty by the candidate's experience.
    4. Reference the candidate's background where relevant (e.g., "Since you have used [Skill]...").
    5. Ensure the questions test the knowledge covered in the provided Knowledge Base Context.
    6. Return the output as a clean JSON array of objects. Each object should have:
       - "question_text": The actual question string.
       - "rationale": A brief explanation of why this question is being asked based on context or resume.
       
    Output exactly the JSON array and nothing else. Do not wrap in markdown code blocks.
    """
    
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        # Parse JSON output
        text = response.text
        print(f"[QuestionGenerator] Raw LLM response: {text[:500]}")
        # Strip markdown code blocks if any
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        
        questions_data = json.loads(text.strip())
        
        # Link back to context
        chunk_ids = [c["id"] for c in context_chunks]
        
        formatted_questions = []
        for i, q in enumerate(questions_data):
            formatted_questions.append({
                "question_text": q.get("question_text", ""),
                "rag_chunks_used": json.dumps(chunk_ids),
                "order_index": i + 1
            })
            
        print(f"[QuestionGenerator] Generated {len(formatted_questions)} questions successfully.")
        return formatted_questions
    except Exception as e:
        print(f"[QuestionGenerator] ERROR generating questions: {e}")
        traceback.print_exc()
        # Fallback question
        return [{
            "question_text": f"Can you explain your experience with {skills_str} and how it applies to the {role} role?",
            "rag_chunks_used": "[]",
            "order_index": 1
        }]

def generate_adaptive_question(role: str, resume_skills: dict, qa_history: list[dict], context_chunks: list[dict]) -> dict:
    """Generates an adaptive follow-up question based on the interview history and feedback."""
    context_text = "\n\n".join([f"Source ({c['metadata']['source_book']}):\n{c['text']}" for c in context_chunks])
    
    skills_str = ", ".join(resume_skills.get("skills", []))
    exp_str = resume_skills.get("years_experience", "Not explicitly stated")
    
    # Format Q&A history
    history_str = ""
    for i, qa in enumerate(qa_history):
        history_str += f"""
---
Q{i+1}: {qa['question']}
A{i+1}: {qa['answer']}
Feedback/Evaluation: {qa['feedback']}
"""

    prompt = f"""
    You are an expert technical interviewer for the role of {role}.
    Your task is to generate exactly ONE adaptive follow-up question for the candidate, based on their interview performance so far.
    
    Candidate Background:
    - Skills: {skills_str}
    - Experience: {exp_str}
    
    Knowledge Base Context (use this to ground your technical questions):
    {context_text}
    
    Interview History & Feedback:
    {history_str}
    
    Instructions for Adaptive Questioning:
    1. Analyze the candidate's responses and the feedback provided.
    2. Identify areas where they struggled (weakness) or where they excelled (strength).
    3. Generate a follow-up question:
       - If they showed a weakness or knowledge gap in a key concept in their history, ask a question that probes their understanding of that concept at a slightly simpler/foundational level, or asks them to clarify a specific point.
       - If they performed very well and answered correctly, scale up the difficulty by asking a more advanced, scenario-based, or architectural question related to the topic.
    4. Ensure the question tests knowledge covered in the provided Knowledge Base Context.
    5. Return the output as a clean JSON object containing:
       - "question_text": The follow-up question.
       - "rationale": A brief explanation of why this question is being asked (e.g., "Difficulty scaled up due to strong answer on Q2" or "Probing weakness in Postgresql indexing identified in Q1").
       
    Output exactly the JSON object and nothing else. Do not wrap in markdown code blocks.
    """
    
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        text = response.text
        print(f"[QuestionGenerator] Raw adaptive LLM response: {text[:500]}")
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        
        q_data = json.loads(text.strip())
        return {
            "question_text": q_data.get("question_text", ""),
            "rationale": q_data.get("rationale", "")
        }
    except Exception as e:
        print(f"[QuestionGenerator] ERROR generating adaptive question: {e}")
        traceback.print_exc()
        return {
            "question_text": f"Can you elaborate on your experience with {role} and how you've handled complex requirements in your projects?",
            "rationale": "Fallback due to LLM error"
        }

