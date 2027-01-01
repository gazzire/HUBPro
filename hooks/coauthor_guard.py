"""PreToolUse hook: every commit must carry the Claude co-author line.

This is what counts for GitHub's "Pair Extraordinaire". The person can release
it for a short time by writing the file "liberar-sem-coautoria" next to this hook.
"""
import pathlib
import re
import subprocess
import time

from common import answer, read_event

RELEASE = pathlib.Path(__file__).resolve().parent / "liberar-sem-coautoria"
MINUTES = 15
LINE = "Co-authored-by: Claude <noreply@anthropic.com>"
FOUND = r"co-authored-by:[ \t]*claude[ \t]*<noreply@anthropic\.com>"
ANY = r"co-authored-by:[^\n\"']*<noreply@anthropic\.com>"
# The line starts its own paragraph: blank line before, its own -m, or --trailer.
PLACED = r"(?:\n[ \t]*\n|(?:\s-m|--message)[ =]*[\"']|--trailer[ =]+[\"']?)" + FOUND
START = r"(?:^|[;&|\n({]|\bthen\b|\bdo\b)[ \t]*(?:\w+=\S+[ \t]+)*"
OPTS = r"(?:[ \t]+-[Cc][ \t]+(?:\"[^\"]*\"|'[^']*'|\S+))*"
COMMIT = START + r"git(?:\.exe)?" + OPTS + r"[ \t]+commit(?![\w-])"
HOW = f"End the message with a blank line and exactly one line: {LINE}"


def released():
    try:
        age = time.time() - RELEASE.stat().st_mtime
    except OSError:
        return False
    return -5 <= age < MINUTES * 60


def unquote(text):
    return text.strip("\"'")


def folder(command, cwd):
    """Where git would run: the last "cd" in the command, then "git -C"."""
    base = pathlib.Path(cwd or ".")
    path = r"(\"[^\"]*\"|'[^']*'|[^\s;&|]+)"
    for pattern in (START + r"(?:cd|Set-Location)[ \t]+" + path, r"\bgit(?:\.exe)?[ \t]+-C[ \t]+" + path):
        found = re.findall(pattern, command)
        if found:
            target = unquote(found[-1])
            target = re.sub(r"^/([a-zA-Z])/", r"\1:/", target)
            base = base / pathlib.Path(target).expanduser()
    return base


def run(args, where):
    try:
        done = subprocess.run(args, cwd=where, capture_output=True, encoding="utf-8",
                              errors="replace", timeout=40)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def file_text(command, where, flags):
    found = re.search(r"(?:\s|^)(?:" + flags + r")[ =]*(\"[^\"]*\"|'[^']*'|[^\s;&|]+)", command)
    if not found:
        return ""
    try:
        return (where / unquote(found[1])).read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


def check_commit(command, cwd):
    commits = len(re.findall(COMMIT, command))
    lines = len(re.findall(ANY, command, re.I))
    if lines > commits:
        return "Co-author line repeated or doubled. " + HOW
    if lines:
        good = len(re.findall(PLACED, command, re.I))
        return None if good >= commits else HOW
    where = folder(command, cwd)
    message = file_text(command, where, "-F|--file")
    if not message and "--no-edit" in command and "--amend" in command:
        message = run(["git", "log", "-1", "--format=%B"], where) or ""
    message = message.replace("\r\n", "\n")
    if len(re.findall(ANY, message, re.I)) == 1 and re.search(r"\n[ \t]*\n" + FOUND, message, re.I):
        return None
    return "Commit without the co-author line. " + HOW


def decide(command, cwd=""):
    """Return (decision, reason), or None to let the command run."""
    command = command.replace("\r\n", "\n")
    if RELEASE.name in command.lower():
        return "deny", "HUBPro: only the person may release this. (Só você libera.)"
    problem = check_commit(command, cwd) if re.search(COMMIT, command) else None
    if not problem or released():
        return None
    return "deny", (f"HUBPro: {problem} The person can release it for {MINUTES} minutes by writing "
                    f"the file {RELEASE} in their own terminal. (Barrado por falta da coautoria.)")


def main():
    event = read_event()
    data = event.get("tool_input") or {}
    command = data.get("command")
    if command:
        result = decide(str(command), str(event.get("cwd") or ""))
    elif RELEASE.name in str(data.get("file_path") or "").lower():
        result = decide(RELEASE.name)
    else:
        result = None
    if result:
        answer(*result)


if __name__ == "__main__":
    main()
