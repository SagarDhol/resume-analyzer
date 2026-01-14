"""JSON-based database for storing jobs, resumes, and matches."""

import json
import threading
from pathlib import Path
from typing import Optional, List, Dict, Any

from app.config import settings
from app.core.logging import logger


class JSONDatabase:
    """Thread-safe JSON-based database."""
    
    def __init__(self, collection_name: str):
        """
        Initialize JSON database for a collection.
        
        Args:
            collection_name: Name of the collection (e.g., 'jobs', 'resumes', 'matches')
        """
        self.collection_name = collection_name
        self.db_dir = Path(settings.DATA_DIR)
        self.db_dir.mkdir(parents=True, exist_ok=True)
        self.db_file = self.db_dir / f"{collection_name}.json"
        self.lock = threading.Lock()
        
        # Initialize file if it doesn't exist
        if not self.db_file.exists():
            self._write_data({})
    
    def _read_data(self) -> Dict[str, Any]:
        """Read data from JSON file."""
        try:
            with open(self.db_file, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            logger.error(f"Failed to decode JSON from {self.db_file}")
            return {}
        except Exception as e:
            logger.error(f"Failed to read {self.db_file}: {str(e)}")
            return {}
    
    def _write_data(self, data: Dict[str, Any]) -> None:
        """Write data to JSON file."""
        try:
            with open(self.db_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Failed to write to {self.db_file}: {str(e)}")
            raise
    
    def create(self, id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new record.
        
        Args:
            id: Unique identifier
            data: Record data
            
        Returns:
            Created record
        """
        with self.lock:
            all_data = self._read_data()
            all_data[id] = data
            self._write_data(all_data)
            logger.info(f"Created {self.collection_name} record: {id}")
            return data
    
    def get(self, id: str) -> Optional[Dict[str, Any]]:
        """
        Get a record by ID.
        
        Args:
            id: Record identifier
            
        Returns:
            Record data or None if not found
        """
        with self.lock:
            all_data = self._read_data()
            return all_data.get(id)
    
    def get_all(self) -> List[Dict[str, Any]]:
        """
        Get all records.
        
        Returns:
            List of all records
        """
        with self.lock:
            all_data = self._read_data()
            return list(all_data.values())
    
    def update(self, id: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Update a record.
        
        Args:
            id: Record identifier
            data: Updated data
            
        Returns:
            Updated record or None if not found
        """
        with self.lock:
            all_data = self._read_data()
            if id not in all_data:
                return None
            all_data[id] = data
            self._write_data(all_data)
            logger.info(f"Updated {self.collection_name} record: {id}")
            return data
    
    def delete(self, id: str) -> bool:
        """
        Delete a record.
        
        Args:
            id: Record identifier
            
        Returns:
            True if deleted, False if not found
        """
        with self.lock:
            all_data = self._read_data()
            if id not in all_data:
                return False
            del all_data[id]
            self._write_data(all_data)
            logger.info(f"Deleted {self.collection_name} record: {id}")
            return True
    
    def find(self, filter_func) -> List[Dict[str, Any]]:
        """
        Find records matching a filter function.
        
        Args:
            filter_func: Function that takes a record and returns True/False
            
        Returns:
            List of matching records
        """
        with self.lock:
            all_data = self._read_data()
            return [record for record in all_data.values() if filter_func(record)]


# Global database instances
jobs_db = JSONDatabase("jobs")
resumes_db = JSONDatabase("resumes")
matches_db = JSONDatabase("matches")
