"""`make languages`: every language with code in the repository has checks in `make check`.

Usage::

    python scripts/languages.py <covered language>...

The Makefile passes the languages its make/*.mk files cover. A tracked file matching a
language's `files` globs in scripts/toolchains.toml, with no file covering that language,
fails the check: code no check reads is code nobody checked.
"""

import fnmatch
import subprocess
import sys
import tomllib
from collections.abc import Iterable, Sequence
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "scripts" / "toolchains.toml"


def load_globs(path: Path = CATALOG) -> dict[str, list[str]]:
    with path.open("rb") as handle:
        catalog = tomllib.load(handle)
    return {
        name: list(entry["files"])
        for name, entry in catalog.items()
        if isinstance(entry, dict) and entry.get("files")
    }


def tracked(root: Path = ROOT) -> list[str]:
    out = subprocess.run(
        ["git", "ls-files"], cwd=root, check=True, capture_output=True, text=True
    ).stdout
    return [line for line in out.splitlines() if line]


def uncovered(
    files: Iterable[str], globs: dict[str, list[str]], covered: Iterable[str]
) -> dict[str, list[str]]:
    """Language → its files, for each language with code and no checks."""
    done = {name.lower() for name in covered}
    found: dict[str, list[str]] = {}
    for file in files:
        name = PurePosixPath(file).name
        for language, patterns in globs.items():
            if language not in done and any(fnmatch.fnmatch(name, p) for p in patterns):
                found.setdefault(language, []).append(file)
    return found


def main(argv: Sequence[str] | None = None) -> int:
    covered = list(sys.argv[1:] if argv is None else argv)
    missing = uncovered(tracked(), load_globs(), covered)
    if not missing:
        print(f"Every language with code is checked: {', '.join(sorted(covered)) or 'none'}.")
        return 0
    for language, files in sorted(missing.items()):
        shown = ", ".join(files[:3]) + (f" and {len(files) - 3} more" if len(files) > 3 else "")
        print(
            f"{language}: {shown} — no make/*.mk covers it. Add make/{language}.mk "
            f"(see make/python.mk) and install the language in .github/workflows/ci.yml.",
            file=sys.stderr,
        )
    return 1


if __name__ == "__main__":
    sys.exit(main())
