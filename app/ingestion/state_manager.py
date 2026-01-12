"""Manage ingestion state to track processed files"""
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional
from app.core.logging import get_logger
from config.settings import INGESTION_STATE_FILE

logger = get_logger("state_manager")


class StateManager:
    """Manage ingestion state for incremental updates"""
    
    def __init__(self, state_file: Path = INGESTION_STATE_FILE):
        """
        Initialize state manager
        
        Args:
            state_file: Path to the state JSON file
        """
        self.state_file = state_file
        self.state = self._load_state()
    
    def _load_state(self) -> Dict:
        """Load state from file or create new state"""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r') as f:
                    state = json.load(f)
                logger.info(f"Loaded state with {len(state.get('files', {}))} files")
                return state
            except Exception as e:
                logger.error(f"Error loading state file: {str(e)}")
                return {"files": {}, "last_updated": None}
        else:
            logger.info("No existing state file, creating new state")
            return {"files": {}, "last_updated": None}
    
    def _save_state(self):
        """Save current state to file"""
        try:
            self.state["last_updated"] = datetime.now().isoformat()
            
            with open(self.state_file, 'w') as f:
                json.dump(self.state, f, indent=2)
            
            logger.debug("State saved successfully")
        except Exception as e:
            logger.error(f"Error saving state: {str(e)}")
    
    def compute_file_hash(self, file_path: Path) -> str:
        """
        Compute SHA256 hash of a file
        
        Args:
            file_path: Path to the file
            
        Returns:
            Hexadecimal hash string
        """
        sha256_hash = hashlib.sha256()
        
        with open(file_path, "rb") as f:
            # Read in 64kb chunks for efficiency
            for byte_block in iter(lambda: f.read(65536), b""):
                sha256_hash.update(byte_block)
        
        return sha256_hash.hexdigest()
    
    def is_file_processed(self, filename: str, file_hash: str) -> bool:
        """
        Check if file has already been processed with same hash
        
        Args:
            filename: Name of the file
            file_hash: Hash of the file
            
        Returns:
            True if file is already processed with same hash
        """
        if filename not in self.state["files"]:
            return False
        
        return self.state["files"][filename].get("file_hash") == file_hash
    
    def update_file_state(
        self,
        filename: str,
        file_hash: str,
        chunks_count: int,
        file_size: int
    ):
        """
        Update state for a processed file
        
        Args:
            filename: Name of the file
            file_hash: Hash of the file
            chunks_count: Number of chunks created
            file_size: File size in bytes
        """
        self.state["files"][filename] = {
            "file_hash": file_hash,
            "last_ingested": datetime.now().isoformat(),
            "chunks_count": chunks_count,
            "file_size_bytes": file_size
        }
        self._save_state()
        logger.info(f"Updated state for {filename}: {chunks_count} chunks")
    
    def remove_file_state(self, filename: str):
        """
        Remove a file from state (when file is deleted)
        
        Args:
            filename: Name of the file to remove
        """
        if filename in self.state["files"]:
            del self.state["files"][filename]
            self._save_state()
            logger.info(f"Removed {filename} from state")
    
    def get_file_info(self, filename: str) -> Optional[Dict]:
        """
        Get stored information about a file
        
        Args:
            filename: Name of the file
            
        Returns:
            File info dictionary or None if not found
        """
        return self.state["files"].get(filename)
    
    def get_all_processed_files(self) -> Dict[str, Dict]:
        """
        Get all processed files and their info
        
        Returns:
            Dictionary of filename -> file info
        """
        return self.state["files"]
    
    def get_statistics(self) -> Dict:
        """
        Get statistics about ingested files
        
        Returns:
            Dictionary with statistics
        """
        files = self.state["files"]
        
        if not files:
            return {
                "total_files": 0,
                "total_chunks": 0,
                "total_size_mb": 0,
                "last_updated": None
            }
        
        total_chunks = sum(f.get("chunks_count", 0) for f in files.values())
        total_size = sum(f.get("file_size_bytes", 0) for f in files.values())
        
        return {
            "total_files": len(files),
            "total_chunks": total_chunks,
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "last_updated": self.state.get("last_updated")
        }
