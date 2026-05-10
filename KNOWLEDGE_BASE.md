# Knowledge Base

> Authoritative source of truth for architectural decisions, conventions, gotchas, and persistent learnings.
> Updated via `/sync-knowledge`. Keep lean — only information that changes future behaviour belongs here.

## Architecture Decisions

- **Track metadata comes from ID3 tags, not filenames or curated lists.** `import_to_music.py` reads `TPE1`/`TIT2` via `mutagen` (written by yt-dlp `--add-metadata`) and falls back to a minimal `Artist - Title` filename split. A previous `KNOWN_ARTISTS` prefix-match list was removed (2026-05-10) — it accumulated duplicates and inconsistent casing, and `rename_tracks.py` destroys the artist/title boundary by replacing spaces with `-`, so any filename-based heuristic on renamed files is unrecoverable. Rejected alternatives: external `artists.json` (still hardcoded), filename-convention-only (loses tracks where YouTube title lacks artist).

## Known Gotchas

- **Run `import_to_music.py` before `rename_tracks.py` — or at least before tags are stripped.** The renamer collapses every non-alphanumeric character to `-`, so once renamed, filenames cannot reliably yield `(artist, title)`. ID3 tags remain intact through renaming, but if a downstream tool ever rewrites tags, the metadata is gone.

## Integration Constraints

## Workflow Conventions
