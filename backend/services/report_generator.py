from google import genai
from config import settings
import traceback

client = genai.Client(api_key=settings.GEMINI_API_KEY)

MODEL_NAME = "gemini-2.0-flash"

def generate_summary(qa_pairs: list[dict]) -> str:
    """Generates an overall summary of the interview session."""
    
    qa_text = ""
    for i, pair in enumerate(qa_pairs):
        qa_text += f"Q{i+1}: {pair['question']}\nA{i+1}: {pair['answer']}\nFeedback: {pair['feedback']}\n\n"
        
    prompt = f"""
    You are an expert technical interviewer. Review the following Q&A pairs and feedback from a candidate's interview session.
    
    Session Data:
    {qa_text}
    
    Provide a concise overall summary paragraph evaluating the candidate's performance. Highlight their strengths and areas for improvement.
    """
    
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        summary = response.text.strip()
        print(f"[ReportGenerator] Summary generated: {summary[:200]}")
        return summary
    except Exception as e:
        print(f"[ReportGenerator] ERROR generating summary: {e}")
        traceback.print_exc()
        return "Overall summary could not be generated."
