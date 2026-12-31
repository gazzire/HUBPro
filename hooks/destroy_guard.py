"""PreToolUse hook: care with commands that erase or overwrite what cannot come back.

It only looks at those commands, so everything else passes untouched. Erasing the
whole drive or the home folder is refused; the rest is asked to the person.
It reads the command text and does not catch everything.
"""
import re
import shlex

from common import answer, read_event

ROOT = re.compile(r"""(?ix)^(?:/ | /\* | ~ | ~/\*? | \$HOME/?\*? | \$env:USERPROFILE\\?\*?
                          | [a-z]:[\\/]?\*? | /[a-z]/?\*? | [a-z]:[\\/]users[\\/][^\\/]+[\\/]?\*?)$""")
WHOLE = {".", "./", ".\\", "*", "./*", ".\\*", ".."}
ERASE = {"rm", "rmdir", "rd", "del", "erase", "remove-item", "ri"}
SKIPPED = {"sudo", "env", "time", "nohup", "command", "&"}


def segments(command):
    """Each command of the line as a list of words. Here-documents are left out."""
    command = re.sub(r"<<-?\s*(['\"]?)(\w+)\1.*?^\s*\2\s*$", " ", command, flags=re.S | re.M)
    command = re.sub(r"@(['\"]).*?^\1@", " ", command, flags=re.S | re.M)
    lexer = shlex.shlex(command, posix=False, punctuation_chars=";&|\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    words = []
    try:
        for token in lexer:
            if set(token) <= set(";&|\n"):
                yield words
                words = []
            else:
                words.append(token.strip("\"'"))
    except ValueError:  # a quote left open: judge what was read
        pass
    yield words


def recursive(program, options):
    if program == "rm":
        return any(o == "--recursive" or re.fullmatch(r"-[a-zA-Z]*[rR][a-zA-Z]*", o) for o in options)
    if program in ("remove-item", "ri"):
        return any("-recurse".startswith(o.lower()) and len(o) > 1 for o in options)
    return any(o.lower() == "/s" for o in options)


def judge(words):
    """(decision, what it does) of one command, or None."""
    while words and (words[0].lower() in SKIPPED or re.match(r"\w+=", words[0])):
        words = words[1:]
    if not words:
        return None
    program = re.sub(r"\.exe$", "", words[0].replace("\\", "/").rsplit("/", 1)[-1].lower())
    rest = words[1:]
    options = [w for w in rest if w.startswith("-") or re.fullmatch(r"/[a-zA-Z]", w)]
    targets = [w for w in rest if w not in options]
    if program in ERASE and recursive(program, options):
        if any(ROOT.match(t) for t in targets):
            return "deny", "erases a whole drive or home folder"
        if any(t in WHOLE for t in targets):
            return "ask", "erases everything in this folder"
    if program == "format" and any(re.fullmatch(r"[a-zA-Z]:", t) for t in targets):
        return "deny", "formats a drive"
    if program == "git":
        while len(rest) > 1 and rest[0] in ("-C", "-c"):
            rest = rest[2:]
        verb, flags = (rest[0] if rest else ""), rest[1:]
        if verb == "push" and any(f in ("-f", "--force", "--mirror") or f.startswith("+") for f in flags):
            return "ask", "overwrites the history on the server (--force-with-lease is safer)"
        if verb == "reset" and "--hard" in flags:
            return "ask", "throws away changes not committed"
        if verb == "clean" and any(re.fullmatch(r"-\w*f\w*|--force", f) for f in flags):
            return "ask", "erases files git does not know"
    return None


def verdict(command):
    found = [f for f in (judge(words) for words in segments(command)) if f]
    if not found:
        return None
    decision = "deny" if any(d == "deny" for d, _ in found) else "ask"
    return decision, "; ".join(dict.fromkeys(text for _, text in found))


def main():
    command = str((read_event().get("tool_input") or {}).get("command", ""))
    found = verdict(command)
    if found:
        answer(found[0], f"HUBPro, this command {found[1]} (comando que apaga ou sobrescreve).")


if __name__ == "__main__":
    main()
