import chromadb
from sentence_transformers import SentenceTransformer
import uuid
import logging

logger = logging.getLogger(__name__)

class VectorDB:
    def __init__(self):
        # In-memory Chroma client for demonstration
        self.chroma_client = chromadb.Client()
        self.collection = self.chroma_client.get_or_create_collection(name="shea_memory")
        try:
            self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        except Exception as e:
            logger.error(f"Error loading SentenceTransformer: {str(e)}")
            self.encoder = None

    def add_memory(self, content: str, metadata: dict):
        try:
            if not self.encoder:
                return
            embeddings = self.encoder.encode([content]).tolist()
            doc_id = str(uuid.uuid4())
            self.collection.add(
                embeddings=embeddings,
                documents=[content],
                metadatas=[metadata],
                ids=[doc_id]
            )
            logger.info(f"Memory added: {doc_id}")
        except Exception as e:
            logger.error(f"Failed to add memory: {str(e)}")

    def search_similar(self, query: str, n_results: int = 3):
        try:
            if not self.encoder:
                return []
            query_embedding = self.encoder.encode([query]).tolist()
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=n_results
            )
            
            if not results['documents']:
                return []
                
            return [
                {
                    "content": doc,
                    "metadata": meta
                }
                for doc, meta in zip(results['documents'][0], results['metadatas'][0])
            ]
        except Exception as e:
            logger.error(f"Failed to search similar: {str(e)}")
            return []

vector_db = VectorDB()
