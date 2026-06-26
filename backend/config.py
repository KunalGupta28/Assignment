from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    GEMINI_API_KEY: str = ""
    LLM_PROVIDER: str = "gemini"
    DATABASE_URL: str = "sqlite:///./interview.db"
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    KNOWLEDGE_BASE_DIR: str = "./knowledge_base"
    MAX_QUESTIONS: int = 7
    TOP_K_RETRIEVAL: int = 5

    class Config:
        env_file = ".env"

settings = Settings()
