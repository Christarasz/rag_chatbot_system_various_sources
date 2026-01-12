"""Tests for ingestion pipeline"""
import pytest
from pathlib import Path
from app.ingestion import TextChunker, StateManager


class TestTextChunker:
    """Test text chunking functionality"""
    
    def test_chunk_small_text(self):
        """Test chunking of small text"""
        chunker = TextChunker(chunk_size=100, chunk_overlap=20)
        
        pdf_data = {
            "filename": "test.pdf",
            "pages": [
                {"page_number": 1, "text": "This is a short text for testing."}
            ]
        }
        
        chunks = chunker.chunk_document(pdf_data)
        
        assert len(chunks) > 0
        assert chunks[0]["metadata"]["pdf_name"] == "test.pdf"
        assert chunks[0]["metadata"]["page"] == 1
    
    def test_chunk_statistics(self):
        """Test chunk statistics calculation"""
        chunker = TextChunker()
        
        chunks = [
            {"text": "This is chunk one"},
            {"text": "This is chunk two with more text"}
        ]
        
        stats = chunker.get_chunk_statistics(chunks)
        
        assert stats["total_chunks"] == 2
        assert stats["avg_chunk_length"] > 0


class TestStateManager:
    """Test state management functionality"""
    
    def test_file_state_update(self, tmp_path):
        """Test updating file state"""
        state_file = tmp_path / "test_state.json"
        manager = StateManager(state_file=state_file)
        
        manager.update_file_state(
            filename="test.pdf",
            file_hash="abc123",
            chunks_count=10,
            file_size=1024
        )
        
        file_info = manager.get_file_info("test.pdf")
        
        assert file_info is not None
        assert file_info["file_hash"] == "abc123"
        assert file_info["chunks_count"] == 10
    
    def test_is_file_processed(self, tmp_path):
        """Test checking if file is processed"""
        state_file = tmp_path / "test_state.json"
        manager = StateManager(state_file=state_file)
        
        # File not processed yet
        assert not manager.is_file_processed("test.pdf", "abc123")
        
        # Add file
        manager.update_file_state("test.pdf", "abc123", 10, 1024)
        
        # File now processed
        assert manager.is_file_processed("test.pdf", "abc123")
        
        # Different hash means not processed
        assert not manager.is_file_processed("test.pdf", "xyz789")
