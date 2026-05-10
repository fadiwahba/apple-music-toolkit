from __future__ import annotations

import re
import subprocess
from pathlib import Path

from mutagen.id3 import ID3, ID3NoHeaderError

_YOUTUBE_TITLE_SUFFIXES = (
    r"\(Official Music Video\)",
    r"\(Official Audio\)",
    r"\(Official Video\)",
    r"\(Lyrics\)",
    r"\(Lyric Video\)",
    r"\[Official Music Video\]",
    r"\[Official Audio\]",
    r"\[Official Video\]",
    r"\[Lyrics\]",
    r"\[Lyric Video\]",
    r"Music Video",
    r"Official Audio",
    r"Video Clip",
    r"\(فيديو كليب\)",
    r"الكليب الرسمي",
    r"Official Music Video",
    r"Lyrics Video",
)
_YOUTUBE_ID_PATTERN = re.compile(r"\[[a-zA-Z0-9_-]{11}\]")
_WHITESPACE_PATTERN = re.compile(r"\s+")


def ensure_directory(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def resolve_directory(path_text: str) -> Path:
    return Path(path_text).expanduser().resolve()


def iter_mp3_files(directory: Path) -> list[Path]:
    return sorted(
        path for path in directory.iterdir() if path.is_file() and path.suffix.lower() == ".mp3"
    )


def read_track_tags(path: Path) -> tuple[str | None, str | None]:
    try:
        tags = ID3(path)
    except ID3NoHeaderError:
        return None, None

    artist = tags.get("TPE1")
    title = tags.get("TIT2")
    return (
        str(artist).strip() or None if artist else None,
        str(title).strip() or None if title else None,
    )


def strip_youtube_cruft(text: str) -> str:
    for suffix in _YOUTUBE_TITLE_SUFFIXES:
        text = re.sub(suffix, "", text, flags=re.IGNORECASE)
    text = _YOUTUBE_ID_PATTERN.sub("", text)
    return _WHITESPACE_PATTERN.sub(" ", text).strip()


def run_streaming_command(command: list[str]) -> int:
    try:
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True,
        )
    except OSError as error:
        print(f"\n✗ Error running command: {error}")
        return 1

    if process.stdout is None:
        print("\n✗ Failed to capture command output.")
        return 1

    for line in process.stdout:
        print(line.rstrip())

    process.wait()
    return process.returncode
