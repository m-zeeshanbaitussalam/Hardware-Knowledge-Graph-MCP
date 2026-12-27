"""Stdio JSON-RPC 2.0 MCP server exposing Hardware-Knowledge-Graph tools to AI agents."""
import json
import sys

from .graph import scan_directory

TOOLS = [
    {
        "name": "hw_scan",
        "description": "Scan firmware, FluidNC YAML, BOM CSV, and CAD-as-Code paths into a unified hardware graph.",
        "inputSchema": {
            "type": "object",
            "properties": {"paths": {"type": "array", "items": {"type": "string"}}},
            "required": ["paths"],
        },
    },
    {
        "name": "hw_audit_conflicts",
        "description": "Detect duplicate GPIO assignments inside any firmware or FluidNC config file.",
        "inputSchema": {
            "type": "object",
            "properties": {"paths": {"type": "array", "items": {"type": "string"}}},
            "required": ["paths"],
        },
    },
    {
        "name": "hw_query_pin",
        "description": "Query every symbol and file referencing a given GPIO number.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "paths": {"type": "array", "items": {"type": "string"}},
                "gpio": {"type": "string"},
            },
            "required": ["paths", "gpio"],
        },
    },
]


def handle_request(req: dict) -> dict:
    mid = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "hardware-knowledge-graph-mcp", "version": "1.0.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        paths = args.get("paths") or []
        graph = scan_directory(paths)
        if name == "hw_scan":
            body = graph["stats"] | {"conflicts": graph["conflicts"]}
        elif name == "hw_audit_conflicts":
            body = {"conflicts": graph["conflicts"], "count": len(graph["conflicts"])}
        elif name == "hw_query_pin":
            target = str(args.get("gpio", "")).strip()
            matches = [p for p in graph["pins"] if str(p["gpio"]) == target]
            body = {"gpio": target, "matches": matches}
        else:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
        return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": json.dumps(body, indent=2)}]}}

    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Unsupported method: {method}"}}


def serve_stdio():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        if req.get("id") is None:
            continue
        sys.stdout.write(json.dumps(handle_request(req)) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    serve_stdio()
