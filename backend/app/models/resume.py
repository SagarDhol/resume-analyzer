"""Resume data model."""

from datetime import datetime
from pydantic import BaseModel, Field


class Resume(BaseModel):
    """Resume model."""
    
    id: str = Field(..., description="Unique resume identifier")
    job_id: str = Field(..., description="Associated job ID")
    filename: str = Field(..., description="Original filename")
    file_path: str = Field(..., description="Path to stored file")
    extracted_text: str = Field(..., description="Extracted text content")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Upload timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "resume_456",
                "job_id": "job_123",
                "filename": "john_doe_resume.pdf",
                "file_path": "/data/uploads/job_123/resume_456.pdf",
                "extracted_text": "John Doe\\nSenior Python Developer...",
                "created_at": "2024-01-13T12:00:00"
            }
        }
