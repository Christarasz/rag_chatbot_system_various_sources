"""Pydantic schemas for chat requests and responses"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    question: str = Field(..., min_length=1, max_length=1000, description="User's question")
    session_id: Optional[str] = Field(None, description="Session ID for conversation memory")
    use_memory: bool = Field(False, description="Use conversation memory for context")
    custom_system_prompt: Optional[str] = Field(None, description="Optional custom system prompt")
    top_k: Optional[int] = Field(None, ge=1, le=10, description="Number of results to retrieve")
    include_sources: bool = Field(True, description="Include source citations in response")

    class Config:
        json_schema_extra = {
            "example": {
                "question": "What are the safety procedures for cargo handling?",
                "session_id": None,
                "use_memory": False,
                "custom_system_prompt": None,
                "top_k": 5,
                "include_sources": True
            }
        }


class SourceDocument(BaseModel):
    """Model for source document metadata"""
    pdf_name: str
    page: int
    chunk_id: str
    similarity_score: float
    text_excerpt: str = Field(..., max_length=200, description="Excerpt from the source")


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    answer: str = Field(..., description="Generated answer")
    sources: Optional[List[SourceDocument]] = Field(None, description="Source documents used")
    context_found: bool = Field(..., description="Whether relevant context was found")
    model_used: str = Field(..., description="LLM model used for generation")
    session_id: Optional[str] = Field(None, description="Session ID for this conversation")

    class Config:
        json_schema_extra = {
            "example": {
                "answer": "According to the safety manual, cargo handling requires...",
                "sources": [
                    {
                        "pdf_name": "safety_manual.pdf",
                        "page": 12,
                        "chunk_id": "safety_manual_12_1",
                        "similarity_score": 0.89,
                        "text_excerpt": "Cargo handling procedures require proper protective equipment..."
                    }
                ],
                "context_found": True,
                "model_used": "gpt-4o-mini",
                "session_id": "abc123..."
            }
        }


class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    detail: Optional[str] = None
    code: Optional[str] = None
