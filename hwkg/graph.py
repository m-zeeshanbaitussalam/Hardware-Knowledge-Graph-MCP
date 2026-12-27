"""Build a cross-domain Hardware Knowledge Graph and detect GPIO collisions."""
from collections import defaultdict
from pathlib import Path

from .parsers import parse_arduino_cpp, parse_bom_csv, parse_cad_params, parse_fluidnc_yaml

SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "versions", "node_modules", "build"}
FW_EXTS = {".ino", ".cpp", ".hpp", ".c", ".h"}


def scan_directory(paths: list) -> dict:
    nodes = {}
    edges = []
    pins = []
    parts = []
    params = []
    structs = []
    conflicts = []

    def add_node(nid: str, kind: str, label: str, meta: dict | None = None):
        if nid not in nodes:
            nodes[nid] = {"id": nid, "kind": kind, "label": label, **(meta or {})}

    def add_edge(src: str, dst: str, rel: str):
        edges.append({"source": src, "target": dst, "relation": rel})

    for raw_p in paths:
        root = Path(raw_p).resolve()
        if not root.exists():
            continue
        files = [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.is_file())
        per_file_pins = defaultdict(list)

        for fp in files:
            rel = fp.name if root.is_file() else f"{root.name}/{fp.relative_to(root).as_posix()}"
            if any(part in SKIP_DIRS for part in fp.relative_to(root).parts if not root.is_file()):
                continue
            ext = fp.suffix.lower()
            if ext not in FW_EXTS and ext not in {".yaml", ".yml", ".csv", ".scad", ".py"}:
                continue
            try:
                text = fp.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if len(text) > 1_500_000:
                continue

            file_id = f"file:{rel}"
            if ext in FW_EXTS:
                res = parse_arduino_cpp(text, rel)
                if res["pins"] or res["structs"] or res["can_ids"]:
                    add_node(file_id, "firmware", rel)
                for p in res["pins"]:
                    pins.append(p)
                    per_file_pins[(rel, p["gpio"])].append(p["symbol"])
                    pid = f"gpio:{p['gpio']}"
                    add_node(pid, "gpio", f"GPIO {p['gpio']}")
                    add_edge(file_id, pid, f"DEFINES:{p['symbol']}")
                for st in res["structs"]:
                    structs.append({"name": st, "source": rel})
                    sid = f"struct:{st}"
                    add_node(sid, "struct", st)
                    add_edge(file_id, sid, "DECLARES")
                for inc in res["includes"]:
                    if res["pins"] or res["structs"]:
                        iid = f"lib:{inc}"
                        add_node(iid, "library", inc)
                        add_edge(file_id, iid, "INCLUDES")
                for cid in res["can_ids"]:
                    nid = f"can:{cid}"
                    add_node(nid, "can_id", cid)
                    add_edge(file_id, nid, "USES_CAN_ID")

            elif ext in {".yaml", ".yml"} and "gpio." in text:
                res = parse_fluidnc_yaml(text, rel)
                add_node(file_id, "config", rel)
                for p in res["pins"]:
                    pins.append(p)
                    per_file_pins[(rel, p["gpio"])].append(p["symbol"])
                    pid = f"gpio:{p['gpio']}"
                    add_node(pid, "gpio", f"GPIO {p['gpio']}")
                    add_edge(file_id, pid, f"MAPS:{p['symbol']}")

            elif ext == ".csv":
                res = parse_bom_csv(text, rel)
                if res["parts"]:
                    add_node(file_id, "bom", rel)
                    for part in res["parts"][:80]:
                        parts.append(part)
                        bid = f"part:{part['reference'] or part['value']}:{rel}"
                        add_node(bid, "part", f"{part['reference']} {part['value']}".strip(), {"footprint": part["footprint"]})
                        add_edge(file_id, bid, "LISTS_PART")

            elif ext == ".scad" or (ext == ".py" and any(k in text.lower() for k in ("cadquery", "adsk.fusion", "trimesh", "manifold"))):
                res = parse_cad_params(text, rel)
                if res["params"] or res["modules"]:
                    add_node(file_id, "cad", rel)
                    for prm in res["params"][:60]:
                        params.append(prm)
                        nid = f"param:{rel}:{prm['name']}"
                        add_node(nid, "param", f"{prm['name']}={prm['value']}")
                        add_edge(file_id, nid, "HAS_PARAM")

        for (src_file, gpio), syms in sorted(per_file_pins.items()):
            uniq = sorted(set(syms))
            if len(uniq) > 1:
                conflicts.append({"source": src_file, "gpio": gpio, "symbols": uniq})

    return {
        "stats": {
            "nodes": len(nodes),
            "edges": len(edges),
            "pins": len(pins),
            "parts": len(parts),
            "params": len(params),
            "structs": len(structs),
            "conflicts": len(conflicts),
        },
        "nodes": list(nodes.values()),
        "edges": edges,
        "pins": pins,
        "parts": parts,
        "params": params,
        "structs": structs,
        "conflicts": conflicts,
    }
