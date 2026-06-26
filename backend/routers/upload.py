from fastapi import APIRouter, UploadFile, File, HTTPException
from services.resume_parser import parse_resume_pdf, extract_metadata_from_resume
from schemas.session import ResumeUploadResponse

router = APIRouter()

@router.post("/upload", response_model=ResumeUploadResponse)
async def upload_resume(file: UploadFile = File(...)):
    if not file.filename.endswith((".pdf", ".txt")):
        raise HTTPException(status_code=400, detail="Only PDF or TXT files are supported")
    
    try:
        content = await file.read()
        text = parse_resume_pdf(content)
        skills = extract_metadata_from_resume(text)
        return ResumeUploadResponse(extracted_skills=skills, resume_text=text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing resume: {str(e)}")

@router.get("/roles")
def get_roles():
    return {
        "roles": [
            "AI/ML Engineer",
            "Backend Engineer",
            "Data Scientist",
            "Applied ML Engineer"
        ]
    }
