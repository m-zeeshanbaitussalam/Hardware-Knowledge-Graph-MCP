"""CLI entry point: scan, audit, query, render, and stdio MCP mode."""
import argparse
import json
from pathlib import Path

from .graph import scan_directory
from .mcp_server import serve_stdio
from .render import render_html


def main():
    ap = argparse.ArgumentParser(prog="hwkg")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("scan")
    sp.add_argument("paths", nargs="+")
    sp.add_argument("--out", type=Path, default=None)
    sp.add_argument("--html", type=Path, default=None)
    sp.add_argument("--title", default="Hardware Knowledge Graph")

    sub.add_parser("mcp")
    a = ap.parse_args()

    if a.cmd == "mcp":
        serve_stdio()
        return

    graph = scan_directory(a.paths)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(json.dumps(graph, indent=2), encoding="utf-8")
    if a.html:
        a.html.parent.mkdir(parents=True, exist_ok=True)
        a.html.write_text(render_html(graph, title=a.title), encoding="utf-8")
    print(json.dumps(graph["stats"], indent=2))


if __name__ == "__main__":
    main()
