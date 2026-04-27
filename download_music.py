import os
import subprocess
import argparse
import sys

def download_youtube_audio(url, output_dir):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created directory: {output_dir}")

    print(f"Starting download from: {url}")
    
    # yt-dlp command to download audio as mp3
    command = [
        "yt-dlp",
        "-x",  # Extract audio
        "--audio-format", "mp3",
        "--audio-quality", "0",  # Best quality
        "--yes-playlist",
        "--output", f"{output_dir}/%(title)s.%(ext)s",
        "--add-metadata",
        "--embed-thumbnail",
        url
    ]

    try:
        # We run this and capture output to monitor for bugs/behavior
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True
        )

        for line in process.stdout:
            print(line.strip())

        process.wait()

        if process.returncode == 0:
            print("\n✓ Download completed successfully.")
        else:
            print(f"\n✗ Download failed with exit code {process.returncode}")

    except Exception as e:
        print(f"\n✗ Error running yt-dlp: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download YouTube audio as MP3")
    parser.add_argument("url", help="YouTube URL (video or playlist)")
    parser.add_argument("--output", "-o", default=".", help="Output directory")
    
    args = parser.parse_args()
    
    download_youtube_audio(args.url, args.output)
