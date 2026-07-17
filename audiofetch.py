import os
import sys
import argparse
import subprocess
import yt_dlp

class ConsoleLogger:
    """Custom logger to intercept yt-dlp outputs and format duplicate warnings."""
    def debug(self, msg):
        if "has already been recorded in the archive" in msg:
            video_id = msg.split()[-1]
            print(f"[SKIP] YouTube ID already in cache: {video_id}")
        elif "has already been downloaded" in msg:
            print(f"[SKIP] File already exists: {msg}")

    def warning(self, msg):
        pass

    def error(self, msg):
        print(f"[ERROR] {msg}")

def download_youtube(url, output_dir):
    """Handles downloads from YouTube using yt-dlp."""
    print(f"[INFO] Initializing YouTube download engine...")
    
    options = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'download_archive': 'youtube_archive.txt',
        'nooverwrites': True,
        'ignoreerrors': True,
        'logger': ConsoleLogger(),
    }

    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])
    except Exception as e:
        print(f"[ERROR] Failed to download from YouTube: {e}")

def download_spotify(url, output_dir):
    """Handles downloads from Spotify using spotdl."""
    print(f"[INFO] Initializing Spotify download engine...")
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    original_dir = os.getcwd()
    os.chdir(output_dir)
    
    try:
        # subprocess.run will automatically output to console, 
        # spotdl has built-in duplicate skipping ("Skipping...")
        subprocess.run(["spotdl", url], check=True)
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] spotdl execution failed. Ensure it is installed correctly. Details: {e}")
    except FileNotFoundError:
        print("[ERROR] 'spotdl' command not found. Please install it via 'pip install spotdl'.")
    finally:
        os.chdir(original_dir)

def main():
    parser = argparse.ArgumentParser(
        description="AudioFetch CLI: A unified tool to download playlists from Spotify and YouTube, avoiding duplicates."
    )
    
    parser.add_argument(
        "url", 
        type=str, 
        help="The URL of the Spotify or YouTube playlist/track."
    )
    
    parser.add_argument(
        "-o", "--output", 
        type=str, 
        default="Downloads_Audio", 
        help="Target output directory (default: Downloads_Audio)"
    )

    args = parser.parse_args()
    url = args.url
    output_dir = args.output

    print("[INFO] Starting AudioFetch CLI...")
    
    if "spotify.com" in url:
        download_spotify(url, output_dir)
    elif "youtube.com" in url or "youtu.be" in url:
        download_youtube(url, output_dir)
    else:
        print("[ERROR] Unsupported URL. Please provide a valid Spotify or YouTube link.")
        sys.exit(1)

    print(f"[INFO] Process completed. Check the '{output_dir}' directory.")

if __name__ == "__main__":
    main()