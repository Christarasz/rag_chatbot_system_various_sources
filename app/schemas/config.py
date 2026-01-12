"""Pydantic schemas for configuration endpoints"""
from typing import Optional
from pydantic import BaseModel, Field


class PromptConfigRequest(BaseModel):
    """Request to update prompt configuration"""
    system_prompt: Optional[str] = Field(None, min_length=10, description="Custom system prompt")
    user_prompt_template: Optional[str] = Field(None, description="Custom user prompt template")
    rag_prompt_template: Optional[str] = Field(None, description="Custom RAG prompt template")
    domain: Optional[str] = Field(None, description="Domain identifier (default, shipping, legal, hr)")

    class Config:
        json_schema_extra = {
            "example": {
                "system_prompt": "You are a shipping company assistant...",
                "user_prompt_template": "Based on company procedures, answer: {question}",
                "domain": "shipping"
            }
        }


class PromptConfigResponse(BaseModel):
    """Response from prompt configuration update"""
    status: str
    message: str
    current_config: dict


class SystemConfigResponse(BaseModel):
    """Response with current system configuration"""
    pinecone_index: str
    embedding_model: str
    llm_model: str
    chunk_size: int
    chunk_overlap: int
    top_k_results: int
    total_documents: int
    total_chunks: int
