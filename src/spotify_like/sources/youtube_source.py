"""YouTube music source using yt-dlp."""

import yt_dlp
from typing import List
from pathlib import Path
from .base import MusicSource, Track


class YouTubeSource(MusicSource):
    """YouTube music source."""
    
    def __init__(self):
        self.ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extractaudio': False,
            'audioformat': 'mp3',
        }
    
    @property
    def name(self) -> str:
        return "youtube"
    
    def search(self, query: str, limit: int = 20) -> List[Track]:
        """Search YouTube for tracks."""
        tracks = []
        
        try:
            ydl_opts_search = {
                **self.ydl_opts,
                'default_search': 'ytsearch',
                'extract_flat': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts_search) as ydl:
                search_query = f"ytsearch{limit}:{query}"
                results = ydl.extract_info(search_query, download=False)
                
                if results and 'entries' in results:
                    for entry in results['entries']:
                        if entry:
                            track = Track(
                                title=entry.get('title', 'Unknown'),
                                artist=entry.get('uploader', 'Unknown Artist'),
                                duration=entry.get('duration'),
                                source=self.name,
                                source_id=entry.get('id', ''),
                                url=entry.get('url', ''),
                                thumbnail=entry.get('thumbnail', ''),
                            )
                            tracks.append(track)
        except Exception as e:
            print(f"YouTube search error: {e}")
        
        return tracks
    
    def get_stream_url(self, track: Track) -> str:
        """Get stream URL for a track."""
        try:
            ydl_opts_stream = {
                **self.ydl_opts,
                'format': 'bestaudio/best',
            }
            
            with yt_dlp.YoutubeDL(ydl_opts_stream) as ydl:
                info = ydl.extract_info(track.url or f"https://www.youtube.com/watch?v={track.source_id}", download=False)
                if 'url' in info:
                    return info['url']
                elif 'requested_formats' in info and info['requested_formats']:
                    return info['requested_formats'][0]['url']
        except Exception as e:
            print(f"YouTube stream error: {e}")
        
        return track.url
    
    def can_download(self, track: Track) -> bool:
        return True
    
    def download(self, track: Track, output_path: Path) -> Path:
        """Download a track from YouTube."""
        try:
            # Sanitize filename
            import re
            safe_title = re.sub(r'[<>:"/\\|?*]', '_', track.title)
            safe_artist = re.sub(r'[<>:"/\\|?*]', '_', track.artist)
            filename = f"{safe_title} - {safe_artist}"
            
            output_file = output_path / f"{filename}.%(ext)s"
            output_file_str = str(output_file).replace('\\', '/')
            
            ydl_opts_download = {
                **self.ydl_opts,
                'format': 'bestaudio/best',
                'outtmpl': output_file_str,
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            }
            
            with yt_dlp.YoutubeDL(ydl_opts_download) as ydl:
                url = track.url or f"https://www.youtube.com/watch?v={track.source_id}"
                if not url.startswith('http'):
                    url = f"https://www.youtube.com/watch?v={track.source_id}"
                ydl.download([url])
                
                # Find the downloaded file (try both .mp3 and other extensions)
                for ext in ['mp3', 'm4a', 'opus', 'webm']:
                    downloaded_file = output_path / f"{filename}.{ext}"
                    if downloaded_file.exists():
                        return downloaded_file
                
                # Fallback: search for any file starting with the filename
                downloaded_files = list(output_path.glob(f"{filename}.*"))
                if downloaded_files:
                    return downloaded_files[0]
        except Exception as e:
            print(f"YouTube download error: {e}")
            raise
        
        raise FileNotFoundError(f"Downloaded file not found. Check: {output_path}")

