"""Pinecone vector database indexing"""
import os
from typing import List, Dict
from pinecone import Pinecone, ServerlessSpec
from app.core.logging import get_logger
from app.core.exceptions import VectorStoreError
from config.settings import (
    PINECONE_INDEX_NAME,
    PINECONE_DIMENSION,
    PINECONE_METRIC,
    PINECONE_CLOUD,
    PINECONE_REGION,
    AUTO_CREATE_INDEX
)
from dotenv import load_dotenv

load_dotenv()
logger = get_logger("indexer")


class PineconeIndexer:
    """Handle Pinecone index operations"""
    
    def __init__(self):
        """Initialize Pinecone client"""
        api_key = os.getenv("PINECONE_API_KEY")
        if not api_key:
            raise VectorStoreError("PINECONE_API_KEY not found in environment variables")
        
        self.pc = Pinecone(api_key=api_key)
        self.index_name = PINECONE_INDEX_NAME
        self.dimension = PINECONE_DIMENSION
        
        # Ensure index exists
        self._ensure_index_exists()
        
        # Connect to index
        self.index = self.pc.Index(self.index_name)
        logger.info(f"Connected to Pinecone index: {self.index_name}")
    
    def _ensure_index_exists(self):
        """Create index if it doesn't exist"""
        existing_indexes = [idx.name for idx in self.pc.list_indexes()]
        
        if self.index_name not in existing_indexes:
            if AUTO_CREATE_INDEX:
                logger.info(f"Creating Pinecone index: {self.index_name}")
                
                self.pc.create_index(
                    name=self.index_name,
                    dimension=self.dimension,
                    metric=PINECONE_METRIC,
                    spec=ServerlessSpec(
                        cloud=PINECONE_CLOUD,
                        region=PINECONE_REGION
                    )
                )
                logger.info(f"Index {self.index_name} created successfully")
            else:
                raise VectorStoreError(
                    f"Index {self.index_name} does not exist and AUTO_CREATE_INDEX is False"
                )
    
    def upsert_chunks(self, chunks: List[Dict]) -> int:
        """
        Upsert chunks to Pinecone
        
        Args:
            chunks: List of chunks with embeddings and metadata
            
        Returns:
            Number of vectors upserted
            
        Raises:
            VectorStoreError: If upsert fails
        """
        try:
            vectors = []
            
            for chunk in chunks:
                vector = {
                    "id": chunk["chunk_id"],
                    "values": chunk["embedding"],
                    "metadata": {
                        **chunk["metadata"],
                        "text": chunk["text"][:1000]  # Store excerpt (Pinecone metadata limit)
                    }
                }
                vectors.append(vector)
            
            # Upsert in batches of 100
            batch_size = 100
            total_upserted = 0
            
            for i in range(0, len(vectors), batch_size):
                batch = vectors[i:i + batch_size]
                self.index.upsert(vectors=batch)
                total_upserted += len(batch)
                logger.debug(f"Upserted batch {i // batch_size + 1}: {len(batch)} vectors")
            
            logger.info(f"Successfully upserted {total_upserted} vectors to Pinecone")
            return total_upserted
        
        except Exception as e:
            raise VectorStoreError(f"Failed to upsert vectors: {str(e)}")
    
    def delete_by_document(self, document_name: str) -> bool:
        """
        Delete all vectors for a specific document
        
        Args:
            document_name: Name of the document file
            
        Returns:
            True if successful
            
        Raises:
            VectorStoreError: If deletion fails
        """
        try:
            logger.info(f"Deleting vectors for document: {document_name}")
            
            # Delete by metadata filter
            self.index.delete(filter={"pdf_name": document_name})
            
            logger.info(f"Successfully deleted vectors for {document_name}")
            return True
        
        except Exception as e:
            raise VectorStoreError(f"Failed to delete vectors for {pdf_name}: {str(e)}")
    
    def get_index_stats(self) -> Dict:
        """
        Get statistics about the index
        
        Returns:
            Dictionary with index statistics
        """
        try:
            stats = self.index.describe_index_stats()
            
            return {
                "total_vectors": stats.total_vector_count,
                "dimension": stats.dimension,
                "index_fullness": stats.index_fullness
            }
        
        except Exception as e:
            logger.error(f"Failed to get index stats: {str(e)}")
            return {
                "total_vectors": 0,
                "dimension": self.dimension,
                "index_fullness": 0.0
            }
    
    def vector_exists(self, vector_id: str) -> bool:
        """
        Check if a vector exists in the index
        
        Args:
            vector_id: ID of the vector
            
        Returns:
            True if vector exists
        """
        try:
            result = self.index.fetch(ids=[vector_id])
            return vector_id in result.vectors
        except Exception:
            return False
