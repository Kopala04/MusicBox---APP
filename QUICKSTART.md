# Quick Start Guide

## Quick Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Audio Player** (required for playback):
   - **VLC** (recommended): Download from https://www.videolan.org/
   - **OR FFmpeg**: Download from https://ffmpeg.org (includes ffplay)

3. **Install FFmpeg** (for downloads):
   - Windows: Download from https://ffmpeg.org and add to PATH
   - Mac: `brew install ffmpeg`
   - Linux: `sudo apt-get install ffmpeg`

3. **Run the app:**
   ```bash
   python run.py
   ```

## First Use

1. **Search for music**: Type in the search box (e.g., "Bohemian Rhapsody")
2. **Filter sources**: Check/uncheck YouTube, SoundCloud, Spotify as needed
3. **Play**: Double-click a track or select and click "Play"
4. **Download**: Select a track and click "Download Selected"

## Source Filtering

- **YouTube only**: Uncheck SoundCloud and Spotify
- **YouTube + Spotify**: Keep YouTube and Spotify checked, uncheck SoundCloud
- **All sources**: Keep all checked (default)

## Tips

- **VLC or FFmpeg is REQUIRED** for audio playback (Windows Media Player won't work)
- Downloads save to `~/Music/SpotifyLike/`
- Spotify search requires `.env` file with API credentials
- YouTube and SoundCloud work without any API setup
- If playback doesn't work, make sure VLC or FFmpeg is installed and in your PATH

