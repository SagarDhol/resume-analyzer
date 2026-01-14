"""Resume upload and management endpoints."""

import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List

from app.models.resume import Resume
from app.schemas.resume_schemas import ResumeResponse, ResumeListResponse
from app.storage.json_db import jobs_db, resumes_db
from app.storage.file_storage import file_storage
from app.utils.document_parser import document_parser
from app.vectorstore.embeddings import embedding_service
from app.vectorstore.faiss_store import vector_store_manager
from app.core.exceptions import JobNotFoundException
from app.core.logging import logger

router = APIRouter(prefix="/api/v1/jobs", tags=["Resumes"])


@router.post("/{job_id}/resumes", response_model=ResumeResponse, status_code=201)
async def upload_resume(job_id: str, file: UploadFile = File(...)):
    """
    Upload a resume for a job.
    
    Args:
        job_id: Job identifier
        file: Resume file (PDF or DOCX)
        
    Returns:
        Created resume
        
    Raises:
        HTTPException: If job not found or file processing fails
    """
    # Verify job exists
    job_data = jobs_db.get(job_id)
    if not job_data:
        raise JobNotFoundException(job_id)
    
    # Generate resume ID
    resume_id = f"resume_{uuid.uuid4().hex[:12]}"
    
    # Validate file
    file_storage.validate_file(file.filename, file.size if hasattr(file, 'size') else 0)
    
    # Save file
    file_path = file_storage.save_file(file.file, file.filename, job_id, resume_id)
    
    # Extract text
    extracted_text = document_parser.parse_document(file_path)
    
    # Create resume object
    resume = Resume(
        id=resume_id,
        job_id=job_id,
        filename=file.filename,
        file_path=file_path,
        extracted_text=extracted_text
    )
    
    # Save to database
    resumes_db.create(resume_id, resume.model_dump())
    
    # Generate and store embedding
    try:
        embedding = embedding_service.encode(extracted_text)
        vector_store = vector_store_manager.get_store(job_id, embedding_service.embedding_dim)
        vector_store.add_embedding(resume_id, embedding)
        logger.info(f"Added resume embedding to vector store: {resume_id}")
    except Exception as e:
        logger.error(f"Failed to add embedding for resume {resume_id}: {str(e)}")
        # Continue even if embedding fails
    
    logger.info(f"Uploaded resume: {resume_id} for job {job_id}")
    
    return ResumeResponse(**resume.model_dump())


@router.get("/{job_id}/resumes", response_model=ResumeListResponse)
async def list_resumes(job_id: str):
    """
    List all resumes for a job.
    
    Args:
        job_id: Job identifier
        
    Returns:
        List of resumes
        
    Raises:
        HTTPException: If job not found
    """
    # Verify job exists
    job_data = jobs_db.get(job_id)
    if not job_data:
        raise JobNotFoundException(job_id)
    
    # Find resumes for this job
    job_resumes = resumes_db.find(lambda r: r.get("job_id") == job_id)
    
    resume_responses = [ResumeResponse(**resume) for resume in job_resumes]
    
    return ResumeListResponse(
        resumes=resume_responses,
        total=len(resume_responses)
    )

@router.delete("/resumes/{resume_id}", status_code=204)
async def delete_resume(resume_id: str):
    """
    Delete a resume and its associated data.
    """
    resume_data = resumes_db.get(resume_id)
    if not resume_data:
        raise HTTPException(status_code=404, detail=f"Resume {resume_id} not found")
    
    # Delete from database
    resumes_db.delete(resume_id)
    
    # Delete file
    file_storage.delete_file(resume_data["file_path"])
    
    # Delete embedding from vector store
    try:
        vector_store = vector_store_manager.get_store(resume_data["job_id"])
        vector_store.remove_embedding(resume_id)
    except Exception as e:
        logger.error(f"Failed to remove embedding for resume {resume_id}: {str(e)}")
        
    # Delete associated matches
    from app.storage.json_db import matches_db
    resume_matches = matches_db.find(lambda m: m.get("resume_id") == resume_id)
    for match in resume_matches:
        matches_db.delete(match["id"])
        
    logger.info(f"Deleted resume: {resume_id}")
    return None
