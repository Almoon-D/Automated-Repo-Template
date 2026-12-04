# AGENTS.md — myproject

<!-- One paragraph: what the project is, for whom, and the stack. Example:
     "An autonomous X for one Y. Python 3.15, Pydantic v2, <main external API>." -->

**Language.** The owner works in Spanish: talk to them, ask them questions and give them the
end-of-session report in Spanish. Every file is in English (code, comments, docs, prompts,
`CHANGELOG.md`, commits, PR titles and descriptions) except `README.md` and
`docs/GITHUB_SETTINGS.md`, which are for the owner, in Spanish.

## Read first — your slice, not whole files

1. `make prompt S=<id>` — your task (`docs/sessions/<id>-<slug>.md`). A new project starts
   with session `00` (planning).
2. `make context S=<id>` — exactly what your prompt's Read list names: the §§ of
   `docs/MASTER_PLAN.md` (the design: do not relitigate it), other files, and the ROADMAP
   lines and newest session-log entry for your session. Other §§ only when a question sends
   you there.
3. `docs/decisions/README.md` (the index), then the entries that touch your modules and the
   previous session's. Read your §§ in full before writing code.
4. `docs/knowledge/` — observed behaviour of external services: the files your work touches.

Large files (fixtures, CSVs) are inspected by script, `head` or `grep`, never read whole;
`docs/archive/` and `docs/sessions/done/` are searched, never read whole. Read at the source
whatever you port or edit, and every critical-path mechanic. If the code contradicts the
plan or your prompt, stop and report it in the PR before writing code around it.

## Hard rules (safety)

<!-- The project's non-negotiables, each one enforced in code or by a test, not only here.
     ObliskIQ's, as an example of the level of precision:
     - Money paths fail closed: unknown reply → cancel and alert.
     - Idempotency: the intent id is the client order id; look it up before any placement.
     - Kill switch must work when everything else is failing. -->

- Never print, log or commit secrets, account ids, tokens, `.env` files, keys or personal
  data. Prompts sent to LLMs carry no identifiers.
- Cloud sessions never hold production credentials. Without them, build against fixtures and
  mark checks `VERIFY-LIVE(<what>)` in code and in `docs/ROADMAP.md` → "Live verification
  queue".

## Engineering rules

- **Build for evidence.** Nothing is built "for later"; a prompt's `DO NOT BUILD` list is part
  of its scope. A session ends with something observable: a verdict, a command the owner can
  run, or a behaviour a test shows.
- **Current toolchains.** Each language at its newest stable (or LTS) release, pinned in one
  file, its ecosystem in `.github/dependabot.yml`. Versions come from
  `make toolchains L="<names>"`, never from memory; the monthly toolchains workflow moves the
  pins forward.
- **Nothing hardcoded; one owner per fact.** Values in `config/`, mechanics in code, why in
  `docs/decisions/`, observed external behaviour in `docs/knowledge/`, design in
  `MASTER_PLAN.md`. Every config key has a consumer.
- **Honest degradation.** Missing or immature input → explicit status. Never fabricate,
  silently interpolate or substitute an unlabelled proxy.
- **Tests.** No network: HTTP mocked, fixtures in `tests/fixtures/` with a note of source and
  date; live probes are commands, never tests. Critical paths need failure-branch tests. The
  coverage floor is raised on purpose, never lowered to fit.
- Documents state the current truth; history belongs in git, `CHANGELOG.md` and
  `docs/decisions/`.
- The project's own rules (stack, architecture, money, time zones, concurrency) live in
  `MASTER_PLAN.md` → Constraints.

## CI budget

A private repository on GitHub Free pays every CI run from a small monthly allowance. Run
`make check` locally and push once it is green: one push per round of fixes, never one per
fix. CI runs on pull requests only and skips prose-only changes (`docs/`, `*.md`): run
`make check` for those and say so in the PR. No new workflow, matrix or scheduled job
without a decision that states its monthly cost in minutes. CI merges Dependabot's green
minor, patch and security updates by itself; majors and red ones belong to the maintenance
session (`make prompt S=maintenance`), never to a build session.

## Session workflow

1. Work on the branch the environment gives you, or `s<NN>-<short-slug>` from an up-to-date
   `main`. One session at a time per repository; if `main` moved, merge it in and take the
   next free version.
2. Put your plan (5–15 bullets) at the top of the PR description. Do not wait for approval
   unless a stop condition applies. Anything outside your prompt goes to "Follow-ups".
3. In the same PR: the session-log entry in `docs/ROADMAP.md` (at most 15 lines: landed,
   deferred, live findings, VERIFY-LIVE); one file in `docs/decisions/` per real decision (at
   most 12 lines, indexed); a `CHANGELOG.md` section; the version in `pyproject.toml` (minor
   per session, patch for fixes; the first session releases 0.1.0). Move your prompt to
   `docs/sessions/done/`. Never create or push tags: the release workflow does.
4. Correct later prompts only to fix facts, paths or dependencies your work changed, never
   to add scope; log each edit. If you cannot finish with quality, merge a coherent, tested
   subset and write `docs/sessions/<id>a-<slug>.md` with the remainder.
5. Leave the next session ready: its prompt matches what you built and ROADMAP → "What runs
   next" names it. If none is written, write it from `MASTER_PLAN.md` in the format of
   `docs/sessions/TEMPLATE.md`, with the model the owner should pick.

## End-of-session protocol (mandatory)

GitHub has two routes; use the one that works where you run. `gh pr …` is shortest with a
normal `gh` login. Where it is refused (cloud sessions allow only the REST API), use
`gh api`: `POST repos/{owner}/{repo}/pulls`, `GET …/commits/<sha>/check-runs`,
`PUT …/pulls/<n>/merge -f merge_method=squash`. Wait for CI with one blocking
`gh pr checks <n> --watch`; over REST, check the runs once after CI's usual duration, never
in a tight loop.

1. **PR.** `make check` green, push, open the PR with `.github/pull_request_template.md`.
2. **Independent review.** Once CI is green, start a fresh subagent that has none of your
   context, on the model `docs/sessions/review.md` names, with the prompt
   `make prompt S=review` plus your session id and the PR number. It returns findings, the
   safety checklist and a recommendation; you never tick that checklist yourself. Paste its
   report into the PR.
3. **Decide and fix.** You own the decision. Fix each blocking finding, or overrule it with
   a concrete reason in the PR (evidence, not preference). A finding the reviewer marks
   `safety` is never overruled or relabelled, and its checklist boxes are the reviewer's.
   Fix red CI, run `make check`, push once, and send the same reviewer back to re-check
   what changed. At most three rounds.
4. **Merge.** Only with green CI, every blocking finding fixed or overruled in writing, the
   reviewer's re-check of each overrule in the PR, and no open safety finding or unticked
   safety box: squash-merge. An overrule the reviewer still disputes goes in your report.
   Then update `main` locally and run `make check`; red → open a fix PR at once under this
   protocol.
5. **Release.** If the version changed, confirm the release workflow's latest run succeeded
   and the release `v<version>` exists.
6. **Report.** One message to the owner, in Spanish and plain words: what now works and how
   to see it; the PR link; anything only they can do (a setting, a credential, a decision);
   and the next step, as the exact prompt to paste with the model and effort to pick, e.g.
   `Ejecuta la sesión 02: make prompt S=02` — Opus 5.5, high. If the PR stays open, say why
   and what they must decide.

Never merge with failing CI, a blocking finding neither fixed nor overruled in writing, a
safety finding, or an unticked safety box. After three rounds with any of these left: leave
the PR open, label it `needs-owner`, and summarise why.

## Stop conditions (stop, report in the PR, do not improvise)

- The plan or prompt contradicts the code or a recorded decision.
- A step needs live credentials, an account action, a paid service or an irreversible change.
- A test can only pass by weakening a safety rule.
- An external behaviour is unknown and guessing would affect a critical path.

## Commands

```
make setup                 # newest uv and Python, uv sync (cloud sessions run it on start)
make check                 # every language's checks over the whole repository, as CI runs them
make prompt S=00           # a session's prompt (00, 01, maintenance, review…)
make context S=01          # what that prompt says to read, sliced
make toolchains            # pinned languages vs their newest release; L="node go" to look up
uv run myproject --help
```

## Layout

`src/myproject/` per `docs/MASTER_PLAN.md` → Layout · `config/` · `make/` · `tests/` ·
`docs/` · `scripts/`.

Copyright (c) 2027 Almoon-D. All rights reserved.
