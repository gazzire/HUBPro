"""How a tool is described."""


def tool(name, description, run, params=None, required=()):
    """params maps a name to (json type, description)."""
    props = {k: {"type": t, "description": d} for k, (t, d) in (params or {}).items()}
    return {"name": name, "description": description, "run": run,
            "inputSchema": {"type": "object", "properties": props, "required": list(required)}}
