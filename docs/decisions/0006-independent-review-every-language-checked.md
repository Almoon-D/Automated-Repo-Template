# 0006 — An independent reviewer before merge; every language checked

- Date: 2026-12-04 · Status: accepted; its merge rule superseded by 0009 · Inherited from the repository template
- Decision: before merging, the author starts a fresh subagent on `make prompt S=review`
  (same provider; no context of the author's). It runs `make check`, reviews the diff against
  the prompt, ticks the safety checklist and returns `merge` or `fix`; the author never ticks
  it. `make check` runs each `make/<language>.mk` over the whole repository and fails when a
  tracked file belongs to a language no file covers (`files` globs in `scripts/toolchains.toml`).
- Rejected: self-review (the author grades its own work); a reviewer from another provider
  (one subscription); checking only the files a session touched.
- Cost: no CI minutes; one subagent's tokens per review round.
