"""`make toolchains`: newest releases read from fixtures, never from the network."""

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[2]
TODAY = dt.date(2026, 12, 4)


def _script() -> ModuleType:
    path = ROOT / "scripts" / "toolchains.py"
    spec = importlib.util.spec_from_file_location("toolchains", path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["toolchains"] = module
    spec.loader.exec_module(module)
    return module


tc = _script()

API_NODE = json.dumps(
    {
        "result": {
            "releases": [
                {
                    "name": "27",
                    "releaseDate": "2027-04-20",
                    "isLts": False,
                    "eolFrom": None,
                    "latest": {"name": "27.0.0"},
                },
                {
                    "name": "26",
                    "releaseDate": "2026-05-05",
                    "isLts": True,
                    "ltsFrom": "2026-10-28",
                    "eolFrom": "2029-04-30",
                    "latest": {"name": "26.14.0"},
                },
                {
                    "name": "25",
                    "releaseDate": "2025-10-15",
                    "isLts": False,
                    "ltsFrom": None,
                    "eolFrom": "2026-06-01",
                    "latest": {"name": "25.9.0"},
                },
            ]
        }
    }
)

MIRROR_JAVA = """---
title: Eclipse Temurin
releases:
  - releaseCycle: "27"
    releaseDate: 2026-09-22
    eol: 2027-03-23
    latest: "27.0.1"
  - releaseCycle: "26"
    releaseDate: 2026-03-17
    eol: 2026-09-22
    latest: "26.0.2"
  - releaseCycle: "25"
    releaseDate: 2025-09-22
    lts: true
    eol: 2033-09-30
    latest: "25.0.5"
---
Body text.
"""


def _fetcher(pages: dict[str, str]) -> tc.Fetch:
    def fetch(url: str) -> str:
        for key, body in pages.items():
            if key in url:
                return body
        raise OSError(f"blocked: {url}")

    return fetch


def test_api_skips_unreleased_cycles_and_finds_lts() -> None:
    stable, lts = tc.newest(tc.parse_api(API_NODE, TODAY), TODAY)
    assert stable.latest == "26.14.0"
    assert lts is not None
    assert lts.cycle == "26"


def test_lts_that_has_not_started_does_not_count() -> None:
    stable, lts = tc.newest(tc.parse_api(API_NODE, dt.date(2026, 6, 1)), dt.date(2026, 6, 1))
    assert stable.cycle == "26"
    assert lts is None


def test_mirror_answers_when_the_api_is_blocked() -> None:
    entry = {"product": "eclipse-temurin"}
    found = tc.resolve(entry, _fetcher({"raw.githubusercontent": MIRROR_JAVA}), TODAY)
    assert found.source == "endoflife.date mirror"
    assert found.stable.latest == "27.0.1"
    assert found.lts is not None
    assert found.lts.latest == "25.0.5"


def test_every_source_failing_is_an_error_not_a_guess() -> None:
    with pytest.raises(tc.SourceError, match="blocked"):
        tc.resolve({"product": "go"}, _fetcher({}), TODAY)


def test_malformed_answers_fall_through() -> None:
    pages = {"endoflife.date/api": "not json", "raw.githubusercontent": "no front matter"}
    with pytest.raises(tc.SourceError, match="front matter"):
        tc.resolve({"product": "go"}, _fetcher(pages), TODAY)


def test_npm_package() -> None:
    found = tc.resolve({"npm": "typescript"}, _fetcher({"npmjs": '{"version": "7.0.2"}'}), TODAY)
    assert (found.stable.cycle, found.stable.latest) == ("7.0", "7.0.2")
    with pytest.raises(tc.SourceError):
        tc.resolve({"npm": "typescript"}, _fetcher({"npmjs": "{}"}), TODAY)


def test_aliases_and_unknown_names() -> None:
    catalog = tc.load_catalog()
    assert tc.lookup("JS", catalog)[0] == "node"
    assert tc.lookup("postgresql", catalog) == ("postgresql", {"product": "postgresql"})


def test_catalog_entries_are_complete() -> None:
    for language, entry in tc.load_catalog().items():
        assert ("product" in entry) != ("npm" in entry), language
        assert {"pin", "pattern", "dependabot", "aliases"} <= entry.keys(), language


@pytest.mark.parametrize(
    ("pin", "expected"),
    [("26", "newest"), ("26.13.1", "newest"), ("24", "behind"), ("", "pin unreadable")],
)
def test_status(pin: str, expected: str) -> None:
    stable, lts = tc.newest(tc.parse_api(API_NODE, TODAY), TODAY)
    assert tc.status(pin, tc.Newest(stable, lts, "x")) == expected


def test_status_on_the_lts_cycle() -> None:
    stable, lts = tc.newest(tc.parse_mirror(MIRROR_JAVA, TODAY), TODAY)
    assert tc.status("25", tc.Newest(stable, lts, "x")) == "newest LTS"


def test_detects_pins(tmp_path: Path) -> None:
    (tmp_path / ".nvmrc").write_text("v24.11.0\n")
    (tmp_path / "go.mod").write_text("module x\n\ngo 1.27.0\n")
    (tmp_path / ".ruby-version").write_text("latest\n")
    found = dict(tc.detect(tc.load_catalog(), tmp_path))
    assert found == {"node": "24.11.0", "go": "1.27.0", "ruby": ""}


def test_this_repository_pins_python() -> None:
    assert dict(tc.detect(tc.load_catalog(), ROOT)).get("python")


def test_main_reports_pinned_and_behind(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / ".nvmrc").write_text("24\n")
    code = tc.main([], _fetcher({"endoflife.date/api": API_NODE}), tmp_path, TODAY)
    out = capsys.readouterr().out
    assert code == 0
    assert "pinned 24 in .nvmrc → behind" in out
    assert "26.14.0 (cycle 26, LTS" in out


def test_main_named_languages_and_failures(capsys: pytest.CaptureFixture[str]) -> None:
    pages = {"products/eclipse-temurin.md": MIRROR_JAVA}
    code = tc.main(["java", "nosuchlang"], _fetcher(pages), ROOT, TODAY)
    out = capsys.readouterr().out
    assert code == 1
    assert "newest LTS 25.0.5" in out
    assert "pin it in .java-version" in out
    assert "nosuchlang: UNREACHABLE" in out
    assert "endoflife.date product name" in out


def test_main_with_nothing_pinned(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert tc.main([], _fetcher({}), tmp_path, TODAY) == 0
    assert "No pinned language" in capsys.readouterr().out


MIRROR_PYTHON = """---
releases:
  - releaseCycle: "3.16"
    releaseDate: 2027-10-07
    eol: 2032-10-31
    latest: "3.16.1"
  - releaseCycle: "3.15"
    releaseDate: 2026-10-09
    eol: 2031-10-31
    latest: "3.15.9"
---
"""


def _repo(tmp_path: Path) -> Path:
    """A copy of this repository's Python pins."""
    for name in (".python-version", "pyproject.toml"):
        (tmp_path / name).write_text((ROOT / name).read_text(encoding="utf-8"))
    return tmp_path


def _cycle() -> str:
    return (ROOT / ".python-version").read_text().strip()


def test_python_mirrors_match_this_repository() -> None:
    entry = tc.load_catalog()["python"]
    text = (ROOT / "pyproject.toml").read_text()
    for mirror in entry["also"]:
        assert mirror["template"].format(**tc._forms(_cycle())) in text


def test_update_moves_python_and_every_mirror(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    old = _cycle()
    later = dt.date(2027, 11, 20)
    assert tc.main(["--update"], _fetcher({"python.md": MIRROR_PYTHON}), root, later) == 0
    assert (root / ".python-version").read_text().strip() == "3.16"
    text = (root / "pyproject.toml").read_text()
    assert 'requires-python = ">=3.16,<3.17"' in text
    assert 'target-version = "py316"' in text
    assert 'python_version = "3.16"' in text
    assert "Python :: 3.16" in text
    assert f'"{old}"' not in text.replace('python_version = "3.16"', "")


def test_update_waits_for_the_cooldown(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = _repo(tmp_path)
    soon = dt.date(2027, 10, 20)
    assert tc.main(["--update"], _fetcher({"python.md": MIRROR_PYTHON}), root, soon) == 0
    assert (root / ".python-version").read_text().strip() == _cycle()
    assert "is current" in capsys.readouterr().out


def test_update_fails_closed_when_a_mirror_is_missing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = _repo(tmp_path)
    pyproject = root / "pyproject.toml"
    pyproject.write_text(pyproject.read_text().replace("target-version", "target"))
    later = dt.date(2027, 11, 20)
    assert tc.main(["--update"], _fetcher({"python.md": MIRROR_PYTHON}), root, later) == 1
    assert "NOT UPDATED" in capsys.readouterr().out
    assert (root / ".python-version").read_text().strip() == _cycle()


def test_update_reports_unreachable_sources(tmp_path: Path) -> None:
    assert tc.main(["--update"], _fetcher({}), _repo(tmp_path), TODAY) == 1


def test_update_follows_lts_and_keeps_precision(tmp_path: Path) -> None:
    (tmp_path / ".nvmrc").write_text("24\n")
    (tmp_path / "go.mod").write_text("module x\n\ngo 1.25.0\n")
    (tmp_path / ".ruby-version").write_text("latest\n")
    (tmp_path / "global.json").write_text('{"sdk": {"version": "9.0.100"}}')
    go = """---
releases:
  - releaseCycle: "1.27"
    releaseDate: 2026-08-19
    latest: "1.27.4"
---
"""
    pages = {"endoflife.date/api/v1/products/nodejs": API_NODE, "go.md": go}
    assert tc.main(["--update"], _fetcher(pages), tmp_path, dt.date(2027, 6, 1)) == 0
    assert (tmp_path / ".nvmrc").read_text() == "26\n"
    assert "go 1.27.4" in (tmp_path / "go.mod").read_text()
    assert "9.0.100" in (tmp_path / "global.json").read_text()
    assert (tmp_path / ".ruby-version").read_text() == "latest\n"


def test_update_never_moves_backwards() -> None:
    stable, lts = tc.newest(tc.parse_api(API_NODE, TODAY), TODAY)
    assert tc.target({"track": "lts"}, "27", tc.Newest(stable, lts, "x")) is None
    assert tc.target({}, "", tc.Newest(stable, lts, "x")) is None


def test_pin_that_moved_underneath_is_refused(tmp_path: Path) -> None:
    (tmp_path / ".nvmrc").write_text("22\n")
    release = tc.Release("26", TODAY, True, None, "26.14.0")
    with pytest.raises(tc.UpdateError):
        tc.apply_update(tc.load_catalog()["node"], "24", release, tmp_path)
