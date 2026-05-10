# Design: `/project-init` Command

**Date:** 2026-05-10  
**Status:** Approved

---

## Overview

A global user-level slash command (`/project-init`) that initialises Claude files in any project by:
1. Exploring the codebase deeply to infer real values
2. Presenting a discovery summary for user confirmation (skippable via argument)
3. Writing populated template files — skipping any that already exist

---

## Files Created

### Command
- `~/.claude/commands/project-init.md` — the slash command

### Templates (moved from `/Users/fady/Ai-templates/claude/`)
- `~/.claude/templates/CLAUDE.md`
- `~/.claude/templates/.claude/rules/stack.md`
- `~/.claude/templates/.claude/rules/architecture.md`
- `~/.claude/templates/.claude/rules/conventions.md`
- `~/.claude/templates/.claude/rules/commands.md`

---

## Command Invocation

```
/project-init           # with discovery gate (interactive)
/project-init --yes     # skip discovery gate (fully automatic)
/project-init auto      # any non-empty $ARGUMENTS skips the gate
```

---

## Phase 1 — Template Check

- Verify `~/.claude/templates/` exists and contains all 5 expected template files.
- If any are missing, stop immediately with a clear error:
  ```
  ERROR: Missing template files in ~/.claude/templates/
  Expected:
    CLAUDE.md
    .claude/rules/stack.md
    .claude/rules/architecture.md
    .claude/rules/conventions.md
    .claude/rules/commands.md
  Please restore or recreate the templates before running /project-init.
  ```

---

## Phase 2 — Deep Codebase Exploration

Read and infer from the following sources (in order):

| Source | Purpose |
|---|---|
| `package.json` / `pyproject.toml` / `Cargo.toml` / `go.mod` | Language, framework, version, scripts |
| Lock files (`pnpm-lock.yaml`, `bun.lockb`, `package-lock.json`, `yarn.lock`) | Package manager detection |
| `tsconfig.json` / `jsconfig.json` | TS strict mode, path aliases (`@/`) |
| Config files (`next.config.*`, `vite.config.*`, `astro.config.*`, etc.) | Framework specifics |
| Top-level directory structure (`ls -la`) | Monorepo vs single app, key folders |
| `src/` or `app/` directory sample (up to 10 files) | Naming conventions, import patterns, component style |
| `.env.example` / `.env.local` (if present) | Environment setup clues |
| `README.md` (first 50 lines if present) | Context, project purpose |
| `Dockerfile` / `docker-compose.yml` (if present) | Infrastructure clues |
| CI config (`.github/workflows/*.yml`) | Deploy and quality gate commands |
| `Makefile` / `justfile` (if present) | Custom command discovery |

Build a **discovery object** with these fields:

```
language:         e.g. TypeScript, Python, Go
framework:        e.g. Next.js 15 (App Router)
ui_library:       e.g. React 19
styling:          e.g. Tailwind CSS v4, shadcn/ui
state:            e.g. Zustand + TanStack Query
forms:            e.g. React Hook Form + Zod
runtime:          e.g. Node.js 22
backend_framework: e.g. Next.js Route Handlers
database:         e.g. PostgreSQL 16 + Prisma
auth:             e.g. Auth.js
package_manager:  e.g. pnpm 9
monorepo:         e.g. Turborepo / none
linter:           e.g. ESLint flat config
formatter:        e.g. Prettier
test_runner:      e.g. Vitest
host:             e.g. Vercel / Hetzner / unknown
ci_cd:            e.g. GitHub Actions
container:        e.g. Docker / none
dev_command:      e.g. pnpm dev
build_command:    e.g. pnpm build
test_command:     e.g. pnpm test
lint_command:     e.g. pnpm lint
typecheck_command: e.g. pnpm typecheck
key_directories:  list of top-level dirs with purpose
naming_convention: e.g. PascalCase components, camelCase utils
import_alias:     e.g. @/ → src/
ts_strict:        true/false/unknown
commit_style:     e.g. Conventional Commits / unknown
branch_pattern:   e.g. feat/, fix/, chore/ / unknown
```

For any field that cannot be determined, use `unknown` — never guess or fabricate.

---

## Phase 3 — Discovery Gate

**Skip this phase entirely if `$ARGUMENTS` is non-empty.**

Present the discovery object as a human-readable summary:

```
DISCOVERY SUMMARY — /project-init
──────────────────────────────────────────
Language / Runtime:   TypeScript · Node.js 22
Framework:            Next.js 15 (App Router)
Styling:              Tailwind CSS v4 + shadcn/ui
Package manager:      pnpm 9
Database:             PostgreSQL 16 + Prisma
Auth:                 Auth.js

Commands detected:
  dev:        pnpm dev
  build:      pnpm build
  test:       pnpm test
  lint:       pnpm lint
  typecheck:  pnpm typecheck

Key directories:
  src/app/      Next.js App Router routes
  src/components/ UI components (PascalCase)
  src/lib/      Utilities
  src/server/   Server-only code

Unknown fields: host, ci/cd
──────────────────────────────────────────
Proceed with these values? (yes to confirm, or describe corrections)
```

Wait for user response before Phase 4. If the user provides corrections, update the discovery object and confirm the changes before proceeding.

---

## Phase 4 — Write Files

Write the following files, **skipping any that already exist**:

### Files written

| Target path | Source | Notes |
|---|---|---|
| `CLAUDE.md` | `~/.claude/templates/CLAUDE.md` | Populated as-is (references rule files) |
| `.claude/rules/stack.md` | `~/.claude/templates/.claude/rules/stack.md` | Placeholders replaced with discovery values |
| `.claude/rules/architecture.md` | `~/.claude/templates/.claude/rules/architecture.md` | Key directories section populated |
| `.claude/rules/conventions.md` | `~/.claude/templates/.claude/rules/conventions.md` | Populated; non-applicable sections removed |
| `.claude/rules/commands.md` | `~/.claude/templates/.claude/rules/commands.md` | Commands section populated with detected commands |
| `KNOWLEDGE_BASE.md` | Generated | Empty scaffold with standard sections |
| `.claudeignore` | Generated | Standard ignores + project-specific inferences |

### Placeholder replacement rules

- Replace every `<!-- e.g. ... -->` comment with the discovered value
- If a value is `unknown`, leave the comment placeholder intact so the user knows to fill it
- Remove entire sections that are clearly not applicable (e.g., remove the "CMS" line from stack.md if no CMS was detected)

### KNOWLEDGE_BASE.md scaffold

```markdown
# Knowledge Base

> Authoritative source of truth for architectural decisions, conventions, gotchas, and persistent learnings.
> Updated via `/sync-knowledge`. Keep lean — only information that changes future behaviour belongs here.

## Architecture Decisions

## Known Gotchas

## Integration Constraints

## Workflow Conventions
```

### .claudeignore content

Standard ignores always included:
```
node_modules/
.git/
dist/
build/
.next/
.nuxt/
out/
coverage/
*.log
*.lock
.DS_Store
.env*
*.pem
```

Project-specific additions based on discovery:
- If Next.js detected: `.next/`, `out/`
- If Python detected: `__pycache__/`, `*.pyc`, `.venv/`, `venv/`
- If Docker detected: (no additions — Dockerfile itself is useful context)
- If monorepo detected: each `packages/*/node_modules/`

### Final report

```
/project-init complete
──────────────────────────────────────────
Created:
  ✓ CLAUDE.md
  ✓ .claude/rules/stack.md
  ✓ .claude/rules/architecture.md
  ✓ .claude/rules/conventions.md
  ✓ .claude/rules/commands.md
  ✓ KNOWLEDGE_BASE.md
  ✓ .claudeignore

Skipped (already existed):
  — (none)

Unknown fields left as placeholders:
  stack.md → host, ci/cd
──────────────────────────────────────────
Run /sync-knowledge after your first session to start populating KNOWLEDGE_BASE.md.
```

---

## Constraints

- Never overwrite existing files — skip silently and report in the final summary
- Never fabricate values — use `unknown` and leave placeholders
- Never write `.env*` files or credentials
- `$ARGUMENTS` check is case-insensitive; any non-empty string skips Phase 3
