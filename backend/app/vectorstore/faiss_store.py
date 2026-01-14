"""FAISS vector store for resume embeddings."""

import pickle
import threading
from pathlib import Path
from typing import List, Tuple, Optional
import numpy as np
import faiss

from app.config import settings
from app.core.exceptions import VectorStoreException
from app.core.logging import logger


class FAISSVectorStore:
    """FAISS-based vector store for job-specific resume embeddings."""
    
    def __init__(self, job_id: str, embedding_dim: int = 384):
        """
        Initialize FAISS vector store for a job.
        
        Args:
            job_id: Job identifier
            embedding_dim: Dimension of embedding vectors
        """
        self.job_id = job_id
        self.embedding_dim = embedding_dim
        self.lock = threading.Lock()
        
        # Create vector store directory
        self.store_dir = Path(settings.VECTOR_STORE_DIR)
        self.store_dir.mkdir(parents=True, exist_ok=True)
        
        # File paths
        self.index_file = self.store_dir / f"{job_id}_index.faiss"
        self.metadata_file = self.store_dir / f"{job_id}_metadata.pkl"
        
        # Initialize or load index
        self.index = None
        self.metadata = {}  # Maps index position to resume_id
        self._load_or_create_index()
    
    def _load_or_create_index(self) -> None:
        """Load existing index or create a new one."""
        if self.index_file.exists() and self.metadata_file.exists():
            try:
                self.index = faiss.read_index(str(self.index_file))
                with open(self.metadata_file, 'rb') as f:
                    self.metadata = pickle.load(f)
                logger.info(f"Loaded existing FAISS index for job {self.job_id}")
            except Exception as e:
                logger.error(f"Failed to load index for job {self.job_id}: {str(e)}")
                self._create_new_index()
        else:
            self._create_new_index()
    
    def _create_new_index(self) -> None:
        """Create a new FAISS index."""
        # Using L2 (Euclidean) distance for similarity
        self.index = faiss.IndexFlatL2(self.embedding_dim)
        self.metadata = {}
        logger.info(f"Created new FAISS index for job {self.job_id}")
    
    def _save_index(self) -> None:
        """Save index and metadata to disk."""
        try:
            faiss.write_index(self.index, str(self.index_file))
            with open(self.metadata_file, 'wb') as f:
                pickle.dump(self.metadata, f)
            logger.info(f"Saved FAISS index for job {self.job_id}")
        except Exception as e:
            logger.error(f"Failed to save index for job {self.job_id}: {str(e)}")
            raise VectorStoreException(
                operation="save_index",
                error=str(e)
            )
    
    def add_embedding(self, resume_id: str, embedding: np.ndarray) -> None:
        """
        Add a resume embedding to the index.
        
        Args:
            resume_id: Resume identifier
            embedding: Embedding vector
            
        Raises:
            VectorStoreException: If adding embedding fails
        """
        try:
            with self.lock:
                # Ensure embedding is 2D array
                if embedding.ndim == 1:
                    embedding = embedding.reshape(1, -1)
                
                # Add to index
                current_count = self.index.ntotal
                self.index.add(embedding.astype('float32'))
                
                # Store metadata
                self.metadata[current_count] = resume_id
                
                # Save to disk
                self._save_index()
                
                logger.info(f"Added embedding for resume {resume_id} to job {self.job_id}")
                
        except Exception as e:
            logger.error(f"Failed to add embedding for resume {resume_id}: {str(e)}")
            raise VectorStoreException(
                operation="add_embedding",
                error=str(e)
            )
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[Tuple[str, float]]:
        """
        Search for similar embeddings.
        
        Args:
            query_embedding: Query embedding vector
            k: Number of results to return
            
        Returns:
            List of (resume_id, distance) tuples
            
        Raises:
            VectorStoreException: If search fails
        """
        try:
            with self.lock:
                if self.index.ntotal == 0:
                    return []
                
                # Ensure query is 2D array
                if query_embedding.ndim == 1:
                    query_embedding = query_embedding.reshape(1, -1)
                
                # Search
                k = min(k, self.index.ntotal)
                distances, indices = self.index.search(query_embedding.astype('float32'), k)
                
                # Map indices to resume IDs
                results = []
                for idx, distance in zip(indices[0], distances[0]):
                    if idx in self.metadata:
                        results.append((self.metadata[idx], float(distance)))
                
                return results
                
        except Exception as e:
            logger.error(f"Failed to search index for job {self.job_id}: {str(e)}")
            raise VectorStoreException(
                operation="search",
                error=str(e)
            )
    
    def delete_index(self) -> None:
        """Delete the index and metadata files."""
        try:
            with self.lock:
                if self.index_file.exists():
                    self.index_file.unlink()
                if self.metadata_file.exists():
                    self.metadata_file.unlink()
                logger.info(f"Deleted FAISS index for job {self.job_id}")
        except Exception as e:
            logger.error(f"Failed to delete index for job {self.job_id}: {str(e)}")


class VectorStoreManager:
    """Manager for job-specific vector stores."""
    
    def __init__(self):
        """Initialize vector store manager."""
        self.stores = {}
        self.lock = threading.Lock()
    
    def get_store(self, job_id: str, embedding_dim: int = 384) -> FAISSVectorStore:
        """
        Get or create a vector store for a job.
        
        Args:
            job_id: Job identifier
            embedding_dim: Embedding dimension
            
        Returns:
            FAISS vector store instance
        """
        with self.lock:
            if job_id not in self.stores:
                self.stores[job_id] = FAISSVectorStore(job_id, embedding_dim)
            return self.stores[job_id]
    
    def delete_store(self, job_id: str) -> None:
        """
        Delete a vector store for a job.
        
        Args:
            job_id: Job identifier
        """
        with self.lock:
            if job_id in self.stores:
                self.stores[job_id].delete_index()
                del self.stores[job_id]


# Global vector store manager
vector_store_manager = VectorStoreManager()
