"""`make context` slices what a prompt says to read; `make languages` finds unchecked code."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _script(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


ctx = _script("context")
lang = _script("languages")

PLAN = """# Master plan

Intro.

## 1. Goal

Do one thing.

## 2. Non-goals

Never another.

### 2.1 Detail

Kept with its section.

## 3. Constraints

Free tiers.

## Appendix

Not numbered.
"""

PROMPT = """# Session 01 — First

## Goal

Build it.

## Read

- `docs/MASTER_PLAN.md` §§ 1\u20132.
- `docs/knowledge/` and `notes.md`.

## Build
"""

ROADMAP = """# Roadmap

## Live verification queue

- VERIFY-LIVE(api): the quote route answers. Queued by session 01.
- VERIFY-LIVE(other): queued by session 02.

## Follow-ups

- Rate limit unknown (session 01).

## Session log

### Session 00 — Plan

- Landed the plan.

### Older

- Older entry.
"""


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / "docs" / "sessions").mkdir(parents=True)
    (tmp_path / "docs" / "knowledge").mkdir()
    (tmp_path / "docs" / "knowledge" / "api.md").write_text("# API\n", encoding="utf-8")
    (tmp_path / "docs" / "MASTER_PLAN.md").write_text(PLAN, encoding="utf-8")
    (tmp_path / "docs" / "ROADMAP.md").write_text(ROADMAP, encoding="utf-8")
    (tmp_path / "docs" / "sessions" / "01-first.md").write_text(PROMPT, encoding="utf-8")
    (tmp_path / "notes.md").write_text("Whole file.\n", encoding="utf-8")
    return tmp_path


def test_context_slices_named_sections(repo: Path) -> None:
    text, errors = ctx.build("01", repo)
    assert errors == []
    assert "Do one thing." in text
    assert "Kept with its section." in text
    assert "Free tiers." not in text
    assert "Not numbered." not in text
    assert "Intro." not in text
    assert text.endswith(ctx.FOOTER)


def test_context_lists_directories_and_prints_whole_files(repo: Path) -> None:
    text, _ = ctx.build("01", repo)
    assert "docs/knowledge/api.md" in text
    assert "Whole file." in text


def test_context_takes_this_sessions_roadmap_lines_and_newest_log(repo: Path) -> None:
    text, _ = ctx.build("01", repo)
    assert "VERIFY-LIVE(api)" in text
    assert "Rate limit unknown" in text
    assert "VERIFY-LIVE(other)" not in text
    assert "Landed the plan." in text
    assert "Older entry." not in text


def test_context_reports_missing_file_and_section(repo: Path) -> None:
    prompt = PROMPT.replace("§§ 1\u20132", "§§ 1, 9").replace("`notes.md`", "`gone.md`")
    (repo / "docs" / "sessions" / "01-first.md").write_text(prompt, encoding="utf-8")
    text, errors = ctx.build("01", repo)
    assert any("gone.md: not found" in e for e in errors)
    assert any("no section 9" in e for e in errors)
    assert "docs/knowledge/api.md" in text


def test_context_unknown_session_fails(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(ctx, "ROOT", repo)
    with pytest.raises(ctx.ContextError):
        ctx.build("07", repo)
    assert ctx.main([]) == 2
    assert "usage" in capsys.readouterr().err


def test_context_main_exit_codes(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(ctx, "build", lambda _s: ("ok", []))
    assert ctx.main(["01"]) == 0
    assert "ok" in capsys.readouterr().out
    monkeypatch.setattr(ctx, "build", lambda _s: ("partial", ["x.md: not found"]))
    assert ctx.main(["01"]) == 1
    assert "x.md: not found" in capsys.readouterr().err

    def missing(session: str) -> tuple[str, list[str]]:
        raise ctx.ContextError("no docs/sessions/07-*.md")

    monkeypatch.setattr(ctx, "build", missing)
    assert ctx.main(["07"]) == 1


def test_context_skips_commands_in_read_list(repo: Path) -> None:
    prompt = PROMPT.replace("`notes.md`", "`notes.md`; run `make context S=01`, `git diff`")
    (repo / "docs" / "sessions" / "01-first.md").write_text(prompt, encoding="utf-8")
    text, errors = ctx.build("01", repo)
    assert errors == []
    assert "Whole file." in text


def test_review_prompt_reads_cleanly() -> None:
    _, errors = ctx.build("review")
    assert errors == []


@pytest.mark.parametrize(
    ("spec", "expected"),
    [("1\u20133", [1, 2, 3]), ("2, 4", [2, 4]), ("5", [5]), ("1-2 and 4", [1, 2, 4])],
)
def test_section_numbers(spec: str, expected: list[int]) -> None:
    assert ctx.numbers(spec) == expected


def test_template_session_prompt_reads_cleanly() -> None:
    items = ctx.read_items((ROOT / "docs" / "sessions" / "TEMPLATE.md").read_text("utf-8"))
    assert items == [("docs/MASTER_PLAN.md", [1, 2, 3, 4, 5])]


GLOBS = {"python": ["*.py"], "go": ["*.go"], "node": ["*.js"]}


def test_languages_flags_code_without_checks() -> None:
    files = ["src/a.py", "cmd/main.go", "cmd/util.go", "README.md"]
    assert lang.uncovered(files, GLOBS, ["python"]) == {"go": ["cmd/main.go", "cmd/util.go"]}
    assert lang.uncovered(files, GLOBS, ["python", "go"]) == {}


def test_languages_main(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(lang, "tracked", lambda: [f"x{i}.go" for i in range(5)] + ["a.py"])
    monkeypatch.setattr(lang, "load_globs", lambda: GLOBS)
    assert lang.main(["python", "go"]) == 0
    assert lang.main(["python"]) == 1
    err = capsys.readouterr().err
    assert "go: x0.go, x1.go, x2.go and 2 more" in err
    assert "make/go.mk" in err


def test_this_repository_is_fully_checked() -> None:
    globs = lang.load_globs()
    assert "python" in globs
    assert lang.uncovered(lang.tracked(), globs, ["python"]) == {}
