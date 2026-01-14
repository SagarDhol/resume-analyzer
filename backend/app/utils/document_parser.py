"""Document parsing utilities for PDF and DOCX files."""

import re
from pathlib import Path
from typing import Optional

from PyPDF2 import PdfReader
from docx import Document

from app.core.exceptions import FileProcessingException
from app.core.logging import logger


class DocumentParser:
    """Parses PDF and DOCX files to extract text content."""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean and normalize extracted text.
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep important punctuation
        text = re.sub(r'[^\w\s.,;:()\-@#]', '', text)
        
        # Normalize line breaks
        text = text.strip()
        
        return text
    
    @staticmethod
    def parse_pdf(file_path: str) -> str:
        """
        Extract text from PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text
            
        Raises:
            FileProcessingException: If PDF parsing fails
        """
        try:
            reader = PdfReader(file_path)
            text_parts = []
            
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
            
            if not text_parts:
                raise FileProcessingException(
                    filename=Path(file_path).name,
                    error="No text content found in PDF"
                )
            
            full_text = "\n".join(text_parts)
            cleaned_text = DocumentParser.clean_text(full_text)
            
            logger.info(f"Extracted {len(cleaned_text)} characters from PDF: {file_path}")
            return cleaned_text
            
        except Exception as e:
            logger.error(f"Failed to parse PDF {file_path}: {str(e)}")
            raise FileProcessingException(
                filename=Path(file_path).name,
                error=f"PDF parsing error: {str(e)}"
            )
    
    @staticmethod
    def parse_docx(file_path: str) -> str:
        """
        Extract text from DOCX file.
        
        Args:
            file_path: Path to DOCX file
            
        Returns:
            Extracted text
            
        Raises:
            FileProcessingException: If DOCX parsing fails
        """
        try:
            doc = Document(file_path)
            text_parts = []
            
            # Extract text from paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text)
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text_parts.append(cell.text)
            
            if not text_parts:
                raise FileProcessingException(
                    filename=Path(file_path).name,
                    error="No text content found in DOCX"
                )
            
            full_text = "\n".join(text_parts)
            cleaned_text = DocumentParser.clean_text(full_text)
            
            logger.info(f"Extracted {len(cleaned_text)} characters from DOCX: {file_path}")
            return cleaned_text
            
        except Exception as e:
            logger.error(f"Failed to parse DOCX {file_path}: {str(e)}")
            raise FileProcessingException(
                filename=Path(file_path).name,
                error=f"DOCX parsing error: {str(e)}"
            )
    
    @staticmethod
    def parse_document(file_path: str) -> str:
        """
        Parse document and extract text based on file extension.
        
        Args:
            file_path: Path to document file
            
        Returns:
            Extracted text
            
        Raises:
            FileProcessingException: If file type is unsupported or parsing fails
        """
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == ".pdf":
            return DocumentParser.parse_pdf(file_path)
        elif file_ext == ".docx":
            return DocumentParser.parse_docx(file_path)
        else:
            raise FileProcessingException(
                filename=Path(file_path).name,
                error=f"Unsupported file type: {file_ext}"
            )


# Global parser instance
document_parser = DocumentParser()
