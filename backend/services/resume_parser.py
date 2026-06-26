import fitz # PyMuPDF
import re

def parse_resume_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF resume."""
    text = ""
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for page in doc:
            text += page.get_text()
    except Exception as e:
        print(f"Error parsing PDF: {e}")
        # fallback if not valid PDF (e.g. text file)
        try:
            text = file_bytes.decode('utf-8')
        except:
            pass
    return text

def extract_metadata_from_resume(text: str) -> dict:
    """
    Very basic heuristic extraction. 
    In a real system, you might use an LLM or NER model here.
    """
    text_lower = text.lower()
    
    # Common tech keywords
    tech_keywords = [
        "python", "java", "c++", "javascript", "typescript",
        "react", "next.js", "node.js", "fastapi", "flask", "django",
        "sql", "postgresql", "mysql", "mongodb", "redis",
        "docker", "kubernetes", "aws", "gcp", "azure",
        "tensorflow", "pytorch", "keras", "scikit-learn", "pandas", "numpy",
        "machine learning", "deep learning", "nlp", "computer vision", "llm"
    ]
    
    found_skills = [skill for skill in tech_keywords if skill in text_lower]
    
    # Basic experience extraction (looking for "X years")
    years_exp = "Not explicitly stated"
    exp_match = re.search(r'(\d+)\+?\s*years?(?:\s+of)?\s+experience', text_lower)
    if exp_match:
        years_exp = f"{exp_match.group(1)}+ years"
        
    return {
        "skills": found_skills,
        "years_experience": years_exp
    }
