# Music Library Utility Scripts

These scripts help download audio, normalize MP3 filenames, and import tracks into the Music app on macOS.

## Python Setup

This repo now uses a `uv`-style Python project layout so dependencies are explicit in `pyproject.toml`, similar to how `package.json` works in Node.js projects.

```bash
cd ~/Music/scripts
uv venv --python 3.12
source .venv/bin/activate
uv sync
```

This installs the Python dependency declared in `pyproject.toml`:

- `yt-dlp[default]`

## Requirements

- macOS for `import_to_music.py` because it uses AppleScript with the Music app.
- `python3.12+` for the recommended `uv` environment
- `node` on your `PATH` for yt-dlp YouTube JavaScript challenge solving
- MP3 files for the rename/import scripts

## Suggested Workflow

1. Download audio with `download_music.py`
2. Clean filenames with `rename_tracks.py`
3. Import tracks into Apple Music with `import_to_music.py`

## 1. download_music.py

Downloads audio from a YouTube video or playlist using `yt-dlp`, converts it to MP3, adds metadata, and saves playlist artwork as `cover.jpg` when available.

**Usage:**

```bash
uv run python download_music.py "https://www.youtube.com/watch?v=..."
```

```bash
uv run python download_music.py \
	--cookies-from-browser chrome \
	"https://www.youtube.com/playlist?list=PLxA687tYuMWgpiWfSijHErWDZgg4my5q-"
```

**Options:**

- `url`: YouTube video or playlist URL
- `--output`, `-o`: Output directory for downloaded files. Defaults to `downloaded-music`. `~` paths such as `~/Downloads/downloaded-music/` are supported.
- `--cookies-from-browser`: Browser cookies source for authenticated playback. Defaults to `chrome`.
- `--no-cookies-from-browser`: Disable browser cookie loading for a single run.
- `--dry-run`: Print the resolved `yt-dlp` command and output root without downloading anything.

**Default browser setting:**

- The script now defaults to `chrome`, so you do not need to pass `--cookies-from-browser chrome` every time.
- You can override the default with the `DOWNLOAD_MUSIC_BROWSER` environment variable.
- You can override the default output folder with the `DOWNLOAD_MUSIC_OUTPUT_DIR` environment variable.
- You can disable cookies for one run with `--no-cookies-from-browser`.

**Examples:**

```bash
uv run python download_music.py \
	--output ~/Downloads/downloaded-music/ \
	"https://www.youtube.com/watch?v=..."
```

```bash
export DOWNLOAD_MUSIC_OUTPUT_DIR=~/Downloads/downloaded-music/
uv run python download_music.py "https://www.youtube.com/watch?v=..."
```

```bash
uv run python download_music.py \
	--dry-run \
	"https://www.youtube.com/playlist?list=PLxA687tYuMWgpiWfSijHErWDZgg4my5q-"
```

**Behavior:**

- Creates the output directory if it does not exist
- Stores downloads under a playlist-named folder inside `downloaded-music`
- Prefixes tracks with playlist order when available
- Downloads playlists when a playlist URL is provided
- Extracts audio as MP3 at best quality
- Preserves metadata on the downloaded audio file
- Saves playlist artwork as `cover.jpg` when available
- Automatically prefers a modern `python3 -m yt_dlp` runtime when the current interpreter is too old
- Automatically enables `--js-runtimes node` when `node` is installed so yt-dlp can solve YouTube JavaScript challenges

**Notes:**

- Some YouTube playlists contain unexpected extra items. The script downloads whatever the playlist URL currently exposes through yt-dlp.
- If downloads fail on YouTube, the two main things to check are browser cookies and whether `node` is installed.

---

## 2. rename_tracks.py

Cleans MP3 filenames by removing common video suffixes, YouTube IDs, and inconsistent separators.

**Usage:**

```bash
uv run python rename_tracks.py "/Users/fady/Music/downloaded-music/Ed Sheeran ÷ (Deluxe)"
```

**Options:**

- `directory`: Directory to process. Defaults to the current directory.
- `--dry-run`: Show planned renames without changing files.
- `--keep-arabic`: Keep Arabic characters instead of stripping them.
- `--no-lowercase`: Preserve original letter casing.

**Behavior:**

- Only processes `.mp3` files
- Preserves and zero-pads leading track numbers such as `1 - ...` to `01-...`
- Converts filenames to lowercase by default
- Replaces spaces and separators with a single dash
- Removes common labels such as `Official Video`, `Official Audio`, `Lyrics`, and similar variants
- Removes bracketed 11-character YouTube IDs such as `[dQw4w9WgXcQ]`
- Skips a rename when the target filename already exists

---

## 3. import_to_music.py

Imports MP3 files into the Music app, applies track metadata, and builds a playlist that matches the album name.

**Usage:**

```bash
uv run python import_to_music.py "/Users/fady/Music/downloaded-music/Ed Sheeran ÷ (Deluxe)" --album "Divide"
```

**Options:**

- `directory`: Directory containing MP3 files. Defaults to the current directory.
- `--album`: Album name to write to imported tracks and to use as the playlist name. Defaults to the folder name when omitted.
- `--dry-run`: Show the metadata that would be imported without changing Music.app.

**Behavior:**

- Only imports `.mp3` files from the target directory
- Adds each track to the Music library through AppleScript
- Derives artist/title metadata from the filename using a built-in known-artists list and fallback parsing
- Sets album metadata on each track
- Sets `album artist` to `Various Artists`
- Marks imported tracks as compilations
- Applies `cover.jpg`, `cover.jpeg`, or `cover.png` from the album folder when present
- Creates the playlist if it does not already exist
- Adds each imported track to that playlist if it is not already there

**Example dry run:**

```bash
uv run python import_to_music.py \
	"/Users/fady/Music/downloaded-music/Ed Sheeran ÷ (Deluxe)" \
	--dry-run
```

---

## Notes

- `import_to_music.py` is macOS-specific and requires the Music app.
- If filenames are messy, run `rename_tracks.py` before importing so metadata detection is more consistent.

## How to Move Scripts to Home

If you want to move these to your home folder:

1. Create the folder: `mkdir -p ~/scripts`
2. Move the files: `mv /Users/fady/Music/scripts/* ~/scripts/`
