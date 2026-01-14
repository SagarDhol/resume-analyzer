"""Job management endpoints."""

import uuid
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from app.models.job import Job, WeightageConfig
from app.schemas.job_schemas import JobCreate, JobUpdate, JobResponse, JobListResponse
from app.storage.json_db import jobs_db
from app.storage.file_storage import file_storage
from app.vectorstore.faiss_store import vector_store_manager
from app.core.exceptions import JobNotFoundException
from app.core.logging import logger

router = APIRouter(prefix="/api/v1/jobs", tags=["Jobs"])


@router.post("", response_model=JobResponse, status_code=201)
async def create_job(job_data: JobCreate):
    """
    Create a new job posting.
    
    Args:
        job_data: Job creation data
        
    Returns:
        Created job
    """
    # Generate job ID
    job_id = f"job_{uuid.uuid4().hex[:12]}"
    
    # Set default weightage if not provided
    weightage = job_data.weightage or WeightageConfig()
    
    # Create job object
    job = Job(
        id=job_id,
        title=job_data.title,
        description=job_data.description,
        required_skills=job_data.required_skills,
        preferred_skills=job_data.preferred_skills,
        min_experience_years=job_data.min_experience_years,
        required_education=job_data.required_education,
        location=job_data.location,
        weightage=weightage
    )
    
    # Save to database
    jobs_db.create(job_id, job.model_dump())
    
    logger.info(f"Created job: {job_id} - {job.title}")
    
    return JobResponse(**job.model_dump())


@router.get("", response_model=JobListResponse)
async def list_jobs(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Items per page")
):
    """
    List all jobs with pagination.
    
    Args:
        page: Page number
        page_size: Items per page
        
    Returns:
        Paginated job list
    """
    all_jobs = jobs_db.get_all()
    total = len(all_jobs)
    
    # Pagination
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    paginated_jobs = all_jobs[start_idx:end_idx]
    
    job_responses = [JobResponse(**job) for job in paginated_jobs]
    
    return JobListResponse(
        jobs=job_responses,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(job_id: str):
    """
    Get a job by ID.
    
    Args:
        job_id: Job identifier
        
    Returns:
        Job details
        
    Raises:
        HTTPException: If job not found
    """
    job_data = jobs_db.get(job_id)
    
    if not job_data:
        raise JobNotFoundException(job_id)
    
    return JobResponse(**job_data)


@router.put("/{job_id}", response_model=JobResponse)
async def update_job(job_id: str, job_update: JobUpdate):
    """
    Update a job.
    
    Args:
        job_id: Job identifier
        job_update: Update data
        
    Returns:
        Updated job
        
    Raises:
        HTTPException: If job not found
    """
    job_data = jobs_db.get(job_id)
    
    if not job_data:
        raise JobNotFoundException(job_id)
    
    # Update fields
    update_dict = job_update.model_dump(exclude_unset=True)
    job_data.update(update_dict)
    job_data["updated_at"] = datetime.utcnow().isoformat()
    
    # Save updated job
    jobs_db.update(job_id, job_data)
    
    logger.info(f"Updated job: {job_id}")
    
    return JobResponse(**job_data)


@router.delete("/{job_id}", status_code=204)
async def delete_job(job_id: str):
    """
    Delete a job and all associated data.
    
    Args:
        job_id: Job identifier
        
    Raises:
        HTTPException: If job not found
    """
    job_data = jobs_db.get(job_id)
    
    if not job_data:
        raise JobNotFoundException(job_id)
    
    # Delete job from database
    jobs_db.delete(job_id)
    
    # Delete associated files
    file_storage.delete_job_files(job_id)
    
    # Delete vector store
    vector_store_manager.delete_store(job_id)
    
    # Delete associated resumes and matches
    from app.storage.json_db import resumes_db, matches_db
    
    # Find and delete resumes
    job_resumes = resumes_db.find(lambda r: r.get("job_id") == job_id)
    for resume in job_resumes:
        resumes_db.delete(resume["id"])
    
    # Find and delete matches
    job_matches = matches_db.find(lambda m: m.get("job_id") == job_id)
    for match in job_matches:
        matches_db.delete(match["id"])
    
    logger.info(f"Deleted job and all associated data: {job_id}")
    
    return None
