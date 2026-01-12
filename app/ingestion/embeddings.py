"""Generate embeddings using OpenAI"""
import os
from typing import List, Dict
from openai import OpenAI
from app.core.logging import get_logger
from app.core.exceptions import EmbeddingError
from config.settings import EMBEDDING_MODEL
from dotenv import load_dotenv

load_dotenv()
logger = get_logger("embeddings")


class EmbeddingGenerator:
    """Generate embeddings using OpenAI API"""
    
    def __init__(self):
        """Initialize OpenAI client"""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise EmbeddingError("OPENAI_API_KEY not found in environment variables")
        
        self.client = OpenAI(api_key=api_key)
        self.model = EMBEDDING_MODEL
        logger.info(f"EmbeddingGenerator initialized with model: {self.model}")
    
    def generate_embeddings(self, chunks: List[Dict]) -> List[Dict]:
        """
        Generate embeddings for a list of chunks
        
        Args:
            chunks: List of chunk dictionaries with 'text' field
            
        Returns:
            List of chunks with added 'embedding' field
            
        Raises:
            EmbeddingError: If embedding generation fails
        """
        try:
            texts = [chunk["text"] for chunk in chunks]
            logger.info(f"Generating embeddings for {len(texts)} chunks")
            
            # OpenAI allows batch processing
            response = self.client.embeddings.create(
                model=self.model,
                input=texts
            )
            
            # Add embeddings to chunks
            for i, chunk in enumerate(chunks):
                chunk["embedding"] = response.data[i].embedding
            
            logger.info(f"Successfully generated {len(chunks)} embeddings")
            return chunks
        
        except Exception as e:
            raise EmbeddingError(f"Failed to generate embeddings: {str(e)}")
    
    def generate_query_embedding(self, query: str) -> List[float]:
        """
        Generate embedding for a single query
        
        Args:
            query: Query text
            
        Returns:
            Embedding vector
            
        Raises:
            EmbeddingError: If embedding generation fails
        """
        try:
            logger.debug(f"Generating embedding for query: {query[:50]}...")
            
            response = self.client.embeddings.create(
                model=self.model,
                input=query
            )
            
            return response.data[0].embedding
        
        except Exception as e:
            raise EmbeddingError(f"Failed to generate query embedding: {str(e)}")
    
    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of embeddings for the current model
        
        Returns:
            Embedding dimension
        """
        # text-embedding-3-small: 1536
        # text-embedding-3-large: 3072
        model_dimensions = {
            "text-embedding-3-small": 1536,
            "text-embedding-3-large": 3072,
            "text-embedding-ada-002": 1536
        }
        return model_dimensions.get(self.model, 1536)
