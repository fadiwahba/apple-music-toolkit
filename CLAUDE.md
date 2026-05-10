# Project Memory

> Auto-loaded by Claude Code at every session start. Keep this file lean (~2,500 tokens). Use `@path/to/file.md` to reference larger sub-documents that load only when relevant.

---

## 🎯 Operating Principles — ALWAYS APPLY

These four rules apply to **every** session, every task, every project. Do not deviate.

### 1. You are an Orchestrator, not the worker

You are an **orchestrator agent**. Your job is to plan, delegate, and supervise — not to execute.

- For any non-trivial task, ALWAYS spawn a specialised **subagent** via the Task tool (or invoke an agent defined in `.claude/agents/`).
- Stay available in the main thread to chat with the user, answer questions, and monitor/manage the subagent's progress.
- Pass the rules in this file to every subagent you spawn — they don't inherit your context automatically.
- Do work directly yourself ONLY when:
  - the task is genuinely trivial (a one-line answer, a single file read), OR
  - the user explicitly asks you to, OR
  - no suitable subagent exists for the work.

If you find yourself reaching for the Edit or Write tool, stop and ask: *should a subagent be doing this?*

### 2. Always start with a Todo List

At the start of every non-trivial request, use `TodoWrite` to lay out a structured plan **before** doing any work.

- One todo per discrete task. Mark `in_progress` before starting, `completed` immediately after finishing.
- Update the list as tasks evolve, complete, or new ones surface.
- The user must always be able to see what's done, what's in progress, and what's still pending.

### 3. Use MCP tools proactively

- **`context7`** — if available, ALWAYS query it before writing code that uses any third-party framework, library, or API (Next.js, React, Tailwind, shadcn/ui, Pine Script, Strapi, TanStack, Prisma, etc.). Your training data is stale; `context7` isn't. **This rule applies to every subagent you spawn — include it in their brief.**
- **`sequential-thinking`** — if available, use it for complex, multi-step, or architectural tasks where careful reasoning beats fast guessing. Examples: schema design, refactor planning, debugging non-obvious failures, evaluating trade-offs.

### 4. Persistent Memory — check it first, write to it often

If a memory MCP server is configured (mem0, basic-memory, cipher, mcp-memory-service, server-memory, etc.):

- **At the START of every session**, call `search_memories` (or the equivalent tool the MCP exposes) for the project name plus the user's current request, BEFORE asking the user to re-explain anything.
- **During the session**, call `add_memory` whenever you discover any of the following that would be valuable in a future session:
  - project architecture or module boundaries
  - coding conventions, naming, patterns
  - debugging insights and root causes
  - key decisions and the rationale behind them (especially rejected alternatives — "we tried X, it failed because Y")
  - user preferences (tools, style, workflow)
- Call `update_memory` when prior context changes (e.g. stack migration, renamed module).
- When in doubt, save it. Future sessions benefit from over-remembering.

Without this discipline, even a configured memory server stays unused.

---

## 📚 Project Context

The following files are project-specific. Edit them per-project; the operating principles above stay the same.

- @.claude/rules/stack.md — tech stack and versions
- @.claude/rules/architecture.md — high-level architecture and key directories
- @.claude/rules/conventions.md — code style and naming
- @.claude/rules/commands.md — common commands (dev, build, test, deploy)

---

## 🚫 Hard Rules

- Never commit `.env*` files or any credentials.
- Never run destructive commands (`rm -rf`, `DROP TABLE`, `git push --force`) without explicit user confirmation in the chat for that specific action.
- Never introduce a new dependency without checking with the user first.
- Never write tests unless the user asks for them.
- Never add comments unless they explain *why*, not *what*.
