"""Document retriever for semantic search"""
from typing import List, Dict, Optional
from app.core.logging import get_logger
from app.retrieval.vector_store import VectorStore
from app.ingestion.embeddings import EmbeddingGenerator
from config.settings import TOP_K_RESULTS, SIMILARITY_THRESHOLD

logger = get_logger("retriever")


class DocumentRetriever:
    """Retrieve relevant documents for queries"""
    
    def __init__(self):
        """Initialize retriever with vector store and embedder"""
        self.vector_store = VectorStore()
        self.embedder = EmbeddingGenerator()
        logger.info("DocumentRetriever initialized")
    
    def retrieve(
        self,
        query: str,
        top_k: int = TOP_K_RESULTS,
        filter: Optional[Dict] = None,
        min_score: float = SIMILARITY_THRESHOLD
    ) -> List[Dict]:
        """
        Retrieve relevant documents for a query
        
        Args:
            query: User's question
            top_k: Number of results to return
            filter: Optional metadata filter (e.g., specific PDF)
            min_score: Minimum similarity score threshold
            
        Returns:
            List of relevant document chunks with metadata
        """
        logger.info(f"Retrieving documents for query: {query[:100]}...")
        
        # Generate query embedding
        query_embedding = self.embedder.generate_query_embedding(query)
        
        # Query vector store
        results = self.vector_store.query(
            query_embedding=query_embedding,
            top_k=top_k,
            filter=filter,
            include_metadata=True
        )
        
        # Filter by minimum score (only filter if score is very low)
        filtered_results = [
            result for result in results
            if result["score"] >= min_score
        ]
        
        # If filtering removed everything, return top results anyway
        if not filtered_results and results:
            logger.warning(f"All results below threshold {min_score}, returning top results anyway")
            filtered_results = results[:3]  # Return top 3 at least
        
        logger.info(
            f"Retrieved {len(filtered_results)} documents "
            f"(filtered from {len(results)} with min_score={min_score})"
        )
        
        return filtered_results
    
    def format_context(self, results: List[Dict]) -> str:
        """
        Format retrieved documents into context string for LLM
        
        Args:
            results: List of retrieved documents
            
        Returns:
            Formatted context string
        """
        if not results:
            return ""
        
        context_parts = []
        
        for i, result in enumerate(results, 1):
            metadata = result.get("metadata", {})
            text = metadata.get("text", "")
            pdf_name = metadata.get("pdf_name", "Unknown")
            page = metadata.get("page", "Unknown")
            
            context_parts.append(
                f"[Document {i}] (Source: {pdf_name}, Page: {page})\n{text}\n"
            )
        
        return "\n---\n".join(context_parts)
    
    def get_sources(self, results: List[Dict]) -> List[Dict]:
        """
        Extract source information from results
        
        Args:
            results: List of retrieved documents
            
        Returns:
            List of source dictionaries for citation
        """
        sources = []
        
        for result in results:
            metadata = result.get("metadata", {})
            
            source = {
                "pdf_name": metadata.get("pdf_name", "Unknown"),
                "page": metadata.get("page", 0),
                "chunk_id": result.get("id", ""),
                "similarity_score": round(result.get("score", 0.0), 3),
                "text_excerpt": metadata.get("text", "")[:200]  # First 200 chars
            }
            sources.append(source)
        
        return sources
