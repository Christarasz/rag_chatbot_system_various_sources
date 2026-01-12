"""Vector store client for Pinecone"""
import os
from typing import List, Dict, Optional
from pinecone import Pinecone
from app.core.logging import get_logger
from app.core.exceptions import VectorStoreError
from config.settings import PINECONE_INDEX_NAME
from dotenv import load_dotenv

load_dotenv()
logger = get_logger("vector_store")


class VectorStore:
    """Pinecone vector store client for retrieval"""
    
    def __init__(self):
        """Initialize Pinecone connection"""
        api_key = os.getenv("PINECONE_API_KEY")
        if not api_key:
            raise VectorStoreError("PINECONE_API_KEY not found in environment variables")
        
        self.pc = Pinecone(api_key=api_key)
        self.index_name = PINECONE_INDEX_NAME
        
        try:
            self.index = self.pc.Index(self.index_name)
            logger.info(f"Connected to Pinecone index: {self.index_name}")
        except Exception as e:
            raise VectorStoreError(f"Failed to connect to index {self.index_name}: {str(e)}")
    
    def query(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filter: Optional[Dict] = None,
        include_metadata: bool = True
    ) -> List[Dict]:
        """
        Query the vector store for similar documents
        
        Args:
            query_embedding: Query vector
            top_k: Number of results to return
            filter: Optional metadata filter
            include_metadata: Whether to include metadata in results
            
        Returns:
            List of matching documents with scores and metadata
            
        Raises:
            VectorStoreError: If query fails
        """
        try:
            logger.debug(f"Querying Pinecone with top_k={top_k}")
            
            response = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                filter=filter,
                include_metadata=include_metadata
            )
            
            results = []
            for match in response.matches:
                result = {
                    "id": match.id,
                    "score": match.score,
                    "metadata": match.metadata if include_metadata else {}
                }
                results.append(result)
            
            logger.info(f"Retrieved {len(results)} results from Pinecone")
            return results
        
        except Exception as e:
            raise VectorStoreError(f"Failed to query Pinecone: {str(e)}")
    
    def get_stats(self) -> Dict:
        """
        Get statistics about the vector store
        
        Returns:
            Dictionary with statistics
        """
        try:
            stats = self.index.describe_index_stats()
            return {
                "total_vectors": stats.total_vector_count,
                "dimension": stats.dimension,
                "index_fullness": stats.index_fullness
            }
        except Exception as e:
            logger.error(f"Failed to get stats: {str(e)}")
            return {}
