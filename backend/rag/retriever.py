import chromadb
from sentence_transformers import SentenceTransformer
from config import settings

class Retriever:
    def __init__(self):
        self.chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        self.collection = self.chroma_client.get_or_create_collection(name="knowledge_base")
        self.embedder = SentenceTransformer(settings.EMBEDDING_MODEL)

    def retrieve(self, query: str, role: str, top_k: int = settings.TOP_K_RETRIEVAL) -> list[dict]:
        query_embedding = self.embedder.encode([query]).tolist()
        
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=top_k,
        )
        
        retrieved_chunks = []
        if results['documents'] and len(results['documents']) > 0:
            docs = results['documents'][0]
            metas = results['metadatas'][0]
            ids = results['ids'][0]
            
            for doc, meta, chunk_id in zip(docs, metas, ids):
                retrieved_chunks.append({
                    "id": chunk_id,
                    "text": doc,
                    "metadata": meta
                })
                
        return retrieved_chunks

# Lazy singleton — only created when first needed (after ingestion has run)
_retriever_instance = None

def get_retriever() -> Retriever:
    global _retriever_instance
    if _retriever_instance is None:
        _retriever_instance = Retriever()
    return _retriever_instance

