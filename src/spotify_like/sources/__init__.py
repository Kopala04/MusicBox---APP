"""Music source implementations."""

from .base import MusicSource, Track
from .youtube_source import YouTubeSource
from .soundcloud_source import SoundCloudSource
from .spotify_source import SpotifySource

__all__ = [
    "MusicSource",
    "Track",
    "YouTubeSource",
    "SoundCloudSource",
    "SpotifySource",
]

