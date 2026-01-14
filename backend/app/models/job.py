"""Job data model."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class WeightageConfig(BaseModel):
    """Weightage configuration for scoring different aspects."""
    
    skills: float = Field(default=0.4, ge=0, le=1, description="Weight for skills matching (0-1)")
    experience: float = Field(default=0.3, ge=0, le=1, description="Weight for experience matching (0-1)")
    education: float = Field(default=0.2, ge=0, le=1, description="Weight for education matching (0-1)")
    role_similarity: float = Field(default=0.1, ge=0, le=1, description="Weight for role similarity (0-1)")
    
    def validate_weights(self) -> bool:
        """Ensure weights sum to 1.0."""
        total = self.skills + self.experience + self.education + self.role_similarity
        return abs(total - 1.0) < 0.01  # Allow small floating point errors


class Job(BaseModel):
    """Job posting model."""
    
    id: str = Field(..., description="Unique job identifier")
    title: str = Field(..., min_length=1, max_length=200, description="Job title")
    description: str = Field(..., min_length=10, description="Detailed job description")
    required_skills: list[str] = Field(default_factory=list, description="Required skills")
    preferred_skills: list[str] = Field(default_factory=list, description="Preferred skills")
    min_experience_years: int = Field(default=0, ge=0, description="Minimum years of experience")
    required_education: str = Field(default="", description="Required education level")
    location: Optional[str] = Field(default=None, description="Job location")
    weightage: WeightageConfig = Field(default_factory=WeightageConfig, description="Scoring weightage")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "job_123",
                "title": "Senior Python Developer",
                "description": "Looking for an experienced Python developer...",
                "required_skills": ["Python", "FastAPI", "PostgreSQL"],
                "preferred_skills": ["Docker", "AWS"],
                "min_experience_years": 5,
                "required_education": "Bachelors in Computer Science",
                "location": "Remote",
                "weightage": {
                    "skills": 0.4,
                    "experience": 0.3,
                    "education": 0.2,
                    "role_similarity": 0.1
                }
            }
        }
