"""The PreToolUse hook blocks every touch of a .env file and allows the examples."""

import importlib.util
import io
import json
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("guard_env", ROOT / "scripts" / "guard_env.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["guard_env"] = module
    spec.loader.exec_module(module)
    return module


guard = _script()


@pytest.mark.parametrize(
    ("tool", "args"),
    [
        ("Read", {"file_path": "/repo/.env"}),
        ("Edit", {"file_path": "/repo/sub/.env.local"}),
        ("Write", {"file_path": ".env.production"}),
        ("Bash", {"command": "cat .env"}),
        ("Bash", {"command": "cp .env.example .env"}),
        ("Bash", {"command": "source ./.env && run"}),
        ("Bash", {"command": "grep KEY config/.env.prod"}),
        ("Read", {"file_path": "/a/.env.production.local"}),
        ("Read", {"file_path": "/a/.env.example.local"}),
        ("Read", {"file_path": "/a/.ENV"}),
        ("Grep", {"pattern": "KEY", "path": "/repo/.env"}),
        ("Bash", {"command": "cat .env.production.local"}),
    ],
)
def test_blocks_secret_files(tool: str, args: dict[str, str]) -> None:
    assert guard.blocked({"tool_name": tool, "tool_input": args})


@pytest.mark.parametrize(
    ("tool", "args"),
    [
        ("Read", {"file_path": "/repo/.env.example"}),
        ("Edit", {"file_path": ".env.template"}),
        ("Write", {"file_path": ".env.sample"}),
        ("Read", {"file_path": "/repo/.envrc"}),
        ("Read", {"file_path": "/repo/prod.env.md"}),
        ("Bash", {"command": "cat .env.example"}),
        ("Bash", {"command": "grep -n '\\.env' .gitignore"}),
        ("Bash", {"command": "ls config/foo.env"}),
        ("Grep", {"pattern": ".env"}),
        ("Grep", {"pattern": "KEY", "path": "/repo/src"}),
        ("Read", {"file_path": "/a/.env.local.example"}),
        ("Read", {}),
    ],
)
def test_allows_everything_else(tool: str, args: dict[str, str]) -> None:
    assert guard.blocked({"tool_name": tool, "tool_input": args}) is None


def _run(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], stdin: str
) -> tuple[int, str]:
    monkeypatch.setattr(sys, "stdin", io.StringIO(stdin))
    code = guard.main()
    return code, capsys.readouterr().err


def test_main_exit_codes(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    allowed = json.dumps({"tool_name": "Read", "tool_input": {"file_path": "a.py"}})
    assert _run(monkeypatch, capsys, allowed) == (0, "")
    refused = json.dumps({"tool_name": "Read", "tool_input": {"file_path": ".env"}})
    code, err = _run(monkeypatch, capsys, refused)
    assert code == 2
    assert ".env.example" in err


@pytest.mark.parametrize("stdin", ["not json", "[1, 2]"])
def test_main_fails_closed_on_bad_input(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], stdin: str
) -> None:
    code, _ = _run(monkeypatch, capsys, stdin)
    assert code == 2
