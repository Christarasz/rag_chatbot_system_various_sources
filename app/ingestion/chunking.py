"""Text chunking strategies for document processing"""
from typing import List, Dict
from app.core.logging import get_logger
from config.settings import CHUNK_SIZE, CHUNK_OVERLAP, MIN_CHUNK_SIZE

logger = get_logger("chunking")


class TextChunker:
    """Handle text chunking with overlap"""
    
    def __init__(self, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP):
        """
        Initialize chunker
        
        Args:
            chunk_size: Maximum characters per chunk
            chunk_overlap: Characters of overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        logger.info(f"TextChunker initialized: chunk_size={chunk_size}, overlap={chunk_overlap}")
    
    def chunk_document(self, doc_data: Dict) -> List[Dict]:
        """
        Split document into chunks with metadata
        
        Args:
            doc_data: Dictionary from document loader containing file_name and text_by_page
            
        Returns:
            List of chunk dictionaries with text and metadata
        """
        # Get filename (handle both formats)
        filename = doc_data.get("file_name") or doc_data.get("filename", "unknown")
        
        # Get pages/sections data - handle multiple formats
        if "text_by_page" in doc_data:
            # Universal loader format
            pages_data = [
                {"page_number": page_num, "text": text}
                for page_num, text in doc_data["text_by_page"].items()
            ]
        elif "pages" in doc_data:
            # Old PDF format
            pages_data = doc_data["pages"]
        else:
            # Fallback: single page with all text
            pages_data = [{"page_number": 1, "text": doc_data.get("text", "")}]
        
        all_chunks = []
        chunk_counter = 0
        
        for page_data in pages_data:
            page_num = page_data["page_number"]
            text = page_data["text"]
            
            if not text or not text.strip():
                continue
            
            # Split page into chunks
            page_chunks = self._split_text(text)
            
            for chunk_text in page_chunks:
                if len(chunk_text.strip()) < MIN_CHUNK_SIZE:
                    continue
                
                chunk_counter += 1
                
                # Create safe chunk_id (remove file extension)
                base_name = filename.rsplit('.', 1)[0] if '.' in filename else filename
                
                chunk = {
                    "chunk_id": f"{base_name}_{page_num}_{chunk_counter}",
                    "text": chunk_text.strip(),
                    "metadata": {
                        "pdf_name": filename,  # Keep as pdf_name for compatibility with vector store
                        "page": page_num,
                        "chunk_index": chunk_counter,
                        "file_type": doc_data.get("file_type", "unknown")
                    }
                }
                all_chunks.append(chunk)
        
        logger.info(f"Created {len(all_chunks)} chunks from {filename}")
        return all_chunks
    
    def _split_text(self, text: str) -> List[str]:
        """
        Split text into chunks with overlap
        
        Args:
            text: Text to split
            
        Returns:
            List of text chunks
        """
        if len(text) <= self.chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            # Get chunk
            end = start + self.chunk_size
            chunk = text[start:end]
            
            # Try to break at sentence boundary if not at end
            if end < len(text):
                # Look for sentence endings
                last_period = chunk.rfind('. ')
                last_newline = chunk.rfind('\n')
                last_break = max(last_period, last_newline)
                
                if last_break > self.chunk_size * 0.5:  # At least halfway through
                    chunk = chunk[:last_break + 1]
                    end = start + last_break + 1
            
            chunks.append(chunk)
            
            # Move start position with overlap
            start = end - self.chunk_overlap
            
            # Ensure we make progress
            if start <= chunks[-1][:10].rfind(chunks[-1][0]) if len(chunks) > 0 else 0:
                start = end
        
        return chunks
    
    def get_chunk_statistics(self, chunks: List[Dict]) -> Dict:
        """
        Get statistics about the chunks
        
        Args:
            chunks: List of chunk dictionaries
            
        Returns:
            Dictionary with statistics
        """
        if not chunks:
            return {
                "total_chunks": 0,
                "avg_chunk_length": 0,
                "min_chunk_length": 0,
                "max_chunk_length": 0
            }
        
        lengths = [len(chunk["text"]) for chunk in chunks]
        
        return {
            "total_chunks": len(chunks),
            "avg_chunk_length": sum(lengths) / len(lengths),
            "min_chunk_length": min(lengths),
            "max_chunk_length": max(lengths)
        }
