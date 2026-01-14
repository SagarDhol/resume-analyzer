"""Match result request/response schemas."""

from datetime import datetime
from pydantic import BaseModel, Field

from app.models.match import RecommendationType


class MatchResponse(BaseModel):
    """Schema for match result response."""
    
    id: str
    resume_id: str
    job_id: str
    overall_score: float
    skill_match_score: float
    experience_match_score: float
    education_match_score: float
    role_similarity_score: float
    missing_skills: list[str]
    strengths: str
    recommendation: RecommendationType
    created_at: datetime
    
    class Config:
        from_attributes = True


class MatchListResponse(BaseModel):
    """Schema for match list response (ranked by score)."""
    
    matches: list[MatchResponse]
    total: int


class MatchDetailResponse(BaseModel):
    """Detailed match response including job and resume info."""
    
    match: MatchResponse
    job_title: str
    resume_filename: str
