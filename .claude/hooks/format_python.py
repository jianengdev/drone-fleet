"""Claude Code PostToolUse hook: format a Python file right after the agent edits it.

Claude Code sends the tool call as JSON on stdin, e.g.
{"tool_name": "Edit", "tool_input": {"file_path": "/abs/path/drone.py", ...}, ...}

Deterministic on purpose: formatting never depends on the model remembering to do it.
Uses ruff from the nearest Python project (the folder with pyproject.toml), so the
version is the one pinned in that project's uv.lock.
"""

import json
import subprocess
import sys
from pathlib import Path


def nearest_python_project(file_path: Path) -> Path | None:
    for folder in file_path.parents:
        if (folder / "pyproject.toml").exists():
            return folder
    return None


def main() -> int:
    hook_input = json.load(sys.stdin)
    file_path = Path(hook_input.get("tool_input", {}).get("file_path", ""))
    if file_path.suffix != ".py" or not file_path.exists():
        return 0  # not a Python file: nothing to do

    project = nearest_python_project(file_path)
    if project is None:
        return 0

    result = subprocess.run(
        ["uv", "run", "--quiet", "--directory", str(project), "ruff", "format", str(file_path)],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        # Exit code 1 = non-blocking: the edit stays, the problem is shown.
        print(f"ruff format failed on {file_path}:\n{result.stderr}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
