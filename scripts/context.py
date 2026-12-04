"""`make context S=<id>`: what a session's prompt says to read, and nothing else.

Usage::

    python scripts/context.py <session id>

Reads the `## Read` list of `docs/sessions/<id>-*.md`. Each item names a file in backticks,
optionally followed by the numbered sections to take from it (`§ 3`, `§§ 1-5`, `§§ 2, 4`);
those print sliced, the rest whole, a directory as its file list; an item with a space
is a command, not a file, and is left to the reader. Then the lines of
docs/ROADMAP.md that name the session (follow-ups, live checks) and the newest session-log
entry. A path that does not exist is reported, never skipped silently.
"""

import re
import sys
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SESSIONS = ROOT / "docs" / "sessions"
ROADMAP = ROOT / "docs" / "ROADMAP.md"

ITEM_RE = re.compile(r"`(?P<path>[^`]+)`(?P<rest>[^`]*)")
SECTIONS_RE = re.compile(r"§§?\s*(?P<spec>\d+(?:\s*(?:[-\u2013]|,|and)\s*\d+)*)")
NUMBERED_RE = re.compile(r"^## (\d+)\.", re.MULTILINE)


FOOTER = (
    "===== end of the slice\nThis is the minimum your prompt names, not a limit: read anything "
    "else the work needs."
)


class ContextError(Exception):
    """The session or a file its prompt names cannot be read."""


def prompt_file(session: str, sessions: Path = SESSIONS) -> Path:
    for candidate in (*sorted(sessions.glob(f"{session}-*.md")), sessions / f"{session}.md"):
        if candidate.is_file():
            return candidate
    raise ContextError(f"no docs/sessions/{session}-*.md")


def section(text: str, heading: str) -> str:
    """The body under a `## heading`, up to the next `## `."""
    match = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1).strip() if match else ""


def numbers(spec: str) -> list[int]:
    out: list[int] = []
    for part in re.split(r"\s*(?:,|and)\s*", spec):
        bounds = [int(n) for n in re.split(r"\s*[-\u2013]\s*", part.strip()) if n]
        out.extend(range(bounds[0], bounds[-1] + 1))
    return out


def read_items(prompt: str) -> list[tuple[str, list[int]]]:
    items: list[tuple[str, list[int]]] = []
    for line in section(prompt, "Read").splitlines():
        for match in ITEM_RE.finditer(line):
            if any(ch.isspace() for ch in match.group("path")):
                continue  # a command (`make check`, `git diff …`), not a file
            found = SECTIONS_RE.search(match.group("rest"))
            items.append((match.group("path"), numbers(found.group("spec")) if found else []))
    return items


def slice_numbered(text: str, wanted: Sequence[int]) -> str:
    starts = list(NUMBERED_RE.finditer(text))
    out: list[str] = []
    for i, match in enumerate(starts):
        end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
        body = text[match.start() : end]
        tail = re.search(r"^## (?!\d)", body[3:], re.MULTILINE)
        if int(match.group(1)) in wanted:
            out.append((body[: tail.start() + 3] if tail else body).rstrip())
    missing = sorted(set(wanted) - {int(m.group(1)) for m in starts})
    if missing:
        raise ContextError(f"no section {', '.join(map(str, missing))}")
    return "\n\n".join(out)


def render(path: str, wanted: Sequence[int], root: Path = ROOT) -> str:
    target = root / path
    if target.is_dir():
        files = sorted(p.relative_to(root).as_posix() for p in target.rglob("*") if p.is_file())
        return "\n".join(files) or "(empty)"
    if not target.is_file():
        raise ContextError(f"{path}: not found")
    text = target.read_text(encoding="utf-8")
    try:
        return slice_numbered(text, wanted).strip() if wanted else text.strip()
    except ContextError as exc:
        raise ContextError(f"{path}: {exc}") from exc


def roadmap_lines(session: str, roadmap: Path = ROADMAP) -> list[str]:
    if not roadmap.is_file():
        return []
    text = roadmap.read_text(encoding="utf-8")
    names = re.compile(rf"\bsession {re.escape(session)}\b|\bS{re.escape(session)}\b", re.I)
    lines = [
        line.strip()
        for heading in ("Live verification queue", "Follow-ups")
        for line in section(text, heading).splitlines()
        if names.search(line)
    ]
    log = section(text, "Session log")
    entry = re.search(r"^### .*?(?=^### |\Z)", log, re.MULTILINE | re.DOTALL)
    if entry:
        lines += ["", "Newest session-log entry:", entry.group(0).strip()]
    return lines


def build(session: str, root: Path = ROOT) -> tuple[str, list[str]]:
    """The context text, and the files the prompt names that could not be read."""
    sessions, roadmap = root / "docs" / "sessions", root / "docs" / "ROADMAP.md"
    prompt = prompt_file(session, sessions).read_text(encoding="utf-8")
    parts: list[str] = []
    errors: list[str] = []
    for path, wanted in read_items(prompt):
        label = f"{path} § {', '.join(map(str, wanted))}" if wanted else path
        try:
            parts.append(f"===== {label}\n{render(path, wanted, root)}")
        except ContextError as exc:
            errors.append(str(exc))
    lines = roadmap_lines(session, roadmap)
    if lines:
        parts.append("===== docs/ROADMAP.md (this session)\n" + "\n".join(lines))
    if parts:
        parts.append(FOOTER)
    return "\n\n".join(parts), errors


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: context.py <session id>", file=sys.stderr)
        return 2
    try:
        text, errors = build(args[0])
    except ContextError as exc:
        print(f"context: {exc}", file=sys.stderr)
        return 1
    print(text)
    for error in errors:
        print(f"context: {error}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
