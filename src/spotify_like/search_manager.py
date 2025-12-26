"""Search manager that coordinates searches across multiple sources."""

from typing import List
from concurrent.futures import ThreadPoolExecutor, as_completed
from .sources import MusicSource, Track
from .sources.youtube_source import YouTubeSource
from .sources.soundcloud_source import SoundCloudSource
from .sources.spotify_source import SpotifySource
from .config import AppConfig, SpotifyConfig


class SearchManager:
    """Manages searches across multiple music sources."""
    
    def __init__(self, config: AppConfig):
        self.config = config
        self.sources: dict[str, MusicSource] = {}
        self._initialize_sources()
    
    def _initialize_sources(self):
        """Initialize music sources."""
        # Initialize YouTube
        if self.config.enabled_sources.get("youtube", True):
            self.sources["youtube"] = YouTubeSource()
        
        # Initialize SoundCloud
        if self.config.enabled_sources.get("soundcloud", True):
            self.sources["soundcloud"] = SoundCloudSource()
        
        # Initialize Spotify
        if self.config.enabled_sources.get("spotify", True):
            try:
                spotify_config = SpotifyConfig()
                if spotify_config.client_id and spotify_config.client_secret:
                    self.sources["spotify"] = SpotifySource(spotify_config)
            except Exception as e:
                print(f"Spotify source initialization failed: {e}")
    
    def set_source_enabled(self, source_name: str, enabled: bool):
        """Enable or disable a source.
        
        Args:
            source_name: Name of the source (youtube, soundcloud, spotify)
            enabled: Whether to enable the source
        """
        self.config.enabled_sources[source_name] = enabled
        
        if enabled and source_name not in self.sources:
            # Re-initialize the source
            if source_name == "youtube":
                self.sources["youtube"] = YouTubeSource()
            elif source_name == "soundcloud":
                self.sources["soundcloud"] = SoundCloudSource()
            elif source_name == "spotify":
                try:
                    spotify_config = SpotifyConfig()
                    if spotify_config.client_id and spotify_config.client_secret:
                        self.sources["spotify"] = SpotifySource(spotify_config)
                except Exception as e:
                    print(f"Spotify source initialization failed: {e}")
        elif not enabled and source_name in self.sources:
            # Remove the source
            del self.sources[source_name]
    
    def is_source_enabled(self, source_name: str) -> bool:
        """Check if a source is enabled."""
        return self.config.enabled_sources.get(source_name, False)
    
    def get_enabled_sources(self) -> List[str]:
        """Get list of enabled source names."""
        return [name for name, enabled in self.config.enabled_sources.items() if enabled]
    
    def search(self, query: str, limit_per_source: int = 20) -> List[Track]:
        """Search across all enabled sources.
        
        Args:
            query: Search query
            limit_per_source: Maximum results per source
            
        Returns:
            Combined list of tracks from all enabled sources
        """
        if not query.strip():
            return []
        
        enabled_sources = [
            (name, source) for name, source in self.sources.items()
            if self.config.enabled_sources.get(name, False)
        ]
        
        if not enabled_sources:
            return []
        
        all_tracks = []
        
        # Use ThreadPoolExecutor for concurrent searches
        with ThreadPoolExecutor(max_workers=len(enabled_sources)) as executor:
            future_to_source = {
                executor.submit(source.search, query, limit_per_source): name
                for name, source in enabled_sources
            }
            
            for future in as_completed(future_to_source):
                source_name = future_to_source[future]
                try:
                    tracks = future.result()
                    all_tracks.extend(tracks)
                except Exception as e:
                    print(f"Error searching {source_name}: {e}")
        
        return all_tracks

