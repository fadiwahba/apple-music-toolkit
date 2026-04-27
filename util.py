from __future__ import annotations

import subprocess
from pathlib import Path


def ensure_directory(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def resolve_directory(path_text: str) -> Path:
    return Path(path_text).expanduser().resolve()


def iter_mp3_files(directory: Path) -> list[Path]:
    return sorted(
        path
        for path in directory.iterdir()
        if path.is_file() and path.suffix.lower() == ".mp3"
    )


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