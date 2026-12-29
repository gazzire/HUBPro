"""Minimal MCP server over stdio, standard library only."""
import json
import sys

from hubpro import catalog, library, skills, github, hackernews, pages

MODULES = [catalog, library, skills, github, hackernews, pages]


def tools():
    return {t["name"]: t for m in MODULES for t in m.TOOLS}


def call(name, args):
    try:
        text, failed = tools()[name]["run"](args), False
    except KeyError as e:
        text, failed = "Unknown tool or missing argument: %s" % e, True
    except Exception as e:
        text, failed = "Failed: %s: %s" % (type(e).__name__, e), True
    return {"content": [{"type": "text", "text": text}], "isError": failed}


def handle(msg):
    if "id" not in msg:
        return None
    method, params = msg.get("method"), msg.get("params") or {}
    answer = {"jsonrpc": "2.0", "id": msg["id"]}
    if method == "initialize":
        answer["result"] = {"protocolVersion": params.get("protocolVersion", "2024-11-05"),
                            "capabilities": {"tools": {}},
                            "serverInfo": {"name": "hubpro", "version": "1.0.0"}}
    elif method == "tools/list":
        answer["result"] = {"tools": [{k: v for k, v in t.items() if k != "run"} for t in tools().values()]}
    elif method == "tools/call":
        answer["result"] = call(params.get("name"), params.get("arguments") or {})
    elif method == "ping":
        answer["result"] = {}
    else:
        answer["error"] = {"code": -32601, "message": "Method not found"}
    return answer


def main():
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    for line in sys.stdin:
        try:
            answer = handle(json.loads(line))
        except (ValueError, AttributeError):
            continue
        if answer:
            print(json.dumps(answer), flush=True)
