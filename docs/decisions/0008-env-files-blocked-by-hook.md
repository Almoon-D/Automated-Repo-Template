# 0008 — A hook, not a rule, keeps agents away from .env files

- Date: 2026-12-04 · Status: accepted · Inherited from the repository template
- Decision: a Claude Code PreToolUse hook (`scripts/guard_env.py`, wired in
  `.claude/settings.json`) blocks any file tool or shell command that touches `.env` or
  `.env.<name>` (and Grep inside them); names ending in `.example`, `.template` or `.sample`
  stay editable. Best effort: a shell glob gets past it; a commit message naming `.env` is refused. Rules a
  check already enforces leave AGENTS.md (e.g. "every language is checked": `make check`
  says what to do when it fails).
- Rejected: a sentence in AGENTS.md (costs tokens on every turn, relies on obedience);
  `permissions.deny` (its `.env.*` pattern would also block the example file).
