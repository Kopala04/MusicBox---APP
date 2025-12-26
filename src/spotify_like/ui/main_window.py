"""Main window for SpotifyLike application."""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QListWidget, QListWidgetItem,
    QLabel, QMessageBox, QCheckBox, QGroupBox, QProgressDialog,
    QSplitter, QSlider, QProgressBar
)
from PySide6.QtCore import Qt, QThread, Signal, QSize, QTimer
from PySide6.QtGui import QPixmap, QIcon
from pathlib import Path
import requests
from io import BytesIO

from ..search_manager import SearchManager
from ..player import AudioPlayer
from ..sources import Track
from ..config import AppConfig
from .download_worker import DownloadWorker


class SearchWorker(QThread):
    """Worker thread for searching."""
    finished = Signal(list)
    error = Signal(str)
    
    def __init__(self, search_manager: SearchManager, query: str):
        super().__init__()
        self.search_manager = search_manager
        self.query = query
    
    def run(self):
        try:
            results = self.search_manager.search(self.query, limit_per_source=15)
            self.finished.emit(results)
        except Exception as e:
            self.error.emit(str(e))


class StreamWorker(QThread):
    """Worker thread for getting stream URL."""
    finished = Signal(str)
    error = Signal(str)
    
    def __init__(self, track: Track, source):
        super().__init__()
        self.track = track
        self.source = source
    
    def run(self):
        try:
            stream_url = self.source.get_stream_url(self.track)
            self.finished.emit(stream_url)
        except Exception as e:
            self.error.emit(str(e))


class TrackItemWidget(QWidget):
    """Custom widget for track list items."""
    
    def __init__(self, track: Track, parent=None):
        super().__init__(parent)
        self.track = track
        
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 5, 10, 5)
        
        # Thumbnail
        self.thumbnail_label = QLabel()
        self.thumbnail_label.setFixedSize(60, 60)
        self.thumbnail_label.setScaledContents(True)
        self.thumbnail_label.setStyleSheet("background-color: #2a2a2a; border-radius: 5px;")
        if track.thumbnail:
            self._load_thumbnail(track.thumbnail)
        layout.addWidget(self.thumbnail_label)
        
        # Track info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        
        title_label = QLabel(track.title)
        title_label.setStyleSheet("font-weight: bold; font-size: 14px; color: white;")
        title_label.setTextFormat(Qt.TextFormat.PlainText)
        info_layout.addWidget(title_label)
        
        artist_label = QLabel(track.artist)
        artist_label.setStyleSheet("font-size: 12px; color: #b3b3b3;")
        artist_label.setTextFormat(Qt.TextFormat.PlainText)
        info_layout.addWidget(artist_label)
        
        if track.duration:
            duration_int = int(track.duration)
            duration_str = f"{duration_int // 60}:{duration_int % 60:02d}"
            duration_label = QLabel(duration_str)
            duration_label.setStyleSheet("font-size: 11px; color: #888;")
            info_layout.addWidget(duration_label)
        
        layout.addLayout(info_layout, 1)
        
        # Source badge
        source_label = QLabel(track.source.upper())
        source_label.setStyleSheet(
            f"background-color: #{self._get_source_color(track.source)}; "
            "color: white; padding: 4px 8px; border-radius: 3px; "
            "font-size: 10px; font-weight: bold;"
        )
        layout.addWidget(source_label)
        
        self.setLayout(layout)
        self.setStyleSheet("""
            TrackItemWidget {
                background-color: #181818;
                border-radius: 5px;
            }
            TrackItemWidget:hover {
                background-color: #282828;
            }
        """)
    
    def _get_source_color(self, source: str) -> str:
        """Get color for source badge."""
        colors = {
            "youtube": "FF0000",
            "soundcloud": "FF5500",
            "spotify": "1DB954",
        }
        return colors.get(source.lower(), "666666")
    
    def _load_thumbnail(self, url: str):
        """Load thumbnail image."""
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                pixmap = QPixmap()
                pixmap.loadFromData(response.content)
                if not pixmap.isNull():
                    self.thumbnail_label.setPixmap(pixmap)
        except Exception:
            pass  # Keep default thumbnail on error


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.config = AppConfig()
        self.search_manager = SearchManager(self.config)
        self.player = AudioPlayer()
        self.current_track: Track = None
        
        self.setWindowTitle("SpotifyLike - Multi-Source Music Player")
        self.setGeometry(100, 100, 1200, 800)
        self._setup_ui()
        
        # Apply dark theme
        self.setStyleSheet("""
            QMainWindow {
                background-color: #121212;
            }
            QWidget {
                background-color: #121212;
                color: white;
            }
            QLineEdit {
                background-color: #2a2a2a;
                border: 1px solid #404040;
                border-radius: 20px;
                padding: 8px 15px;
                font-size: 14px;
                color: white;
            }
            QLineEdit:focus {
                border: 2px solid #1DB954;
            }
            QPushButton {
                background-color: #1DB954;
                color: white;
                border: none;
                border-radius: 20px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1ed760;
            }
            QPushButton:pressed {
                background-color: #1aa34a;
            }
            QPushButton:disabled {
                background-color: #404040;
                color: #888;
            }
            QListWidget {
                background-color: #181818;
                border: none;
                outline: none;
            }
            QListWidget::item {
                padding: 5px;
                border-bottom: 1px solid #282828;
            }
            QListWidget::item:selected {
                background-color: #282828;
            }
            QCheckBox {
                color: white;
                font-size: 12px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
            }
            QCheckBox::indicator:unchecked {
                background-color: #2a2a2a;
                border: 2px solid #404040;
                border-radius: 3px;
            }
            QCheckBox::indicator:checked {
                background-color: #1DB954;
                border: 2px solid #1DB954;
                border-radius: 3px;
            }
            QGroupBox {
                border: 1px solid #404040;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                font-size: 12px;
                color: #b3b3b3;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
    
    def _setup_ui(self):
        """Setup the user interface."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title_label = QLabel("SpotifyLike")
        title_label.setStyleSheet("font-size: 32px; font-weight: bold; color: #1DB954; margin-bottom: 10px;")
        main_layout.addWidget(title_label)
        
        # Search bar and filter section
        search_layout = QVBoxLayout()
        
        # Search input
        search_input_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search for songs, artists, albums...")
        self.search_input.returnPressed.connect(self._on_search)
        search_input_layout.addWidget(self.search_input)
        
        self.search_button = QPushButton("Search")
        self.search_button.clicked.connect(self._on_search)
        search_input_layout.addWidget(self.search_button)
        search_layout.addLayout(search_input_layout)
        
        # Source filters
        filter_group = QGroupBox("Search Sources")
        filter_layout = QHBoxLayout()
        
        self.youtube_check = QCheckBox("YouTube")
        self.youtube_check.setChecked(self.config.enabled_sources.get("youtube", True))
        self.youtube_check.stateChanged.connect(lambda: self._on_filter_changed("youtube", self.youtube_check.isChecked()))
        filter_layout.addWidget(self.youtube_check)
        
        self.soundcloud_check = QCheckBox("SoundCloud")
        self.soundcloud_check.setChecked(self.config.enabled_sources.get("soundcloud", True))
        self.soundcloud_check.stateChanged.connect(lambda: self._on_filter_changed("soundcloud", self.soundcloud_check.isChecked()))
        filter_layout.addWidget(self.soundcloud_check)
        
        self.spotify_check = QCheckBox("Spotify")
        self.spotify_check.setChecked(self.config.enabled_sources.get("spotify", True))
        self.spotify_check.stateChanged.connect(lambda: self._on_filter_changed("spotify", self.spotify_check.isChecked()))
        filter_layout.addWidget(self.spotify_check)
        
        filter_layout.addStretch()
        filter_group.setLayout(filter_layout)
        search_layout.addWidget(filter_group)
        
        main_layout.addLayout(search_layout)
        
        # Results list
        self.results_list = QListWidget()
        self.results_list.itemDoubleClicked.connect(self._on_track_double_clicked)
        self.results_list.itemSelectionChanged.connect(self._on_selection_changed)
        main_layout.addWidget(self.results_list, 1)
        
        # Now playing section
        now_playing_group = QGroupBox("Now Playing")
        now_playing_layout = QVBoxLayout()
        
        # Track info
        self.now_playing_label = QLabel("No track selected")
        self.now_playing_label.setStyleSheet("font-size: 14px; font-weight: bold; color: white;")
        now_playing_layout.addWidget(self.now_playing_label)
        
        # Progress bar and time
        progress_layout = QHBoxLayout()
        self.time_label = QLabel("0:00")
        self.time_label.setStyleSheet("color: #b3b3b3; font-size: 11px; min-width: 50px;")
        progress_layout.addWidget(self.time_label)
        
        self.progress_bar = QSlider(Qt.Orientation.Horizontal)
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setStyleSheet("""
            QSlider::groove:horizontal {
                border: 1px solid #404040;
                height: 6px;
                background: #2a2a2a;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: white;
                border: 1px solid #1DB954;
                width: 12px;
                margin: -3px 0;
                border-radius: 6px;
            }
            QSlider::sub-page:horizontal {
                background: #1DB954;
                border-radius: 3px;
            }
        """)
        self.progress_bar.sliderPressed.connect(self._on_progress_pressed)
        self.progress_bar.sliderReleased.connect(self._on_progress_released)
        progress_layout.addWidget(self.progress_bar, 1)
        
        self.duration_label = QLabel("0:00")
        self.duration_label.setStyleSheet("color: #b3b3b3; font-size: 11px; min-width: 50px;")
        progress_layout.addWidget(self.duration_label)
        
        now_playing_layout.addLayout(progress_layout)
        now_playing_group.setLayout(now_playing_layout)
        main_layout.addWidget(now_playing_group)
        
        # Playback controls
        controls_layout = QHBoxLayout()
        
        self.play_button = QPushButton("▶ Play")
        self.play_button.clicked.connect(self._on_play)
        self.play_button.setEnabled(False)
        controls_layout.addWidget(self.play_button)
        
        self.stop_button = QPushButton("⏹ Stop")
        self.stop_button.clicked.connect(self._on_stop)
        self.stop_button.setEnabled(False)
        controls_layout.addWidget(self.stop_button)
        
        self.download_button = QPushButton("⬇ Download")
        self.download_button.clicked.connect(self._on_download)
        self.download_button.setEnabled(False)
        controls_layout.addWidget(self.download_button)
        
        controls_layout.addStretch()
        
        # Volume control
        volume_layout = QHBoxLayout()
        volume_label = QLabel("🔊")
        volume_label.setStyleSheet("color: #b3b3b3; font-size: 14px;")
        volume_layout.addWidget(volume_label)
        
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setMinimum(0)
        self.volume_slider.setMaximum(100)
        self.volume_slider.setValue(70)  # Default 70%
        self.volume_slider.setMaximumWidth(150)
        self.volume_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                border: 1px solid #404040;
                height: 6px;
                background: #2a2a2a;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #1DB954;
                border: 1px solid #1DB954;
                width: 12px;
                margin: -3px 0;
                border-radius: 6px;
            }
            QSlider::sub-page:horizontal {
                background: #1DB954;
                border-radius: 3px;
            }
        """)
        self.volume_slider.valueChanged.connect(self._on_volume_changed)
        volume_layout.addWidget(self.volume_slider)
        
        self.volume_label = QLabel("70%")
        self.volume_label.setStyleSheet("color: #b3b3b3; font-size: 11px; min-width: 40px;")
        volume_layout.addWidget(self.volume_label)
        
        controls_layout.addLayout(volume_layout)
        
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("color: #b3b3b3; font-size: 12px;")
        controls_layout.addWidget(self.status_label)
        
        main_layout.addLayout(controls_layout)
        
        # Progress timer for updating progress bar
        self.progress_timer = QTimer()
        self.progress_timer.timeout.connect(self._update_progress)
        self.play_start_time = None
        self.current_track_duration = 0
        self.elapsed_seconds = 0
    
    def _on_filter_changed(self, source_name: str, enabled: bool):
        """Handle source filter change."""
        self.search_manager.set_source_enabled(source_name, enabled)
        self.config.enabled_sources[source_name] = enabled
    
    def _on_search(self):
        """Handle search button click."""
        query = self.search_input.text().strip()
        if not query:
            return
        
        self.status_label.setText("Searching...")
        self.search_button.setEnabled(False)
        self.results_list.clear()
        
        self.search_worker = SearchWorker(self.search_manager, query)
        self.search_worker.finished.connect(self._on_search_finished)
        self.search_worker.error.connect(self._on_search_error)
        self.search_worker.start()
    
    def _on_search_finished(self, results: list):
        """Handle search completion."""
        self.search_button.setEnabled(True)
        
        if not results:
            self.status_label.setText("No results found")
            QMessageBox.information(self, "No Results", "No results found. Try a different search query.")
            return
        
        self.status_label.setText(f"Found {len(results)} results")
        
        for track in results:
            item = QListWidgetItem()
            item.setSizeHint(QSize(0, 70))
            widget = TrackItemWidget(track)
            item.setData(Qt.ItemDataRole.UserRole, track)
            self.results_list.addItem(item)
            self.results_list.setItemWidget(item, widget)
    
    def _on_selection_changed(self):
        """Handle selection change in results list."""
        current_item = self.results_list.currentItem()
        if current_item:
            track = current_item.data(Qt.ItemDataRole.UserRole)
            if track:
                source = self.search_manager.sources.get(track.source)
                self.download_button.setEnabled(
                    source is not None and source.can_download(track)
                )
                self.play_button.setEnabled(True)
            else:
                self.download_button.setEnabled(False)
                self.play_button.setEnabled(False)
        else:
            self.download_button.setEnabled(False)
            self.play_button.setEnabled(False)
    
    def _on_search_error(self, error: str):
        """Handle search error."""
        self.search_button.setEnabled(True)
        self.status_label.setText(f"Search error: {error}")
        QMessageBox.warning(self, "Search Error", f"Error searching: {error}")
    
    def _on_track_double_clicked(self, item: QListWidgetItem):
        """Handle track double-click to play."""
        track = item.data(Qt.ItemDataRole.UserRole)
        if track:
            self._play_track(track)
    
    def _on_play(self):
        """Handle play button click."""
        current_item = self.results_list.currentItem()
        if current_item:
            track = current_item.data(Qt.ItemDataRole.UserRole)
            if track:
                self._play_track(track)
    
    def _play_track(self, track: Track):
        """Play a track."""
        self.current_track = track
        self.status_label.setText(f"Loading {track.title}...")
        self.play_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        
        # Get source
        source = self.search_manager.sources.get(track.source)
        if not source:
            self.status_label.setText(f"Source {track.source} not available")
            self.play_button.setEnabled(True)
            return
        
        # Get stream URL in background
        self.stream_worker = StreamWorker(track, source)
        self.stream_worker.finished.connect(lambda url: self._on_stream_ready(track, url))
        self.stream_worker.error.connect(self._on_stream_error)
        self.stream_worker.start()
    
    def _on_stream_ready(self, track: Track, stream_url: str):
        """Handle stream URL ready."""
        try:
            self.player.play(track, stream_url)
            self.status_label.setText(f"Playing: {track.title} - {track.artist}")
            self.play_button.setEnabled(True)
            
            # Update now playing info
            self.now_playing_label.setText(f"{track.title} - {track.artist}")
            self.current_track_duration = track.duration or 0
            if self.current_track_duration:
                minutes = self.current_track_duration // 60
                seconds = self.current_track_duration % 60
                self.duration_label.setText(f"{minutes}:{seconds:02d}")
            
            # Start progress timer
            self.progress_bar.setValue(0)
            self.time_label.setText("0:00")
            self.elapsed_seconds = 0
            self.progress_timer.start(1000)  # Update every second
            
        except RuntimeError as e:
            # RuntimeError means no player found
            self.status_label.setText("No audio player found")
            self.play_button.setEnabled(True)
            QMessageBox.warning(
                self,
                "Player Not Found",
                f"{str(e)}\n\nPlease install VLC or FFmpeg to play music."
            )
        except Exception as e:
            self.status_label.setText(f"Playback error: {e}")
            self.play_button.setEnabled(True)
            QMessageBox.warning(self, "Playback Error", f"'ccCuMmms in his pocket.. '")
    
    def _on_stream_error(self, error: str):
        """Handle stream error."""
        self.status_label.setText(f"Stream error: {error}")
        self.play_button.setEnabled(True)
        QMessageBox.warning(self, "Stream Error", f"Error getting stream: {error}")
    
    def _on_stop(self):
        """Handle stop button click."""
        self.player.stop()
        self.status_label.setText("Stopped")
        self.stop_button.setEnabled(False)
        self.progress_timer.stop()
        self.progress_bar.setValue(0)
        self.time_label.setText("0:00")
        self.elapsed_seconds = 0
        self.now_playing_label.setText("No track selected")
    
    def _on_download(self):
        """Handle download button click."""
        current_item = self.results_list.currentItem()
        if not current_item:
            return
        
        track = current_item.data(Qt.ItemDataRole.UserRole)
        if not track:
            return
        
        source = self.search_manager.sources.get(track.source)
        if not source or not source.can_download(track):
            QMessageBox.information(self, "Download", f"Download not available for {track.source}")
            return
        
        # Disable download button during download
        self.download_button.setEnabled(False)
        self.status_label.setText(f"Downloading: {track.title}...")
        
        # Show progress dialog
        self.download_progress = QProgressDialog(f"Downloading: {track.title}", "Cancel", 0, 0, self)
        self.download_progress.setWindowModality(Qt.WindowModality.WindowModal)
        self.download_progress.setCancelButton(None)  # Disable cancel for now
        self.download_progress.show()
        
        # Start download in background thread
        self.download_worker = DownloadWorker(track, source, self.config.download_dir)
        self.download_worker.finished.connect(self._on_download_finished)
        self.download_worker.error.connect(self._on_download_error)
        self.download_worker.progress.connect(lambda msg: self.download_progress.setLabelText(msg))
        self.download_worker.start()
    
    def _on_download_finished(self, downloaded_path: Path):
        """Handle download completion."""
        self.download_progress.close()
        self.status_label.setText(f"Downloaded: {downloaded_path.name}")
        self.download_button.setEnabled(True)
        QMessageBox.information(
            self,
            "Download Complete",
            f"Successfully downloaded:\n{downloaded_path.name}\n\nSaved to:\n{downloaded_path.parent}"
        )
    
    def _on_download_error(self, error: str):
        """Handle download error."""
        self.download_progress.close()
        self.status_label.setText(f"Download failed: {error}")
        self.download_button.setEnabled(True)
        QMessageBox.critical(self, "Download Error", f"Error downloading:\n{error}")
    
    def _on_volume_changed(self, value: int):
        """Handle volume slider change."""
        self.volume_label.setText(f"{value}%")
        # Note: Volume control would need to be implemented in the player
        # For now, this just updates the UI
    
    def _on_progress_pressed(self):
        """Handle progress bar pressed (user wants to seek)."""
        # Pause progress updates while seeking
        pass
    
    def _on_progress_released(self):
        """Handle progress bar released (user finished seeking)."""
        # Note: Actual seeking would require player support
        # For now, just update the elapsed time display
        if self.current_track_duration > 0:
            seek_value = self.progress_bar.value()
            self.elapsed_seconds = int((seek_value / 100.0) * self.current_track_duration)
            minutes = self.elapsed_seconds // 60
            seconds = self.elapsed_seconds % 60
            self.time_label.setText(f"{minutes}:{seconds:02d}")
    
    def _update_progress(self):
        """Update progress bar during playback."""
        if self.current_track_duration > 0:
            self.elapsed_seconds += 1
            if self.elapsed_seconds < self.current_track_duration:
                progress = int((self.elapsed_seconds / self.current_track_duration) * 100)
                self.progress_bar.setValue(progress)
                
                # Update time labels
                minutes = self.elapsed_seconds // 60
                seconds = self.elapsed_seconds % 60
                self.time_label.setText(f"{minutes}:{seconds:02d}")
            else:
                # Track finished
                self.progress_timer.stop()
                self.progress_bar.setValue(100)
                self.time_label.setText(self.duration_label.text())
                self.elapsed_seconds = 0
    
    def closeEvent(self, event):
        """Handle window close event."""
        self.player.stop()
        event.accept()

