"""Claude Code PreToolUse hook: no tool reads or writes a `.env` file.

Secrets stay out of the agent's context, its logs and its commits, without a rule in
AGENTS.md: the hook blocks the call. Example files (`.env.example`, `.env.template`,
`.env.sample`) hold no secrets and stay editable. Wired in `.claude/settings.json`.

Best effort, not a sandbox: it reads literal names, so a shell glob (`cat .e*`) passes, and a
command that only mentions `.env` (a commit message) is refused; the message says why.

Exit 0 allows the call; exit 2 blocks it and tells the agent why (stderr).
"""

import json
import re
import sys
from pathlib import PurePath
from typing import Any

EXAMPLES = frozenset({"example", "template", "sample"})
NAME_RE = re.compile(r"\.env(?P<suffix>(?:\.[\w-]+)*)", re.IGNORECASE)
# `.env` as a word in a shell command: not part of a longer name (`foo.env`, `.envrc`).
COMMAND_RE = re.compile(r"(?<![\w.\\-])\.env(?P<suffix>(?:\.[\w-]+)*)(?![\w-])", re.IGNORECASE)
FILE_TOOLS = frozenset({"Read", "Edit", "MultiEdit", "Write", "NotebookEdit", "Grep"})


def secret_name(suffix: str) -> bool:
    """Secret unless the last part is example, template or sample (`.env.example.local` is)."""
    return suffix.rsplit(".", 1)[-1].lower() not in EXAMPLES if suffix else True


def blocked(call: dict[str, Any]) -> str | None:
    """Why this tool call is refused, or None when it may run."""
    tool, args = call.get("tool_name", ""), call.get("tool_input") or {}
    if tool in FILE_TOOLS:
        path = str(args.get("file_path") or args.get("notebook_path") or args.get("path") or "")
        match = NAME_RE.fullmatch(PurePath(path).name)
        if match and secret_name(match.group("suffix")):
            return f"{PurePath(path).name} holds secrets"
    if tool == "Bash":
        for match in COMMAND_RE.finditer(str(args.get("command", ""))):
            if secret_name(match.group("suffix")):
                return f"the command touches {match.group(0)}, which holds secrets"
    return None


def main() -> int:
    try:
        call = json.load(sys.stdin)
    except json.JSONDecodeError:
        print("guard_env: unreadable hook input; refusing.", file=sys.stderr)
        return 2
    reason = blocked(call) if isinstance(call, dict) else "unexpected hook input"
    if reason:
        print(
            f"Blocked: {reason}. Agents never read or write .env files; edit .env.example "
            "for the names, and the owner sets the values outside the repository.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
