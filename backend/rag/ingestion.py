import os
import chromadb
from sentence_transformers import SentenceTransformer
from config import settings

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    # A simple token/character chunker for text. 
    # In a real scenario, use tiktoken or LangChain's text splitters.
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks

def ingest_knowledge_base():
    # Initialize ChromaDB client
    chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
    
    # Check if collection exists and has data
    collection_name = "knowledge_base"
    try:
        collection = chroma_client.get_collection(name=collection_name)
        if collection.count() > 0:
            print("Knowledge base already populated. Skipping ingestion.")
            return
    except Exception:
        # Collection doesn't exist, create it
        collection = chroma_client.create_collection(name=collection_name)
    
    print("Ingesting knowledge base...")
    embedder = SentenceTransformer(settings.EMBEDDING_MODEL)
    
    kb_dir = settings.KNOWLEDGE_BASE_DIR
    if not os.path.exists(kb_dir):
        print(f"Directory {kb_dir} does not exist.")
        return

    documents = []
    embeddings = []
    metadatas = []
    ids = []
    
    chunk_id_counter = 0

    for filename in os.listdir(kb_dir):
        if filename.endswith(".txt"):
            file_path = os.path.join(kb_dir, filename)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Simple heuristic for role based on filename
            role = "General"
            if "machine_learning" in filename or "ml" in filename:
                role = "AI/ML Engineer"
            if "backend" in filename:
                role = "Backend Engineer"

            chunks = chunk_text(content, chunk_size=50, overlap=10) # Smaller chunks for testing
            
            for chunk in chunks:
                if not chunk.strip():
                    continue
                documents.append(chunk)
                metadatas.append({"role": role, "source_book": filename})
                ids.append(f"chunk_{chunk_id_counter}")
                chunk_id_counter += 1
                
    if documents:
        # Generate embeddings
        embeddings = embedder.encode(documents).tolist()
        
        # Add to Chroma
        collection.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents
        )
        print(f"Ingested {len(documents)} chunks into ChromaDB.")
    else:
        print("No documents found to ingest.")

if __name__ == "__main__":
    ingest_knowledge_base()
