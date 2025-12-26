"""Spotify music source."""

import spotipy
from spotipy.oauth2 import SpotifyClientCredentials, SpotifyOAuth
from typing import List, Optional
from pathlib import Path
from .base import MusicSource, Track
from ..config import SpotifyConfig


class SpotifySource(MusicSource):
    """Spotify music source."""
    
    def __init__(self, config: Optional[SpotifyConfig] = None):
        self.config = config or SpotifyConfig()
        self._client = None
        self._client_credentials = None
        
        # Try to initialize client credentials
        if self.config.client_id and self.config.client_secret:
            try:
                self._client_credentials = SpotifyClientCredentials(
                    client_id=self.config.client_id,
                    client_secret=self.config.client_secret
                )
                self._client = spotipy.Spotify(client_credentials_manager=self._client_credentials)
            except Exception as e:
                print(f"Spotify initialization error: {e}")
    
    @property
    def name(self) -> str:
        return "spotify"
    
    def _ensure_client(self):
        """Ensure Spotify client is initialized."""
        if not self._client and self.config.client_id and self.config.client_secret:
            try:
                self._client_credentials = SpotifyClientCredentials(
                    client_id=self.config.client_id,
                    client_secret=self.config.client_secret
                )
                self._client = spotipy.Spotify(client_credentials_manager=self._client_credentials)
            except Exception as e:
                print(f"Spotify client initialization error: {e}")
    
    def search(self, query: str, limit: int = 20) -> List[Track]:
        """Search Spotify for tracks."""
        tracks = []
        
        if not self._client:
            self._ensure_client()
        
        if not self._client:
            return tracks
        
        try:
            results = self._client.search(q=query, type='track', limit=limit)
            
            if results and 'tracks' in results and 'items' in results['tracks']:
                for item in results['tracks']['items']:
                    artists = [artist['name'] for artist in item.get('artists', [])]
                    artist_str = ', '.join(artists) if artists else 'Unknown Artist'
                    
                    thumbnail = ''
                    if item.get('album') and item['album'].get('images'):
                        thumbnail = item['album']['images'][0]['url']
                    
                    track = Track(
                        title=item.get('name', 'Unknown'),
                        artist=artist_str,
                        duration=item.get('duration_ms', 0) // 1000 if item.get('duration_ms') else None,
                        source=self.name,
                        source_id=item.get('id', ''),
                        url=item.get('external_urls', {}).get('spotify', ''),
                        thumbnail=thumbnail,
                    )
                    tracks.append(track)
        except Exception as e:
            print(f"Spotify search error: {e}")
        
        return tracks
    
    def get_stream_url(self, track: Track) -> str:
        """Get stream URL for a track.
        
        Note: Spotify doesn't provide direct stream URLs without premium API.
        Returns the Spotify URL for the track.
        """
        return track.url
    
    def can_download(self, track: Track) -> bool:
        """Spotify tracks cannot be directly downloaded via API."""
        return False
    
    def download(self, track: Track, output_path: Path) -> Path:
        """Download not supported for Spotify."""
        raise NotImplementedError("Direct download not supported for Spotify. Use YouTube/SoundCloud as alternatives.")

