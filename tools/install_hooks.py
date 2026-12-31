"""Turn the HUBPro hooks on or off in a Claude Code settings file.

    python tools/install_hooks.py            # ~/.claude/settings.json
    python tools/install_hooks.py --remove
"""
import argparse
import json
import pathlib
import shutil
import sys

HOOKS = pathlib.Path(__file__).resolve().parent.parent / "hooks"
MATCHERS = {
    "secret_guard.py": "Write|Edit|NotebookEdit|Bash|PowerShell",
    "publish_guard.py": "Bash|PowerShell",
    "email_guard.py": "Bash|PowerShell|mcp__.*",
    "freeze_guard.py": "Write|Edit",
}


def ours(entry):
    return any(name in hook.get("command", "") and "hooks" in hook.get("command", "")
               for hook in entry.get("hooks", []) for name in MATCHERS)


def update(settings, remove=False):
    """Replace our entries and keep every other one."""
    hooks = settings.setdefault("hooks", {})
    entries = [e for e in hooks.get("PreToolUse", []) if not ours(e)]
    if not remove:
        python = pathlib.Path(sys.executable).as_posix()
        for name, matcher in MATCHERS.items():
            command = f'"{python}" "{(HOOKS / name).as_posix()}"'
            entries.append({"matcher": matcher,
                            "hooks": [{"type": "command", "command": command, "timeout": 60}]})
    if entries:
        hooks["PreToolUse"] = entries
    else:
        hooks.pop("PreToolUse", None)
    if not hooks:
        del settings["hooks"]
    return settings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--settings", type=pathlib.Path,
                        default=pathlib.Path.home() / ".claude" / "settings.json")
    parser.add_argument("--remove", action="store_true")
    args = parser.parse_args()
    settings = {}
    if args.settings.exists():
        settings = json.loads(args.settings.read_text(encoding="utf-8-sig"))
        shutil.copy(args.settings, str(args.settings) + ".bak")
    args.settings.parent.mkdir(parents=True, exist_ok=True)
    args.settings.write_text(json.dumps(update(settings, args.remove), indent=2) + "\n", encoding="utf-8")
    print(("Removed from " if args.remove else "Installed in ") + str(args.settings))


if __name__ == "__main__":
    main()
