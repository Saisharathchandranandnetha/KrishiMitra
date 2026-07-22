"""
KrishiMitra Document RAG Engine
Vector database wrapper for storing and querying official ICAR
(Indian Council of Agricultural Research) PDFs, state crop calendars,
and scientific literature.
"""
import os
import chromadb
from typing import List, Dict, Any
try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    # Handle missing PyTorch/SentenceTransformers gracefully
    class SentenceTransformer:
        def __init__(self, model_name):
            pass
        def encode(self, text):
            return [0.0] * 384


class DocumentRAG:
    """Retrieval-Augmented Generation for Official Scientific Documents."""
    def __init__(self):
        db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "chroma_db")
        os.makedirs(db_path, exist_ok=True)
        
        # Initialize persistent ChromaDB local storage
        self.chroma_client = chromadb.PersistentClient(path=db_path)
        
        # HuggingFace standard fast embedding model (384 dimensions)
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Separate collection specifically for scientific literature
        self.collection = self.chroma_client.get_or_create_collection(
            name="icar_research_docs",
            metadata={"hnsw:space": "cosine"} # Mathematical similarity space
        )
        
    def search_documents(self, query: str, top_k: int = 2) -> List[Dict[str, Any]]:
        """Mathematically searches the vector space for documents matching the query intent."""
        try:
            if self.collection.count() == 0:
                print("⚠️ ICAR Document collection is empty. Run ingestion script.")
                return []
                
            # Convert text query into numerical vector
            query_embedding = self.embedding_model.encode(query).tolist()
            
            # Fetch strictly matching paragraphs
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k
            )
            
            documents = []
            if results['documents'] and len(results['documents']) > 0:
                for i, doc in enumerate(results['documents'][0]):
                    meta = results['metadatas'][0][i]
                    documents.append({
                        "text": doc,
                        "source": meta.get("source", "ICAR Scientific Paper"),
                        "year": meta.get("year", "2024"),
                        "author": meta.get("author", "Unknown Agronomist")
                    })
            return documents
        except Exception as e:
            print(f"RAG Search Error: {e}")
            return []

# Singleton
document_rag = DocumentRAG()
