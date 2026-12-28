# Hardware-Knowledge-Graph-MCP

<p align="center"><img src="assets/social_preview.png" alt="Hardware-Knowledge-Graph-MCP banner" width="100%" /></p>

[![CI](https://github.com/m-zeeshanbaitussalam/Hardware-Knowledge-Graph-MCP/actions/workflows/ci.yml/badge.svg)](https://github.com/m-zeeshanbaitussalam/Hardware-Knowledge-Graph-MCP/actions/workflows/ci.yml)
[![Live Graph Demo](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-0ea5e9)](https://m-zeeshanbaitussalam.github.io/Hardware-Knowledge-Graph-MCP/)
[![Zero Dependencies](https://img.shields.io/badge/Python-Zero%20Deps-4ade80)](hwkg/)
[![MCP JSON-RPC 2.0](https://img.shields.io/badge/MCP-2024--11--05-a855f7)](hwkg/mcp_server.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Zero-dependency cross-domain Hardware Knowledge Graph builder, GPIO collision auditor & stdio MCP JSON-RPC 2.0 server** for **Arduino/C++ firmware**, **FluidNC/YAML configs**, **KiCad/CSV BOMs**, and **OpenSCAD/CadQuery CAD-as-Code**.

**Live Interactive Portfolio Scan:** https://m-zeeshanbaitussalam.github.io/Hardware-Knowledge-Graph-MCP/

<p align="center">
  <a href="https://m-zeeshanbaitussalam.github.io/Hardware-Knowledge-Graph-MCP/">
    <img src="assets/demo_graph.gif" alt="Hardware-Knowledge-Graph-MCP live interactive scan demo" width="92%" />
  </a>
  <br />
  <sub>Real 6-repo dogfood scan — live search across 267 nodes, 290 edges, 41 GPIOs, 80 BOM parts &amp; 0 conflicts.</sub>
</p>

---

## Why This Exists
Embedded and robotics projects scatter electrical constraints across incompatible files: `#define` pins in `.ino`/`.hpp`, step/dir assignments in FluidNC `.yaml`, part lists in `.csv` BOMs, and mounting dimensions in `.py`/`.scad`. `hwkg` unifies them into one queryable graph and exposes deterministic pin-conflict checks directly to AI coding agents over MCP.

```text
Firmware (.ino/.c/.cpp/.h/.hpp) ┐
FluidNC / CNC Config (.yaml)    ├──▶ hwkg/parsers.py ──▶ hwkg/graph.py ──┬──▶ JSON Graph (--out)
BOM Tables (.csv)               │                                        ├──▶ Interactive HTML (--html)
CAD-as-Code (.py / .scad)       ┘                                        └──▶ Stdio MCP Server (JSON-RPC 2.0)
```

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

---

## Installation & CLI Usage
Pure Python standard library — **no `pip install` required**.

```bash
git clone https://github.com/m-zeeshanbaitussalam/Hardware-Knowledge-Graph-MCP.git
cd Hardware-Knowledge-Graph-MCP

# Scan one or more hardware/firmware folders and render JSON + interactive HTML graph
python -m hwkg.cli scan ./my-robot-repo ./my-cnc-config --out docs/graph.json --html docs/index.html --title "Robot Graph"

# Run the stdio MCP JSON-RPC 2.0 server
python -m hwkg.cli mcp
```

## MCP Client Configuration (Claude Desktop / Cursor / Antigravity)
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

### Exposed MCP Tools (`protocolVersion: 2024-11-05`)
| Tool | Arguments | Output |
|---|---|---|
| `hw_scan` | `paths: string[]` *(required)* | Graph stats (`nodes`, `edges`, `pins`, etc.) + `conflicts` list |
| `hw_audit_conflicts` | `paths: string[]` *(required)* | `{ "conflicts": [...], "count": <int> }` duplicate GPIO collisions per file |
| `hw_query_pin` | `paths: string[]`, `gpio: string` *(required)* | Every symbol and source file referencing the specified GPIO number |

## Repository Layout
```text
hwkg/
├── cli.py          # argparse CLI (`scan` and `mcp` subcommands)
├── parsers.py      # Zero-dep extractors for firmware, FluidNC YAML, CSV BOMs & CAD scripts
├── graph.py        # Unified node/edge graph builder & collision detector
├── mcp_server.py   # Stdio JSON-RPC 2.0 MCP server
└── render.py       # Self-contained interactive HTML graph visualizer
docs/
├── index.html      # Live GitHub Pages portfolio scan
└── demo_graph.json # Pre-generated 6-repo benchmark graph
tests/
└── test_hwkg.py    # Unit & MCP protocol test suite
```

## Running Tests
```bash
python -m unittest discover -s tests -v
```

## Author & License
Authored by **Muhammad Zeeshan** ([GitHub](https://github.com/m-zeeshanbaitussalam)) · [MIT License](LICENSE)
