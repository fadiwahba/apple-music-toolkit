from __future__ import annotations

import argparse
import re
from pathlib import Path

from util import iter_mp3_files, resolve_directory, strip_youtube_cruft


def clean_filename(filename: str, remove_arabic: bool = True, lowercase: bool = True) -> str | None:
    path = Path(filename)
    name = path.stem
    ext = path.suffix
    if ext.lower() != ".mp3":
        return None

    track_prefix = ""
    track_match = re.match(r"^\s*(\d{1,3})\s*[-–—:]\s*(.+)$", name)
    if track_match:
        track_number, name = track_match.groups()
        track_prefix = f"{int(track_number):02d}-"

    name = strip_youtube_cruft(name)

    if remove_arabic:
        arabic_pattern = re.compile(r"[؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿]+")
        name = arabic_pattern.sub("", name)

    if lowercase:
        name = name.lower()

    if remove_arabic:
        name = re.sub(r"[^a-zA-Z0-9]", "-", name)
    else:
        name = re.sub(r"[^\w\d]", "-", name)

    name = re.sub(r"-+", "-", name).strip("-")

    final_name = f"{track_prefix}{name}" if name else track_prefix.rstrip("-")
    return (final_name + ext.lower()) if final_name else None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", nargs="?", default=".")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--keep-arabic", action="store_true")
    parser.add_argument("--no-lowercase", action="store_false", dest="lowercase")
    parser.set_defaults(lowercase=True)

    args = parser.parse_args()
    target_dir = resolve_directory(args.directory)

    files = iter_mp3_files(target_dir)
    for file_path in files:
        new_name = clean_filename(file_path.name, not args.keep_arabic, args.lowercase)
        if new_name and file_path.name != new_name:
            if args.dry_run:
                print(f"Would rename: {file_path.name} -> {new_name}")
            else:
                new_path = file_path.with_name(new_name)
                if new_path.exists() and str(file_path).lower() != str(new_path).lower():
                    continue
                file_path.rename(new_path)
                print(f"Renamed: {file_path.name} -> {new_name}")


if __name__ == "__main__":
    main()
