"""Match result data model."""

from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class RecommendationType(str, Enum):
    """Recommendation categories."""
    
    STRONG_FIT = "Strong Fit"
    GOOD_FIT = "Good Fit"
    WEAK_FIT = "Weak Fit"


class MatchResult(BaseModel):
    """Match result model containing scores and analysis."""
    
    id: str = Field(..., description="Unique match identifier")
    resume_id: str = Field(..., description="Resume ID")
    job_id: str = Field(..., description="Job ID")
    
    # Scores (0-100)
    overall_score: float = Field(..., ge=0, le=100, description="Overall match score")
    skill_match_score: float = Field(..., ge=0, le=100, description="Skills match score")
    experience_match_score: float = Field(..., ge=0, le=100, description="Experience match score")
    education_match_score: float = Field(..., ge=0, le=100, description="Education match score")
    role_similarity_score: float = Field(..., ge=0, le=100, description="Role similarity score")
    
    # Analysis
    missing_skills: list[str] = Field(default_factory=list, description="Skills missing from resume")
    strengths: str = Field(..., description="Candidate strengths summary")
    recommendation: RecommendationType = Field(..., description="Hiring recommendation")
    
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Match timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "match_789",
                "resume_id": "resume_456",
                "job_id": "job_123",
                "overall_score": 85.5,
                "skill_match_score": 90.0,
                "experience_match_score": 85.0,
                "education_match_score": 80.0,
                "role_similarity_score": 88.0,
                "missing_skills": ["AWS", "Kubernetes"],
                "strengths": "Strong Python and FastAPI experience with proven track record...",
                "recommendation": "Strong Fit",
                "created_at": "2024-01-13T12:05:00"
            }
        }
