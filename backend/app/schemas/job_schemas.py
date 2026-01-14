"""Job request/response schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

from app.models.job import WeightageConfig


class JobCreate(BaseModel):
    """Schema for creating a new job."""
    
    title: str = Field(..., min_length=1, max_length=200, description="Job title")
    description: str = Field(..., min_length=10, description="Detailed job description")
    required_skills: list[str] = Field(default_factory=list, description="Required skills")
    preferred_skills: list[str] = Field(default_factory=list, description="Preferred skills")
    min_experience_years: int = Field(default=0, ge=0, description="Minimum years of experience")
    required_education: str = Field(default="", description="Required education level")
    location: Optional[str] = Field(default=None, description="Job location")
    weightage: Optional[WeightageConfig] = Field(default=None, description="Custom scoring weightage")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Senior Python Developer",
                "description": "We are looking for an experienced Python developer with strong backend skills...",
                "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
                "preferred_skills": ["AWS", "Kubernetes", "Redis"],
                "min_experience_years": 5,
                "required_education": "Bachelors in Computer Science or related field",
                "location": "Remote"
            }
        }


class JobUpdate(BaseModel):
    """Schema for updating an existing job."""
    
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, min_length=10)
    required_skills: Optional[list[str]] = None
    preferred_skills: Optional[list[str]] = None
    min_experience_years: Optional[int] = Field(None, ge=0)
    required_education: Optional[str] = None
    location: Optional[str] = None
    weightage: Optional[WeightageConfig] = None


class JobResponse(BaseModel):
    """Schema for job response."""
    
    id: str
    title: str
    description: str
    required_skills: list[str]
    preferred_skills: list[str]
    min_experience_years: int
    required_education: str
    location: Optional[str]
    weightage: WeightageConfig
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class JobListResponse(BaseModel):
    """Schema for paginated job list response."""
    
    jobs: list[JobResponse]
    total: int
    page: int = 1
    page_size: int = 50
