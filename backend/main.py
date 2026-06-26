import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from config import settings
from routers import upload, session, interview, report

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Candidate Screening API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api/resume", tags=["resume"])
app.include_router(session.router, prefix="/api/session", tags=["session"])
app.include_router(interview.router, prefix="/api/interview", tags=["interview"])
app.include_router(report.router, prefix="/api/report", tags=["report"])

from rag.ingestion import ingest_knowledge_base

@app.on_event("startup")
async def startup_event():
    # Auto-ingest knowledge base on startup
    ingest_knowledge_base()

@app.get("/")
def read_root():
    return {"message": "Welcome to Candidate Screening API"}
