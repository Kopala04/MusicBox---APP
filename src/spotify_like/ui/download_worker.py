"""Worker thread for downloading tracks."""

from PySide6.QtCore import QThread, Signal
from pathlib import Path
from ..sources import Track


class DownloadWorker(QThread):
    """Worker thread for downloading tracks."""
    finished = Signal(Path)
    error = Signal(str)
    progress = Signal(str)  # Progress message
    
    def __init__(self, track: Track, source, output_path: Path):
        super().__init__()
        self.track = track
        self.source = source
        self.output_path = output_path
    
    def run(self):
        try:
            self.progress.emit(f"Starting download: {self.track.title}")
            downloaded_path = self.source.download(self.track, self.output_path)
            self.progress.emit(f"Download complete: {downloaded_path.name}")
            self.finished.emit(downloaded_path)
        except Exception as e:
            self.error.emit(str(e))

