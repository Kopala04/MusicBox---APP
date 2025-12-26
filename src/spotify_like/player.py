"""Audio player using yt-dlp for streaming."""

import subprocess
import threading
from pathlib import Path
from typing import Optional
from .sources import Track
import os
import platform
import shutil
import time


class AudioPlayer:
    """Simple audio player using external player or yt-dlp."""
    
    def __init__(self):
        self.current_process: Optional[subprocess.Popen] = None
        self.current_track: Optional[Track] = None
        self.is_playing = False
        self.is_paused = False
        self._player_paths = {}  # Cache for found player paths
    
    def _find_player(self, player_name: str) -> Optional[str]:
        """Find the full path to a player executable.
        
        Args:
            player_name: Name of the player (vlc, ffplay, etc.)
            
        Returns:
            Full path to the player executable, or None if not found
        """
        # Check cache first
        if player_name in self._player_paths:
            return self._player_paths[player_name]
        
        # Try using shutil.which (checks PATH)
        path = shutil.which(player_name)
        if path:
            self._player_paths[player_name] = path
            return path
        
        # On Windows, try common installation paths
        if platform.system() == "Windows":
            common_paths = {
                "vlc": [
                    r"C:\Program Files\VideoLAN\VLC\vlc.exe",
                ],
                "ffplay": [
                    r"C:\ffmpeg\bin\ffplay.exe",
                ]
            }
            
            if player_name in common_paths:
                for path in common_paths[player_name]:
                    if os.path.exists(path):
                        self._player_paths[player_name] = path
                        return path
        
        return None
    
    def play(self, track: Track, stream_url: str):
        """Play a track from a stream URL.
        
        Args:
            track: Track to play
            stream_url: URL to stream from
        """
        self.stop()  # Stop any currently playing track
        
        self.current_track = track
        self.is_playing = True
        self.is_paused = False
        
        # Try players that support stream URLs
        # Priority: VLC > ffplay > mpg123
        system = platform.system()
        if system == "Windows":
            players_to_try = ["vlc", "ffplay"]
        elif system == "Darwin":  # macOS
            players_to_try = ["vlc", "ffplay", "afplay"]
        else:  # Linux
            players_to_try = ["vlc", "ffplay", "mpg123"]
        
        player_found = False
        last_error = None
        
        for player in players_to_try:
            # Find the full path to the player
            player_path = self._find_player(player)
            if not player_path:
                continue
            
            try:
                if player == "vlc":
                    # VLC with dummy interface for headless playback
                    try:
                        self.current_process = subprocess.Popen(
                            [player_path, "--intf", "dummy", "--play-and-exit", stream_url],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            creationflags=subprocess.CREATE_NO_WINDOW if system == "Windows" else 0
                        )
                        # Give it a moment to start, then verify it's running
                        time.sleep(0.1)
                        if self.current_process.poll() is None:  # Process is still running
                            player_found = True
                            break
                        else:
                            # Process exited immediately - might be an error
                            exit_code = self.current_process.returncode
                            last_error = f"VLC started but exited immediately with code {exit_code}. Stream URL might be invalid."
                            self.current_process = None
                    except Exception as e:
                        last_error = f"Failed to start VLC: {e}"
                        if self.current_process:
                            self.current_process = None
                        
                elif player == "ffplay":
                    # ffplay with no window and auto-exit
                    try:
                        self.current_process = subprocess.Popen(
                            [player_path, "-nodisp", "-autoexit", stream_url],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            creationflags=subprocess.CREATE_NO_WINDOW if system == "Windows" else 0
                        )
                        time.sleep(0.1)
                        if self.current_process.poll() is None:
                            player_found = True
                            break
                        else:
                            exit_code = self.current_process.returncode
                            last_error = f"ffplay started but exited immediately with code {exit_code}"
                            self.current_process = None
                    except Exception as e:
                        last_error = f"Failed to start ffplay: {e}"
                        if self.current_process:
                            self.current_process = None
                        
                elif player == "mpg123":
                    # mpg123 for MP3 streams
                    try:
                        self.current_process = subprocess.Popen(
                            [player_path, stream_url],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            creationflags=subprocess.CREATE_NO_WINDOW if system == "Windows" else 0
                        )
                        time.sleep(0.1)
                        if self.current_process.poll() is None:
                            player_found = True
                            break
                        else:
                            self.current_process = None
                    except Exception as e:
                        last_error = f"Failed to start mpg123: {e}"
                        if self.current_process:
                            self.current_process = None
                        
                elif player == "afplay":
                    # macOS built-in player (may not work with all stream URLs)
                    try:
                        self.current_process = subprocess.Popen(
                            [player_path, stream_url],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL
                        )
                        time.sleep(0.1)
                        if self.current_process.poll() is None:
                            player_found = True
                            break
                        else:
                            self.current_process = None
                    except Exception as e:
                        last_error = f"Failed to start afplay: {e}"
                        if self.current_process:
                            self.current_process = None
                        
            except Exception as e:
                last_error = f"Error trying {player}: {e}"
                print(last_error)
                if self.current_process:
                    self.current_process = None
                continue
        
        if not player_found:
            # Provide helpful error message
            vlc_path = self._find_player("vlc")
            ffplay_path = self._find_player("ffplay")
            
            error_msg = "No compatible audio player found or could not start playback.\n\n"
            
            if vlc_path:
                error_msg += f"VLC found at: {vlc_path}\nBut playback failed. "
                error_msg += "Make sure VLC is properly installed.\n\n"
            else:
                error_msg += "VLC not found in PATH or common installation locations.\n"
                error_msg += "Please install VLC from: https://www.videolan.org/\n\n"
            
            if ffplay_path:
                error_msg += f"ffplay found at: {ffplay_path}\nBut playback failed.\n\n"
            else:
                error_msg += "ffplay not found. Install FFmpeg from: https://ffmpeg.org/download.html\n\n"
            
            error_msg += "Tip: After installing VLC, restart this application.\n"
            error_msg += "If VLC is installed but not found, add it to your system PATH."
            
            if last_error:
                error_msg += f"\n\nLast error: {last_error}"
            
            print(error_msg)
            raise RuntimeError(error_msg)
    
    def play_file(self, file_path: Path):
        """Play a local audio file.
        
        Args:
            file_path: Path to audio file
        """
        self.stop()
        
        self.is_playing = True
        self.is_paused = False
        
        system = platform.system()
        
        # Try VLC first, then ffplay, then system default
        vlc_path = self._find_player("vlc")
        ffplay_path = self._find_player("ffplay")
        
        try:
            if vlc_path:
                self.current_process = subprocess.Popen(
                    [vlc_path, "--intf", "dummy", "--play-and-exit", str(file_path)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW if system == "Windows" else 0
                )
            elif ffplay_path:
                self.current_process = subprocess.Popen(
                    [ffplay_path, "-nodisp", "-autoexit", str(file_path)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW if system == "Windows" else 0
                )
            elif system == "Windows":
                # Fallback to system default player
                os.startfile(str(file_path))
                self.current_process = None  # os.startfile doesn't return a process
            elif system == "Darwin":
                self.current_process = subprocess.Popen(
                    ["afplay", str(file_path)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
            else:
                # Linux: try common players
                for player_name in ["vlc", "mpg123", "ffplay"]:
                    player_path = self._find_player(player_name)
                    if player_path:
                        try:
                            self.current_process = subprocess.Popen(
                                [player_path, str(file_path)],
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL
                            )
                            break
                        except Exception:
                            continue
        except Exception as e:
            print(f"Error playing file: {e}")
            self.is_playing = False
            self.current_process = None
    
    def stop(self):
        """Stop playback."""
        if self.current_process:
            try:
                self.current_process.terminate()
                self.current_process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.current_process.kill()
            except Exception as e:
                print(f"Error stopping playback: {e}")
            finally:
                self.current_process = None
        
        self.is_playing = False
        self.is_paused = False
    
    def pause(self):
        """Pause playback."""
        # Note: Simple implementation - may not work with all players
        # For full pause/resume, consider using a proper media library
        if self.is_playing and not self.is_paused:
            self.stop()
            self.is_paused = True
    
    def resume(self):
        """Resume playback."""
        if self.is_paused and self.current_track:
            # Replay from beginning (full implementation would require position tracking)
            self.is_paused = False
            # Note: Full resume would require storing the stream URL

