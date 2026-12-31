"""PreToolUse hook: ask the person before anything is published."""
import re

from common import answer, read_event

GIT = r"\bgit(?:\.exe)?(?:\s+-[Cc]\s+(?:\"[^\"]*\"|'[^']*'|\S+))*\s+"
PUBLISH = [
    GIT + r"push\b",
    r"\bgh\s+(?:pr\s+(?:create|merge)|release\s+(?:create|upload|delete)|repo\s+(?:create|edit|delete)|gist\s+create)\b",
    r"\bgh\s+api\b.*(?:\s-X\s*|--method[\s=]+)(?:POST|PUT|PATCH|DELETE)\b",
    r"\b(?:npm|pnpm|yarn)\s+publish\b",
    r"\btwine\s+upload\b",
    r"\bwrangler\s+(?:pages\s+)?(?:deploy|publish)\b",
]


def publishes(command):
    return any(re.search(pattern, command, re.I) for pattern in PUBLISH)


def main():
    data = read_event().get("tool_input") or {}
    if publishes(str(data.get("command", ""))):
        answer("ask", "HUBPro: this publishes something online. Allow it? "
                      "(Isto publica na internet. Pode?)")


if __name__ == "__main__":
    main()
