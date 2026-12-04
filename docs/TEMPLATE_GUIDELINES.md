# Template guidelines — for session 00 only

Session 00 reads this file once, decides, and deletes it in its own PR. Later sessions never
see it: what survives lives in `AGENTS.md`, `MASTER_PLAN.md` → Constraints, `make/*.mk`,
`config/` or a lint rule.

## How to use it

For each guideline below, **challenge it before adopting it**: say in one line what it costs
this project and what would happen without it. Then pick one:

- **Adopt** — into `AGENTS.md` only if every session needs it; into `MASTER_PLAN.md` →
  Constraints if it is about this project's domain. Prefer enforcement over prose: a lint
  rule, a type-checker flag, an import contract or a test beats a sentence, because it costs
  no tokens and does not rely on being obeyed.
- **Adapt** — keep the intent, change the rule to fit the stack or the domain.
- **Reject** — it does not fit. One line in the decision is enough.

Record the result in one decision (`docs/decisions/`): adopted, adapted, rejected, each with
its reason. Keep `AGENTS.md` lean: it is loaded on every turn of every session.

**The template itself is not sacred either.** Any file, workflow, check, prompt or rule of
this repository may be changed, replaced or removed if that makes it work better for this
project. Challenge the template as you challenge these guidelines, and record each change.

## Python

- Pydantic v2 only; domain models frozen with `extra="forbid"` (`myproject.domain.DomainModel`).
- `mypy --strict` on `src/`. Architecture boundaries as import-linter contracts in
  `pyproject.toml`; each new layer gets its contract in the same PR.
- HTTP with `httpx`, mocked in tests with `respx` (added with the first HTTP client).
- `pytest -n auto` (pytest-xdist): about 1 s slower on a tiny suite, a third faster on a large one.

## Any language

- The strictest settings the language offers, enforced by `make check`: TypeScript `strict`,
  `go vet` plus `staticcheck`, `cargo clippy -- -D warnings`, and so on.
- Timezone-aware UTC datetimes; local time only at the edges, through the tz database.
- Exact decimals wherever money is (`Decimal` in Python); never floats.
- No mutable module-level state. With concurrent I/O, one async model, and no blocking calls
  inside it.
- `config/defaults/` holds expert defaults and `config/owner.yaml` the owner's overrides,
  validated at start-up; a missing or invalid key stops the program with a clear message.
- `docs/knowledge/` findings tagged with the route and the date observed.

## Sessions

- Pick each session's model and effort for its work: the most capable model for design,
  money paths and tricky debugging; a lighter one for mechanical sessions (renames, docs,
  wiring well-specified pieces).
- Each prompt's Read list names files in backticks with the §§ it needs
  (`` `docs/MASTER_PLAN.md` §§ 2–4 ``), so `make context` hands over exactly that slice.
