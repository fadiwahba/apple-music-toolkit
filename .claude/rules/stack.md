# Tech Stack

## Language & Runtime
- **Language**: Python 3.12.6
- **Runtime**: CPython 3.12.6 (pinned via `.python-version`)

## Dependencies
- **yt-dlp[default] >=2025.10.14** — YouTube/audio download and conversion
- **mutagen** — read ID3 tags written by yt-dlp `--add-metadata`; powers metadata resolution in `import_to_music.py`

## Tooling
- **Package manager**: uv (lockfile: `uv.lock`, config in `pyproject.toml`)
- **Linter**: Ruff (line-length 100, rules: E, F, I)
- **Formatter**: Ruff (`ruff format`)
- **Test runner**: <!-- e.g. pytest -->
- **Virtual environment**: `.venv/` (managed by uv)

## Platform
- **Target OS**: macOS (import_to_music.py uses AppleScript + macOS Music app)
- **External dependency**: `node` on PATH (required by yt-dlp for YouTube JS challenge solving)

## Notes
- No web framework — pure CLI scripts
- No database — filesystem only
- No CI/CD configured
