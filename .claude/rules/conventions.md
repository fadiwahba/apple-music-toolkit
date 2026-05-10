> ⚠️  This project uses Python. The conventions below are TypeScript/React defaults from the template — update them to match the actual language and stack.

# Code Conventions

## Python

- Python 3.12+ features are fair game (match statements, `tomllib`, improved type hints).
- Type hints on all function signatures. Use `from __future__ import annotations` for forward refs.
- `from pathlib import Path` for all filesystem operations — never raw strings with `os.path`.
- Prefer explicit `return` types on public functions.
- No `Any` — narrow types properly.
- Use `UPPER_CASE` for module-level constants.

## File & Naming

| Kind | Convention | Example |
|---|---|---|
| Script file | `snake_case.py` | `download_music.py` |
| Utility module | `snake_case.py` | `util.py` |
| Function | `snake_case` | `iter_mp3_files()` |
| Constant | `UPPER_SNAKE_CASE` | `DEFAULT_OUTPUT_DIR` |
| Class (if added) | `PascalCase` | `TrackMetadata` |

## CLI Scripts

- Use `argparse` for argument parsing — already the project standard.
- Print user-facing messages with `print()`. Use `✓` / `✗` prefix conventions already in `util.py`.
- Exit with `sys.exit(1)` on error, `sys.exit(0)` on success.
- Scripts should be runnable via `uv run python <script.py>` without activation.

## Imports

- Standard library first, then third-party (`yt-dlp`), then local (`util`).
- One import per line.
- Use `from __future__ import annotations` as the very first import in every file.

## Don't

- Don't use `os.path` — use `pathlib.Path`.
- Don't hardcode paths — use `Path(os.environ.get(..., "default")).expanduser()` pattern already established.
- Don't catch broad `Exception` — catch specific exceptions and let others propagate.
- Don't add comments that explain *what* — code is self-documenting. Only add *why* comments.
- Don't introduce new dependencies without asking the user first.
