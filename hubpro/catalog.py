"""The catalog: what HUBPro can do."""
from hubpro.tooling import tool


def _list(args):
    from hubpro import server
    return "\n".join("%s: %s" % (n, t["description"]) for n, t in server.tools().items())


TOOLS = [tool("list_tools", "List every HUBPro tool and what it does.", _list)]
