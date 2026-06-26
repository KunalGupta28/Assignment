from google import genai
from config import settings
import traceback

client = genai.Client(api_key=settings.GEMINI_API_KEY)

MODEL_NAME = "gemini-2.0-flash"

def evaluate_answer(question: str, answer: str) -> str:
    """Evaluates an answer and provides a brief insight."""
    
    prompt = f"""
    You are an expert technical interviewer. Evaluate the candidate's answer to the following question.
    
    Question: {question}
    Candidate's Answer: {answer}
    
    Provide a very brief (1-2 sentences) insight or feedback on the answer.
    Was it correct? Was it missing any key concepts? Be constructive.
    """
    
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        feedback = response.text.strip()
        print(f"[AnswerEvaluator] Feedback generated: {feedback[:200]}")
        return feedback
    except Exception as e:
        print(f"[AnswerEvaluator] ERROR evaluating answer: {e}")
        traceback.print_exc()
        return "Feedback could not be generated."
