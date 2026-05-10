from __future__ import annotations

import argparse
import importlib.util
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from util import ensure_directory, run_streaming_command

DEFAULT_OUTPUT_DIR = Path(
    os.environ.get("DOWNLOAD_MUSIC_OUTPUT_DIR", "~/Music/downloaded-music")
).expanduser()
DEFAULT_BROWSER = os.environ.get("DOWNLOAD_MUSIC_BROWSER", "chrome")
SUPPORTED_BROWSERS = (
    "brave",
    "chrome",
    "chromium",
    "edge",
    "firefox",
    "opera",
    "safari",
    "vivaldi",
    "whale",
)
MIN_YT_DLP_PYTHON = (3, 10)


def resolve_default_browser() -> str:
    return DEFAULT_BROWSER if DEFAULT_BROWSER in SUPPORTED_BROWSERS else "chrome"


def build_output_template(output_dir: Path) -> str:
    collection_folder = "%(playlist_title|downloaded)s"
    track_name = "%(playlist_index&{} - |)s%(title)s.%(ext)s"
    return str(output_dir / collection_folder / track_name)


def build_thumbnail_template(output_dir: Path) -> str:
    collection_folder = "%(playlist_title|downloaded)s"
    return str(output_dir / collection_folder / "cover.%(ext)s")


def has_supported_yt_dlp_python(python_executable: str) -> bool:
    try:
        result = subprocess.run(
            [
                python_executable,
                "-c",
                (
                    "import sys, yt_dlp; "
                    f"raise SystemExit(0 if sys.version_info >= {MIN_YT_DLP_PYTHON} else 1)"
                ),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
    except OSError:
        return False

    return result.returncode == 0


def build_yt_dlp_extra_args() -> list[str]:
    extra_args = []

    if shutil.which("node"):
        extra_args.extend(["--js-runtimes", "node"])

    return extra_args


def build_yt_dlp_command() -> list[str]:
    if importlib.util.find_spec("yt_dlp") is not None and sys.version_info >= MIN_YT_DLP_PYTHON:
        return [sys.executable, "-m", "yt_dlp"]

    python3_executable = shutil.which("python3")
    if python3_executable and has_supported_yt_dlp_python(python3_executable):
        return [python3_executable, "-m", "yt_dlp"]

    if shutil.which("yt-dlp"):
        return ["yt-dlp"]

    raise RuntimeError(
        "No supported yt-dlp runtime found. Install yt-dlp for python3.10+ or add yt-dlp to PATH."
    )


def build_download_command(
    url: str, output_dir: Path, cookies_from_browser: str | None
) -> list[str]:
    command = build_yt_dlp_command()
    command.extend(build_yt_dlp_extra_args())

    if cookies_from_browser:
        command.extend(["--cookies-from-browser", cookies_from_browser])

    command.extend(
        [
            "-x",
            "--audio-format",
            "mp3",
            "--audio-quality",
            "0",
            "--yes-playlist",
            "--output",
            build_output_template(output_dir),
            "--output",
            "thumbnail:",
            "--output",
            f"pl_thumbnail:{build_thumbnail_template(output_dir)}",
            "--add-metadata",
            "--write-thumbnail",
            url,
        ]
    )

    return command


def run_command(command: list[str]) -> int:
    returncode = run_streaming_command(command)

    if returncode == 0:
        print("\n✓ Download completed successfully.")
        return 0

    print(f"\n✗ Download failed with exit code {returncode}")
    return returncode


def download_youtube_audio(
    url: str,
    output_dir: Path,
    cookies_from_browser: str | None = None,
    dry_run: bool = False,
) -> int:
    command = build_download_command(url, output_dir, cookies_from_browser)

    if dry_run:
        print(f"Dry run: {url}")
        print(f"Output root: {output_dir}")
        print("Command:")
        print(shlex.join(command))
        return 0

    ensure_directory(output_dir)

    print(f"Starting download from: {url}")

    return run_command(command)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download YouTube audio as MP3")
    parser.add_argument("url", help="YouTube URL (video or playlist)")
    parser.add_argument(
        "--output",
        "-o",
        default=str(DEFAULT_OUTPUT_DIR),
        help="Output directory. Defaults to ~/Music/downloaded-music.",
    )
    parser.add_argument(
        "--cookies-from-browser",
        choices=SUPPORTED_BROWSERS,
        default=resolve_default_browser(),
        help=(
            "Load browser cookies through yt-dlp for sites that require authenticated playback. "
            f"Defaults to {resolve_default_browser()}. Set DOWNLOAD_MUSIC_BROWSER to override."
        ),
    )
    parser.add_argument(
        "--no-cookies-from-browser",
        action="store_true",
        help="Disable browser-cookie loading for this run.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the resolved yt-dlp command without downloading anything.",
    )

    return parser.parse_args()


def main() -> int:
    args = parse_args()
    cookies_from_browser = None if args.no_cookies_from_browser else args.cookies_from_browser
    output_dir = Path(args.output).expanduser()
    return download_youtube_audio(
        args.url,
        output_dir,
        cookies_from_browser,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    sys.exit(main())
