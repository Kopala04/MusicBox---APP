"""Base classes for music sources."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional
from pathlib import Path


@dataclass
class Track:
    """Represents a music track."""
    title: str
    artist: str
    duration: Optional[int] = None  # Duration in seconds
    source: str = ""  # Source name (youtube, soundcloud, spotify)
    source_id: str = ""  # ID in the source platform
    url: str = ""  # Stream/download URL
    thumbnail: str = ""  # Thumbnail URL
    download_url: str = ""  # Direct download URL if available


class MusicSource(ABC):
    """Base class for music sources."""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Return the name of the source."""
        pass
    
    @abstractmethod
    def search(self, query: str, limit: int = 20) -> List[Track]:
        """Search for tracks.
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of Track objects
        """
        pass
    
    @abstractmethod
    def get_stream_url(self, track: Track) -> str:
        """Get stream URL for a track.
        
        Args:
            track: Track object
            
        Returns:
            Stream URL
        """
        pass
    
    def can_download(self, track: Track) -> bool:
        """Check if a track can be downloaded.
        
        Args:
            track: Track object
            
        Returns:
            True if track can be downloaded
        """
        return False
    
    def download(self, track: Track, output_path: Path) -> Path:
        """Download a track.
        
        Args:
            track: Track object
            output_path: Output directory
            
        Returns:
            Path to downloaded file
        """
        raise NotImplementedError(f"Download not supported for {self.name}")

