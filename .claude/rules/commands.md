# Project Commands

## Setup

```bash
uv venv --python 3.12    # create virtual environment
uv sync                  # install dependencies from uv.lock
```

## Running Scripts

```bash
uv run python download_music.py "https://youtube.com/..."          # download audio (default: ~/Music/downloaded-music)
uv run python rename_tracks.py ~/Music/downloaded-music/<album>     # clean filenames
uv run python import_to_music.py ~/Music/downloaded-music/<album>   # import to Music.app
```

## Quality Gates

```bash
ruff check .             # lint (E, F, I rules)
ruff check . --fix       # lint + auto-fix
ruff format .            # format
ruff format . --check    # format check only (no write)
```

Before declaring any task "done", run: `ruff check . && ruff format . --check`.

## Dependencies

```bash
uv add <package>         # add a dependency
uv sync                  # sync environment to lockfile
uv lock                  # regenerate uv.lock without installing
```

## Git Workflow

- Branch names: `feat/<short-desc>`, `fix/<short-desc>`, `chore/<short-desc>`
- Never `git push --force` to a shared branch.

## Environment

- No `.env` file — configuration via environment variables or CLI arguments.
- `DOWNLOAD_MUSIC_OUTPUT_DIR` (default `~/Music/downloaded-music`) and `DOWNLOAD_MUSIC_BROWSER` (default `chrome`) override per-run defaults in `download_music.py`.
