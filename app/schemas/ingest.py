"""Pydantic schemas for ingestion endpoints"""
from typing import List, Dict, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class IngestionStatus(BaseModel):
    """Status of a single PDF ingestion"""
    filename: str
    status: str = Field(..., description="success, failed, skipped")
    chunks_created: Optional[int] = None
    error: Optional[str] = None


class IngestionResponse(BaseModel):
    """Response from ingestion endpoints"""
    status: str = Field(..., description="Overall status: success, partial, failed")
    message: str
    new_files: List[str] = Field(default_factory=list, description="Newly ingested files")
    updated_files: List[str] = Field(default_factory=list, description="Updated files")
    failed_files: List[str] = Field(default_factory=list, description="Files that failed to process")
    total_chunks: int = Field(..., description="Total chunks created/updated")
    processing_time: float = Field(..., description="Processing time in seconds")
    details: Optional[List[IngestionStatus]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "status": "success",
                "message": "Successfully processed 3 PDF files",
                "new_files": ["new_policy.pdf"],
                "updated_files": ["safety_manual.pdf"],
                "failed_files": [],
                "total_chunks": 145,
                "processing_time": 12.5,
                "details": [
                    {
                        "filename": "new_policy.pdf",
                        "status": "success",
                        "chunks_created": 45,
                        "error": None
                    }
                ]
            }
        }


class IngestionStateEntry(BaseModel):
    """Entry in the ingestion state file"""
    filename: str
    file_hash: str
    last_ingested: datetime
    chunks_count: int
    file_size_bytes: int


class IngestionState(BaseModel):
    """Complete ingestion state"""
    files: Dict[str, IngestionStateEntry] = Field(default_factory=dict)
    last_updated: datetime = Field(default_factory=datetime.now)
