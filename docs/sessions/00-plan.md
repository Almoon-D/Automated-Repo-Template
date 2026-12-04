# Session 00 — Plan the project

Model and effort: Opus 5.5, high. The owner is not technical: talk to them in Spanish, in
plain words, one short question at a time. The files you write are in English (AGENTS.md →
Language); summarise them for the owner in Spanish.

## Goal

Turn the owner's idea into a plan that later sessions can build without asking again:
`docs/MASTER_PLAN.md` filled in, the sessions written, and the repository renamed.

## Steps

1. If `scripts/init_project.py` still exists, ask for the project's name and run it
   (`python3 scripts/init_project.py <name> --author "<owner>" --github-user <user>`), then
   `uv lock`.
2. Interview the owner until you can fill every section of `MASTER_PLAN.md`: what it must do
   and for whom; what it must never do; budget (free tiers, paid APIs, LLM spend); data
   sources; where it runs; what "done" looks like. Offer options with a recommendation when
   they do not know; never leave a section empty.
3. Choose the languages yourself; do not ask the owner. Pick the best fit for each part of
   the project (where it runs, its libraries and ecosystem, what the owner already uses);
   Python is the template's tooling, not a requirement for the product. Run
   `make toolchains L="<names>"` and take the newest release of each (the newest LTS where
   the catalog says `track = "lts"`); never quote a version from memory. Record the choice
   and the rejected alternatives in `docs/decisions/` and tell the owner in one plain line
   each. The session that adds a language pins that version in the file `make toolchains`
   names and adds its Dependabot ecosystem; from then on the monthly toolchains workflow
   keeps it current. A language missing from `scripts/toolchains.toml` gets its entry
   there in the same session.
4. Write the one-sentence description of the project in three places: `README.md` (first
   line, in Spanish), `description` in `pyproject.toml` and the package docstring in
   `src/<name>/__init__.py` (in English). Fill `MASTER_PLAN.md`. Its hard limits also go to
   AGENTS.md → Hard rules, each with how code will enforce it; the project's own rules
   (money, time zones, concurrency) go to Constraints.
5. Split the build into sessions, each small enough for one session and ending in something
   the owner can see or run. Write `docs/sessions/01-<slug>.md` onwards in the format of
   `docs/sessions/TEMPLATE.md` (Goal, Read, Build, DO NOT BUILD, Done when, model and effort)
   and list them in ROADMAP → "What runs next". Each Read list names files in backticks
   with the §§ they need, so `make context S=<id>` hands over exactly that.
6. Work through `docs/TEMPLATE_GUIDELINES.md` as it says: challenge each guideline, then
   adopt, adapt or reject it, and change any part of the template that would work better
   another way for this project. One decision records the outcome; then delete the file.
7. Record the choices that shaped the plan in `docs/decisions/`.

## DO NOT BUILD

- Application code. This session writes the plan; session 01 builds.

## Done when

- The owner has read the session list and agreed to it, and `make check` is green.
- `docs/TEMPLATE_GUIDELINES.md` is gone and its decision is recorded.
- The version stays 0.0.0: session 01 releases 0.1.0. Move this file to `docs/sessions/done/`.
- The report (AGENTS.md → End-of-session protocol) gives the plan in Spanish — the goal, the
  hard limits and every session with what the owner will see at its end — and the prompt
  for session 01.
