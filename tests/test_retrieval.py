"""Tests for retrieval functionality"""
import pytest
from app.retrieval.retriever import DocumentRetriever


class TestDocumentRetriever:
    """Test document retrieval functionality"""
    
    def test_format_context(self):
        """Test context formatting"""
        retriever = DocumentRetriever()
        
        results = [
            {
                "id": "test_1_1",
                "score": 0.95,
                "metadata": {
                    "text": "This is test content from page 1",
                    "pdf_name": "test.pdf",
                    "page": 1
                }
            },
            {
                "id": "test_2_1",
                "score": 0.87,
                "metadata": {
                    "text": "This is test content from page 2",
                    "pdf_name": "test.pdf",
                    "page": 2
                }
            }
        ]
        
        context = retriever.format_context(results)
        
        assert "test.pdf" in context
        assert "Page: 1" in context
        assert "Page: 2" in context
        assert "This is test content" in context
    
    def test_get_sources(self):
        """Test source extraction"""
        retriever = DocumentRetriever()
        
        results = [
            {
                "id": "test_1_1",
                "score": 0.95,
                "metadata": {
                    "text": "This is test content",
                    "pdf_name": "test.pdf",
                    "page": 1
                }
            }
        ]
        
        sources = retriever.get_sources(results)
        
        assert len(sources) == 1
        assert sources[0]["pdf_name"] == "test.pdf"
        assert sources[0]["page"] == 1
        assert sources[0]["similarity_score"] == 0.95
