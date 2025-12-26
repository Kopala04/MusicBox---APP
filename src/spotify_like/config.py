"""Configuration management for SpotifyLike."""

from dataclasses import dataclass
from pathlib import Path
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

@dataclass
class SpotifyConfig:
    """Spotify API configuration."""
    client_id: str = os.getenv("SPOTIFY_CLIENT_ID", "")
    client_secret: str = os.getenv("SPOTIFY_CLIENT_SECRET", "")
    redirect_uri: str = os.getenv("SPOTIFY_REDIRECT_URI", "http://localhost:8888/callback")
    scope: str = "user-read-private user-read-email"

@dataclass
class AppConfig:
    """Application configuration."""
    # Default download directory
    download_dir: Path = Path.home() / "Music" / "SpotifyLike"
    
    # Default enabled sources
    enabled_sources: dict[str, bool] = None
    
    def __post_init__(self):
        if self.enabled_sources is None:
            self.enabled_sources = {
                "youtube": True,
                "soundcloud": True,
                "spotify": True,
            }
        
        # Ensure download directory exists
        self.download_dir.mkdir(parents=True, exist_ok=True)

