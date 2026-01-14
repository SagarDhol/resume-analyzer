"""File storage utilities for resume uploads."""

import os
import shutil
from pathlib import Path
from typing import BinaryIO

from app.config import settings
from app.core.exceptions import InvalidFileTypeException, FileProcessingException
from app.core.logging import logger


class FileStorage:
    """Handles file storage operations for uploaded resumes."""
    
    ALLOWED_EXTENSIONS = {".pdf", ".docx"}
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    def __init__(self):
        """Initialize file storage."""
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
    
    def validate_file(self, filename: str, file_size: int) -> None:
        """
        Validate file type and size.
        
        Args:
            filename: Name of the file
            file_size: Size of the file in bytes
            
        Raises:
            InvalidFileTypeException: If file type is not allowed
            FileProcessingException: If file size exceeds limit
        """
        file_ext = Path(filename).suffix.lower()
        
        if file_ext not in self.ALLOWED_EXTENSIONS:
            raise InvalidFileTypeException(
                filename=filename,
                allowed_types=list(self.ALLOWED_EXTENSIONS)
            )
        
        if file_size > self.MAX_FILE_SIZE:
            raise FileProcessingException(
                filename=filename,
                error=f"File size ({file_size} bytes) exceeds maximum allowed size ({self.MAX_FILE_SIZE} bytes)"
            )
    
    def save_file(self, file: BinaryIO, filename: str, job_id: str, resume_id: str) -> str:
        """
        Save uploaded file to storage.
        
        Args:
            file: File object to save
            filename: Original filename
            job_id: Associated job ID
            resume_id: Unique resume ID
            
        Returns:
            Path to saved file
            
        Raises:
            FileProcessingException: If file save fails
        """
        try:
            # Create job-specific directory
            job_dir = self.upload_dir / job_id
            job_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate unique filename
            file_ext = Path(filename).suffix.lower()
            new_filename = f"{resume_id}{file_ext}"
            file_path = job_dir / new_filename
            
            # Save file
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file, buffer)
            
            logger.info(f"Saved file: {file_path}")
            return str(file_path)
            
        except Exception as e:
            logger.error(f"Failed to save file {filename}: {str(e)}")
            raise FileProcessingException(
                filename=filename,
                error=str(e)
            )
    
    def delete_file(self, file_path: str) -> None:
        """
        Delete a file from storage.
        
        Args:
            file_path: Path to file to delete
        """
        try:
            path = Path(file_path)
            if path.exists():
                path.unlink()
                logger.info(f"Deleted file: {file_path}")
        except Exception as e:
            logger.error(f"Failed to delete file {file_path}: {str(e)}")
    
    def delete_job_files(self, job_id: str) -> None:
        """
        Delete all files associated with a job.
        
        Args:
            job_id: Job ID
        """
        try:
            job_dir = self.upload_dir / job_id
            if job_dir.exists():
                shutil.rmtree(job_dir)
                logger.info(f"Deleted job directory: {job_dir}")
        except Exception as e:
            logger.error(f"Failed to delete job directory for {job_id}: {str(e)}")


# Global file storage instance
file_storage = FileStorage()
