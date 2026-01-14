"""Custom exception classes for the application."""

from typing import Any, Optional


class BaseAppException(Exception):
    """Base exception for all application exceptions."""
    
    def __init__(self, message: str, status_code: int = 500, details: Optional[Any] = None):
        self.message = message
        self.status_code = status_code
        self.details = details
        super().__init__(self.message)


class JobNotFoundException(BaseAppException):
    """Raised when a job is not found."""
    
    def __init__(self, job_id: str):
        super().__init__(
            message=f"Job with ID '{job_id}' not found",
            status_code=404,
            details={"job_id": job_id}
        )


class ResumeNotFoundException(BaseAppException):
    """Raised when a resume is not found."""
    
    def __init__(self, resume_id: str):
        super().__init__(
            message=f"Resume with ID '{resume_id}' not found",
            status_code=404,
            details={"resume_id": resume_id}
        )


class MatchNotFoundException(BaseAppException):
    """Raised when a match result is not found."""
    
    def __init__(self, match_id: str):
        super().__init__(
            message=f"Match result with ID '{match_id}' not found",
            status_code=404,
            details={"match_id": match_id}
        )


class InvalidFileTypeException(BaseAppException):
    """Raised when an invalid file type is uploaded."""
    
    def __init__(self, filename: str, allowed_types: list[str]):
        super().__init__(
            message=f"Invalid file type for '{filename}'. Allowed types: {', '.join(allowed_types)}",
            status_code=400,
            details={"filename": filename, "allowed_types": allowed_types}
        )


class FileProcessingException(BaseAppException):
    """Raised when file processing fails."""
    
    def __init__(self, filename: str, error: str):
        super().__init__(
            message=f"Failed to process file '{filename}': {error}",
            status_code=500,
            details={"filename": filename, "error": error}
        )


class VectorStoreException(BaseAppException):
    """Raised when vector store operations fail."""
    
    def __init__(self, operation: str, error: str):
        super().__init__(
            message=f"Vector store operation '{operation}' failed: {error}",
            status_code=500,
            details={"operation": operation, "error": error}
        )


class LLMException(BaseAppException):
    """Raised when LLM operations fail."""
    
    def __init__(self, operation: str, error: str):
        super().__init__(
            message=f"LLM operation '{operation}' failed: {error}",
            status_code=500,
            details={"operation": operation, "error": error}
        )


class AuthenticationException(BaseAppException):
    """Raised when authentication fails."""
    
    def __init__(self, message: str = "Invalid API key"):
        super().__init__(
            message=message,
            status_code=401,
            details={"error": "authentication_failed"}
        )
