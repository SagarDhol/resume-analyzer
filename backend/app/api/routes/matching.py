"""Resume matching endpoints."""

from fastapi import APIRouter, HTTPException
from typing import List

from app.models.job import Job
from app.models.resume import Resume
from app.schemas.match_schemas import MatchResponse, MatchListResponse, MatchDetailResponse
from app.storage.json_db import jobs_db, resumes_db, matches_db
from app.services.matching_service import matching_service
from app.core.exceptions import JobNotFoundException, ResumeNotFoundException, MatchNotFoundException
from app.core.logging import logger

router = APIRouter(prefix="/api/v1", tags=["Matching"])


@router.post("/jobs/{job_id}/resumes/{resume_id}/match", response_model=MatchResponse, status_code=201)
async def match_resume(job_id: str, resume_id: str):
    """
    Trigger matching for a resume against a job.
    
    Args:
        job_id: Job identifier
        resume_id: Resume identifier
        
    Returns:
        Match result
        
    Raises:
        HTTPException: If job or resume not found
    """
    # Get job
    job_data = jobs_db.get(job_id)
    if not job_data:
        raise JobNotFoundException(job_id)
    
    # Get resume
    resume_data = resumes_db.get(resume_id)
    if not resume_data:
        raise ResumeNotFoundException(resume_id)
    
    # Verify resume belongs to job
    if resume_data["job_id"] != job_id:
        raise HTTPException(
            status_code=400,
            detail=f"Resume {resume_id} does not belong to job {job_id}"
        )
    
    # Create model objects
    job = Job(**job_data)
    resume = Resume(**resume_data)
    
    # Perform matching
    match_result = matching_service.match_resume_to_job(job, resume)
    
    # Save match result
    matches_db.create(match_result.id, match_result.model_dump())
    
    logger.info(f"Created match: {match_result.id}")
    
    return MatchResponse(**match_result.model_dump())


@router.get("/matches/{match_id}", response_model=MatchDetailResponse)
async def get_match(match_id: str):
    """
    Get a match result by ID.
    
    Args:
        match_id: Match identifier
        
    Returns:
        Match result with details
        
    Raises:
        HTTPException: If match not found
    """
    match_data = matches_db.get(match_id)
    
    if not match_data:
        raise MatchNotFoundException(match_id)
    
    # Get associated job and resume for context
    job_data = jobs_db.get(match_data["job_id"])
    resume_data = resumes_db.get(match_data["resume_id"])
    
    return MatchDetailResponse(
        match=MatchResponse(**match_data),
        job_title=job_data["title"] if job_data else "Unknown",
        resume_filename=resume_data["filename"] if resume_data else "Unknown"
    )


@router.get("/jobs/{job_id}/matches", response_model=MatchListResponse)
async def list_matches(job_id: str):
    """
    List all matches for a job, ranked by score.
    
    Args:
        job_id: Job identifier
        
    Returns:
        Ranked list of matches
        
    Raises:
        HTTPException: If job not found
    """
    # Verify job exists
    job_data = jobs_db.get(job_id)
    if not job_data:
        raise JobNotFoundException(job_id)
    
    # Find matches for this job
    job_matches = matches_db.find(lambda m: m.get("job_id") == job_id)
    
    # Sort by overall score (descending)
    sorted_matches = sorted(job_matches, key=lambda m: m.get("overall_score", 0), reverse=True)
    
    match_responses = [MatchResponse(**match) for match in sorted_matches]
    
    return MatchListResponse(
        matches=match_responses,
        total=len(match_responses)
    )
