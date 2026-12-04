# 0008 — A hook, not a rule, keeps agents away from .env files

- Date: 2026-12-04 · Status: accepted · Inherited from the repository template
- Decision: a Claude Code PreToolUse hook (`scripts/guard_env.py`, wired in
  `.claude/settings.json`) blocks any file tool or shell command that touches `.env` or
  `.env.<name>`; `.env.example`, `.env.template` and `.env.sample` stay editable. Rules a
  check already enforces leave AGENTS.md (e.g. "every language is checked": `make check`
  says what to do when it fails).
- Rejected: a sentence in AGENTS.md (costs tokens on every turn, relies on obedience);
  `permissions.deny` (its `.env.*` pattern would also block the example file).
