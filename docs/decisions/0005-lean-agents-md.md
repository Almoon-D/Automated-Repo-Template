# 0005 — A lean AGENTS.md; optional guidelines challenged once by session 00

- Date: 2026-12-04 · Status: accepted · Inherited from the repository template · Supersedes
  the AGENTS.md item of 0002
- Context: AGENTS.md is loaded on every turn of every session; stack-specific rules cost
  tokens in projects they do not fit.
- Decision: AGENTS.md keeps only what every session needs. Stack and domain rules live in
  `docs/TEMPLATE_GUIDELINES.md`: session 00 challenges each, adopts, adapts or rejects it
  (preferring enforcement by a check over prose), may change any part of the template, then
  deletes the file. `make context S=<id>` prints the slices a prompt's Read list names.
- Rejected: one fixed rule set for every project; owner ruling over 0002's "keep it whole".
