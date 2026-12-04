# 0004 — Pinned languages update themselves monthly; session 00 picks the languages

- Date: 2026-12-04 · Status: accepted · Inherited from the repository template
- Decision: `.github/workflows/toolchains.yml` runs `make toolchains-update` on the 2nd of
  each month: pins marked `update = true` move to the newest release out for 30 days
  (`track = "lts"` for Node and Java), then `uv lock` and `make check`; green → it opens and
  squash-merges a pull request, red → it leaves it open with `needs-owner`. Session 00
  chooses the languages itself and records why, instead of asking a non-technical owner.
- Rejected: Dependabot (does not move runtime pins such as `.python-version`); auto-merging
  without a test on the new toolchain; asking the owner to pick languages.
- Cost: one run a month, about 1 minute (3 when it updates). Needs "Allow GitHub Actions to
  create and approve pull requests".
