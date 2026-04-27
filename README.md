# Music Library Utility Scripts

These scripts help download audio, normalize MP3 filenames, and import tracks into the Music app on macOS.

## Requirements

- macOS for `import_to_music.py` because it uses AppleScript with the Music app.
- `python3`
- `yt-dlp` installed and available on your `PATH` for `download_music.py`
- MP3 files for the rename/import scripts

## Suggested Workflow

1. Download audio with `download_music.py`
2. Clean filenames with `rename_tracks.py`
3. Import tracks into Apple Music with `import_to_music.py`

## 1. download_music.py

Downloads audio from a YouTube video or playlist using `yt-dlp`, converts it to MP3, adds metadata, and embeds the thumbnail.

**Usage:**

```bash
python3 ~/scripts/download_music.py "https://www.youtube.com/watch?v=..." --output ~/Music/arabic/
```

**Options:**

- `url`: YouTube video or playlist URL
- `--output`, `-o`: Output directory for downloaded files. Defaults to the current directory.

**Behavior:**

- Creates the output directory if it does not exist
- Downloads playlists when a playlist URL is provided
- Extracts audio as MP3 at best quality
- Preserves metadata and embeds the thumbnail when available

---

## 2. rename_tracks.py

Cleans MP3 filenames by removing common video suffixes, YouTube IDs, and inconsistent separators.

**Usage:**

```bash
python3 ~/scripts/rename_tracks.py ~/Music/arabic/
```

**Options:**

- `directory`: Directory to process. Defaults to the current directory.
- `--dry-run`: Show planned renames without changing files.
- `--keep-arabic`: Keep Arabic characters instead of stripping them.
- `--no-lowercase`: Preserve original letter casing.

**Behavior:**

- Only processes `.mp3` files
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
python3 ~/scripts/import_to_music.py ~/Music/arabic/ --album "Mix Arabic Music"
```

**Options:**

- `directory`: Directory containing MP3 files. Defaults to the current directory.
- `--album`: Album name to write to imported tracks and to use as the playlist name. Defaults to `Mix Arabic Music`.

**Behavior:**

- Only imports `.mp3` files from the target directory
- Adds each track to the Music library through AppleScript
- Derives artist/title metadata from the filename using a built-in known-artists list and fallback parsing
- Sets album metadata on each track
- Sets `album artist` to `Various Artists`
- Marks imported tracks as compilations
- Creates the playlist if it does not already exist
- Adds each imported track to that playlist if it is not already there

---

## Notes

- `import_to_music.py` is macOS-specific and requires the Music app.
- If filenames are messy, run `rename_tracks.py` before importing so metadata detection is more consistent.

## How to Move Scripts to Home

If you want to move these to your home folder:

1. Create the folder: `mkdir -p ~/scripts`
2. Move the files: `mv /Users/fady/Music/scripts/* ~/scripts/`
