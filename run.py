"""Simple launcher script for SpotifyLike."""

import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from spotify_like.main import main

if __name__ == "__main__":
    main()

