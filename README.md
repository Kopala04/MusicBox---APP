# SpotifyLike - Multi-Source Music Player

A Spotify-like music player that can search, play, and download music from YouTube, SoundCloud, and Spotify.

## Features

- 🎵 Search music across multiple sources (YouTube, SoundCloud, Spotify)
- 🎛️ Filter search sources (enable/disable specific platforms)
- ▶️ Play music directly in the app
- 💾 Download music from supported sources (YouTube, SoundCloud)
- 🎨 Modern, intuitive dark-themed UI
- 🔍 Real-time search with concurrent source queries

## Installation

### Prerequisites

- Python 3.8 or higher
- **Audio Player** (required for playback):
  - **VLC Media Player** (recommended): [Download VLC](https://www.videolan.org/)
  - **OR FFmpeg** (includes ffplay): [Download FFmpeg](https://ffmpeg.org/download.html)
- **FFmpeg** (required for audio conversion when downloading)
  - Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt-get install ffmpeg` or `sudo yum install ffmpeg`

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Spotify Integration (Optional)

For Spotify integration, you need to:

1. Create a Spotify app at [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create a `.env` file in the project root with your credentials:
```
SPOTIFY_CLIENT_ID=your_client_id
SPOTIFY_CLIENT_SECRET=your_client_secret
SPOTIFY_REDIRECT_URI=http://localhost:8888/callback
```

Note: Spotify search will work, but direct playback/download requires Spotify Premium API access.

## Usage

### Running the Application

```bash
python run.py
```

Or directly:
```bash
python src/spotify_like/main.py
```

### Using the Application

1. **Search**: Type your search query in the search bar and click "Search" or press Enter
2. **Filter Sources**: Use the checkboxes to enable/disable YouTube, SoundCloud, or Spotify
3. **Play Music**: Double-click a track or select it and click "Play"
4. **Download**: Select a track and click "Download Selected" (works for YouTube and SoundCloud)

### Audio Playback

The application requires **VLC Media Player** or **FFmpeg** (with ffplay) for audio playback. These players can handle stream URLs from YouTube and SoundCloud.

**Installation:**
- **VLC** (recommended): Download from https://www.videolan.org/ - works on all platforms
- **FFmpeg**: Download from https://ffmpeg.org/download.html - includes ffplay for playback

**Note:** Windows Media Player and other basic players cannot handle stream URLs, so they are not used.

## Notes

- **YouTube & SoundCloud**: Full support for search, playback, and download
- **Spotify**: Search only (requires API credentials). Playback/download requires Premium API access
- Downloads are saved to `~/Music/SpotifyLike/` by default
- The application uses concurrent searches for faster results

## Troubleshooting

- **No audio playback**: Install VLC media player for best compatibility
- **Download fails**: Ensure FFmpeg is installed and in your PATH
- **Spotify search not working**: Check your `.env` file has correct credentials
- **Slow searches**: Disable sources you don't need using the filter checkboxes
