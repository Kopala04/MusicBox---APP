"""Simple test script to check if VLC can be found."""

import shutil
import os
import platform

def find_vlc():
    """Test VLC detection."""
    print("Testing VLC detection...\n")
    
    # Check PATH
    vlc_in_path = shutil.which("vlc")
    print(f"VLC in PATH: {vlc_in_path}")
    
    # Check common Windows paths
    if platform.system() == "Windows":
        common_paths = [
            r"C:\Program Files\VideoLAN\VLC\vlc.exe",
            r"C:\Program Files (x86)\VideoLAN\VLC\vlc.exe",
            os.path.expanduser(r"~\AppData\Local\Programs\VideoLAN\vlc.exe"),
        ]
        
        print("\nChecking common installation paths:")
        for path in common_paths:
            exists = os.path.exists(path)
            print(f"  {path}: {'✓ EXISTS' if exists else '✗ NOT FOUND'}")
            if exists:
                print(f"    Full path: {os.path.abspath(path)}")

if __name__ == "__main__":
    find_vlc()

