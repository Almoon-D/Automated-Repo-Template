# Developer commands. Each language's checks live in make/<language>.mk and join `make check`
# by themselves; a repository holding code of a language without its file fails the check.

UV_RUN := uv run --locked

# Each make/<language>.mk appends its check targets to CHECKS and the catalog names it covers
# (scripts/toolchains.toml) to COVERS. Its checks run over the whole repository, not only the
# files a session touched, and CI must install that language (.github/workflows/ci.yml).
CHECKS :=
COVERS :=
include $(sort $(wildcard make/*.mk))

.PHONY: setup check languages prompt context toolchains toolchains-update

setup:  ## Update uv and Python, install the locked environment
	@# An old uv does not know the newest Python. `self update` works for the standalone
	@# installer; cloud sessions ship uv another way, where `tool install` replaces it.
	uv self update 2>/dev/null || uv tool install --force uv
	@# Newest patch of every installed Python (3.15.2 → 3.15.3); the environment follows it.
	uv python upgrade
	uv sync --locked

check: $(CHECKS) languages  ## Everything CI runs, for every language in the repository

languages:  ## Fails when the repository holds code of a language no make/*.mk checks
	$(UV_RUN) python scripts/languages.py $(COVERS)

prompt:  ## The common header and one session's prompt: make prompt S=01 (or S=maintenance)
	@test -n "$(S)" || { echo "usage: make prompt S=<session id, e.g. 01, 01a, maintenance>" >&2; exit 2; }
	@f=$$(ls docs/sessions/$(S)-*.md docs/sessions/$(S).md 2>/dev/null | head -1); \
	 test -n "$$f" || { echo "no docs/sessions/$(S)-*.md" >&2; exit 2; }; \
	 cat docs/sessions/_header.md; echo; cat "$$f"

context:  ## Exactly what a session's prompt says to read, sliced: make context S=01
	@test -n "$(S)" || { echo "usage: make context S=<session id>" >&2; exit 2; }
	@$(UV_RUN) python scripts/context.py $(S)

toolchains:  ## Newest release of each pinned language, read live: make toolchains [L="node go"]
	$(UV_RUN) python scripts/toolchains.py $(L)

toolchains-update:  ## Move pinned languages to their newest settled release (the monthly workflow runs it)
	$(UV_RUN) python scripts/toolchains.py --update
