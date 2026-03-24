import os
import chromadb
from typing import List, Dict, Any

CHROMA_DB_DIR = os.path.join(os.path.dirname(__file__), ".chroma_db")

class VectorStore:
    def __init__(self):
        # Use PersistentClient to save the vector DB to disk locally
        self.client = chromadb.PersistentClient(path=CHROMA_DB_DIR)
        
        # Use the default lightweight embedding model (all-MiniLM-L6-v2)
        from chromadb.utils import embedding_functions
        self.ef = embedding_functions.DefaultEmbeddingFunction()
        
        # Create or Get the collection for RAG
        self.collection = self.client.get_or_create_collection(
            name="government_schemes",
            embedding_function=self.ef
        )
        self._is_initialized = False
        
    def initialize_schemes(self, schemes: Dict[str, Any]):
        """Load schemes into vector DB if it is empty."""
        if self._is_initialized:
            return
            
        count = self.collection.count()
        if count == 0:
            print("🚀 ChromaDB: Ingesting schemes into vector store...")
            ids = []
            documents = []
            metadatas = []
            
            for scheme_id, data in schemes.items():
                ids.append(scheme_id)
                # Combine name and benefit into the searchable document text
                doc_text = f"Scheme Name: {data.get('name', '')}. Benefit: {data.get('benefit', '')}. Eligibility Criteria: {data.get('eligibility', '')}"
                documents.append(doc_text)
                
                # Store lightweight metadata for fast retrieval
                meta = {
                    "name": data.get("name", ""),
                }
                metadatas.append(meta)
                
            self.collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas
            )
            print(f"✅ ChromaDB: Successfully ingested {len(ids)} schemes.")
        
        self._is_initialized = True
        
    def search(self, query: str, n_results: int = 3) -> List[str]:
        """Search the vector database for schemes mathematically similar to the farmer's query."""
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        matched_ids = []
        if results and "ids" in results and results["ids"]:
            matched_ids = results["ids"][0]  # First list of IDs for the single query
            
        return matched_ids

# Singleton RAG Store
vector_store = VectorStore()
