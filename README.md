# Hardware-Knowledge-Graph-MCP

<p align="center"><img src="assets/social_preview.png" alt="Hardware-Knowledge-Graph-MCP banner" width="100%" /></p>

[![CI](https://github.com/m-zeeshanbaitussalam/Hardware-Knowledge-Graph-MCP/actions/workflows/ci.yml/badge.svg)](https://github.com/m-zeeshanbaitussalam/Hardware-Knowledge-Graph-MCP/actions/workflows/ci.yml)
[![Live Graph Demo](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-0ea5e9)](https://m-zeeshanbaitussalam.github.io/Hardware-Knowledge-Graph-MCP/)
[![Zero Dependencies](https://img.shields.io/badge/Python-Zero%20Deps-4ade80)](hwkg/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Zero-dependency cross-domain Hardware Knowledge Graph builder, GPIO collision auditor & stdio MCP JSON-RPC 2.0 server** for **Arduino/C++ firmware**, **FluidNC/YAML configs**, **KiCad/CSV BOMs**, and **OpenSCAD/CadQuery CAD-as-Code**.

**Live Interactive Portfolio Scan:** https://m-zeeshanbaitussalam.github.io/Hardware-Knowledge-Graph-MCP/

## Real Dogfood Benchmark (Scanned Across 6 Live Hardware Repos)
| Metric | Measured Result |
|---|---:|
| Graph Nodes | **`267`** |
| Cross-Domain Edges | **`290`** |
| Firmware / FluidNC GPIO Pins | **`41`** |
| BOM Parts (`QALAM-P7-A02-CAD`) | **`80`** |
| Parametric CAD Dimensions | **`48`** |
| C++ / Embedded Structs | **`48`** |
| Duplicate GPIO Conflicts | **`0`** |

*(Scanned across `ESP32-DualLink-RC-TX`, `Assistive-Morse-Glove-ESP32`, `Mini-CNC-FluidNC-Config`, `Parametric-CAD-Scripts`, `PROTEAN-8-Robotics`, and `QALAM-P7-A02-CAD` — see [docs/demo_graph.json](docs/demo_graph.json).)*

## Quick Start (CLI)
```bash
python -m hwkg.cli scan ./my-robot-repo --out docs/graph.json --html docs/index.html
```

## MCP Client Configuration (Claude / Cursor / Antigravity)
```json
{
  "mcpServers": {
    "hardware-knowledge-graph": {
      "command": "python",
      "args": ["-m", "hwkg.cli", "mcp"],
      "cwd": "/path/to/Hardware-Knowledge-Graph-MCP"
    }
  }
}
```
Exposed MCP tools:
- `hw_scan` — Build full cross-domain graph summary & conflict report
- `hw_audit_conflicts` — Flag duplicate `#define` / `gpio.<N>` collisions inside any file
- `hw_query_pin` — Find every symbol and file touching a specific GPIO number

## Running Tests
```bash
python -m unittest discover -s tests -v
```

## Author & License
Authored by **Muhammad Zeeshan** ([GitHub](https://github.com/m-zeeshanbaitussalam)) · [MIT License](LICENSE)
