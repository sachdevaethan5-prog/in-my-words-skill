"""Claude Code PostToolUse hook: after Claude writes or edits a .md or .txt file, report any em or en dash
outside code so Claude fixes it at once. Standard library only. Never edits the file itself, and never
fails a session on bad input.

Add to ~/.claude/settings.json (use the full path to this file):
  {"hooks": {"PostToolUse": [{"matcher": "Write|Edit|MultiEdit",
    "hooks": [{"type": "command", "command": "python \"/path/to/in-my-words/scripts/dash_hook.py\""}]}]}}
"""
import json
import re
import sys
from pathlib import Path

DASHES = "\u2014\u2013"  # em and en dash, as escapes so this file holds none
PROSE = {".md", ".markdown", ".txt", ".text", ".rst"}


def dash_lines(text):
    """Line numbers with a dash outside fenced code and inline code."""
    found, fenced = [], False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
            continue
        if not fenced and any(d in re.sub(r"`[^`]*`", "", line) for d in DASHES):
            found.append(number)
    return found


def main():
    try:
        event = json.load(sys.stdin)
        path = Path(event.get("tool_input", {}).get("file_path", ""))
        if path.suffix.lower() not in PROSE or not path.is_file():
            return 0
        lines = dash_lines(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return 0
    if not lines:
        return 0
    shown = ", ".join(map(str, lines[:15])) + (" and more" if len(lines) > 15 else "")
    sys.stderr.write(f"{path.name} has an em or en dash on line {shown}. Rewrite those sentences without dashes "
                     f"(commas, periods, or 'to' for ranges), or run: python style_tool.py scrub \"{path}\"\n")
    return 2  # exit 2 sends this message back to Claude


if __name__ == "__main__":
    sys.exit(main())
