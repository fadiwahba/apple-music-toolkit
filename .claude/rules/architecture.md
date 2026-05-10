# Architecture

## Overview

A collection of standalone Python CLI scripts for downloading, renaming, and importing music on macOS. No framework, no server — each script is an independent entry point run directly via `uv run python <script.py>`.

## Key Files

```
apple-music-toolkit/
├── download_music.py   # Download audio from YouTube via yt-dlp, convert to MP3, add metadata
├── rename_tracks.py    # Normalise/clean MP3 filenames in a directory
├── import_to_music.py  # Import MP3 files into macOS Music app via AppleScript
├── util.py             # Shared helpers: directory utils, MP3 iteration, subprocess streaming
├── pyproject.toml      # Project metadata and dependencies (uv)
├── uv.lock             # Locked dependency tree
└── docs/               # Specs and implementation plans (Claude superpowers)
```

## Suggested Workflow

1. `download_music.py` — fetch audio from YouTube → saved as MP3 in `~/Music/downloaded-music/` (override via `DOWNLOAD_MUSIC_OUTPUT_DIR` or `--output`)
2. `rename_tracks.py` — clean filenames in the download directory
3. `import_to_music.py` — import cleaned MP3s into macOS Music app

## Shared Module

`util.py` provides:
- `ensure_directory(path)` — mkdir -p wrapper
- `resolve_directory(path_text)` — expand and resolve a path string
- `iter_mp3_files(directory)` — sorted list of `.mp3` files in a directory
- `read_track_tags(path)` — read `(artist, title)` from ID3 `TPE1`/`TIT2` frames; returns `(None, None)` if no tag header or frame missing
- `run_streaming_command(command)` — subprocess with live stdout streaming

## Data Flow

```
YouTube URL
  → download_music.py (yt-dlp)
  → ~/Music/downloaded-music/<title>.mp3
  → rename_tracks.py
  → cleaned filename
  → import_to_music.py (AppleScript)
  → macOS Music.app library
```

## External Services

- **YouTube** — source URLs for yt-dlp (no API key; optionally uses browser cookies)
- **macOS Music.app** — import target via AppleScript (local only)

## Boundaries — DO NOT cross without asking

<!-- Files / directories that shouldn't be touched casually:
- uv.lock — regenerate via `uv sync`, never edit manually
- .venv/ — managed by uv, never commit
-->

## Metadata Resolution

`import_to_music.py` resolves artist/title per track via `resolve_metadata(path)`:

1. **ID3 tags first** — read `TPE1`/`TIT2` from the MP3 (yt-dlp writes these via `--add-metadata`).
2. **Filename fallback** — `split_filename` strips a leading `NN -` track-number prefix, then splits on the first `-`.

There is **no curated artist list**. Do not reintroduce `KNOWN_ARTISTS` or any hardcoded prefix-matching scheme — tags are the source of truth, and the filename fallback is intentionally minimal.

## Known Gotchas

- After `rename_tracks.py` runs, every space inside artist/title becomes `-`, destroying the `Artist - Title` boundary. **Filename-only fallback cannot recover artist/title from renamed files** — ID3 tags are the only reliable source. Always run `import_to_music.py` against MP3s that still have their yt-dlp-written tags.
- `import_to_music.py` does **not** apply `.title()` casing. Tag values are written verbatim (preserves Arabic, prevents mangling like `C-Line Dion`). Filename-derived names land lowercase.
