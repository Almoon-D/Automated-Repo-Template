# 0003 — Language versions are read live, for any language

- Date: 2026-12-04 · Status: accepted · Inherited from the repository template
- Decision: `make toolchains` (`scripts/toolchains.py`, catalog in `scripts/toolchains.toml`)
  reads the newest stable and LTS release of each language from endoflife.date (API, then
  its GitHub mirror) or the npm registry. Session 00 offers languages from it; maintenance
  uses it to find pinned languages that fell behind. Python stays the default, not a limit.
- Rejected: versions written in the template (stale within months); one official source per
  language (a dozen formats, most blocked by cloud network policies); `uv python list` for
  Python (lists betas as newest when uv is old).
- Cost: no CI minutes; tests use fixtures, the command runs only by hand.
