# InterviewAI by PGAGI

A production-quality, full-stack AI-powered Role-Based Candidate Screening System. This platform conducts dynamic, context-aware technical interviews using Retrieval-Augmented Generation (RAG) to ground questions in role-specific knowledge bases.

## Architecture & Tech Stack

- **Frontend:** Next.js (React), Tailwind CSS, Framer Motion, Lucide Icons.
- **Backend:** Python, FastAPI, SQLAlchemy.
- **Database:** SQLite (ORM designed for easy swap to PostgreSQL).
- **RAG & ML:** ChromaDB (Vector DB), SentenceTransformers (Embeddings), Google Gemini 1.5 Pro (LLM).
- **Other Tools:** PyMuPDF (Resume parsing).

```
[Candidate] --> [Next.js Frontend]
                      |
                      v (REST API)
              [FastAPI Backend] <--> [SQLite DB]
                      |
                      | (RAG Pipeline)
                      v
[ChromaDB] <--> [SentenceTransformers] <--> [Knowledge Base (PDFs/TXTs)]
                      |
                      v (Prompting)
             [Google Gemini API]
```

## Setup Instructions

### 1. Backend Setup

1. Open a terminal and navigate to the `backend` folder.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up your `.env` file in the `backend` directory (ensure you add your Gemini API key):
   ```env
   GEMINI_API_KEY=your_actual_key_here
   LLM_PROVIDER=gemini
   DATABASE_URL=sqlite:///./interview.db
   CHROMA_PERSIST_DIR=./chroma_db
   EMBEDDING_MODEL=all-MiniLM-L6-v2
   KNOWLEDGE_BASE_DIR=./knowledge_base
   MAX_QUESTIONS=7
   TOP_K_RETRIEVAL=5
   ```
5. Run the server:
   ```bash
   uvicorn main:app --reload
   ```
   *Note: On the first startup, the backend will automatically parse files in `knowledge_base/` and ingest them into ChromaDB if the collection is empty. This takes a few moments to download the sentence-transformer model.*

### 2. Frontend Setup

1. Open a terminal and navigate to the `frontend` folder.
2. Install dependencies:
   ```bash
   npm install
   ```
3. Ensure `.env.local` is present in the `frontend` directory:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000/api
   ```
4. Run the development server:
   ```bash
   npm run dev
   ```
5. Open [http://localhost:3000](http://localhost:3000) in your browser.

## RAG Pipeline Overview
The RAG pipeline operates in three phases:
1. **Ingestion (Startup):** Files in `/backend/knowledge_base/` are chunked (500 tokens/50 overlap) and embedded using `all-MiniLM-L6-v2`. Embeddings and text chunks are stored persistently in ChromaDB with metadata (role, source book).
2. **Retrieval (Interview Start):** When a candidate starts an interview, their extracted skills are used to formulate a semantic query. ChromaDB retrieves the top 5 most relevant chunks. These chunks are fed to the Gemini LLM along with the candidate's experience to generate highly personalized and contextually accurate technical questions.
3. **Adaptive Questioning (In-Flight):** After every 2 answers, the backend reviews the candidate's response history and AI evaluation feedback. It dynamically queries Gemini to generate a tailored follow-up question. The system automatically shifts the difficulty: scaling up for strong answers to test advanced skills, or probing fundamentals if the candidate struggled. This follow-up is inserted directly into the interview queue.

## Key Design Decisions
- **Gemini 2.0 Flash:** Chosen for fast response generation, strong instruction following, and accurate feedback generation.
- **FastAPI + SQLAlchemy:** Provides a robust, strongly typed service layer that ensures business logic is cleanly separated from API routing. The ORM allows for a seamless transition from SQLite to PostgreSQL by simply updating `DATABASE_URL`.
- **Framer Motion + Tailwind:** Used to craft a premium, dynamic, and engaging UI that stands out. Dark mode and glassmorphism elements were prioritized.

## API Endpoint Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/session/create` | Creates a new interview session |
| POST | `/api/resume/upload` | Uploads and parses candidate resume |
| GET | `/api/resume/roles` | Retrieves available roles |
| POST | `/api/interview/start` | Triggers RAG and generates questions |
| POST | `/api/interview/answer`| Submits answer and evaluates feedback |
| GET | `/api/interview/status/{id}`| Gets current progress |
| GET | `/api/report/{session_id}` | Fetches final evaluation report |

## Future Improvements
- Implement streaming for question generation to improve perceived performance.
- Support for complex file formats (e.g., DOCX).
- Switch to PostgreSQL for production deployments.
