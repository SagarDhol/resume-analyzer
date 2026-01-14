"""Resume request/response schemas."""

from datetime import datetime
from pydantic import BaseModel, Field


class ResumeResponse(BaseModel):
    """Schema for resume response."""
    
    id: str
    job_id: str
    filename: str
    file_path: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class ResumeListResponse(BaseModel):
    """Schema for resume list response."""
    
    resumes: list[ResumeResponse]
    total: int
