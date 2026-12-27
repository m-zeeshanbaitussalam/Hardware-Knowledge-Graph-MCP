"""Zero-dependency parsers for embedded firmware, FluidNC YAML, BOM CSV, and CAD-as-Code."""
import ast
import csv
import io
import re

PIN_DEFINE_RE = re.compile(r"^\s*#define\s+([A-Za-z_]*(?:PIN|GPIO|CS|CSN|CE|RST|DIO|SDA|SCL|RX|TX|MOTOR|LED|BTN|SW|FLEX|THR|YAW|PIT|ROL)[A-Za-z0-9_]*)\s+(\d+)\b", re.M)
INCLUDE_RE = re.compile(r'^\s*#include\s+[<"]([^>"]+)[>"]', re.M)
STRUCT_RE = re.compile(r"\bstruct\s+(?:__attribute__\s*\(\([^)]*\)\)\s*)?([A-Za-z_][A-Za-z0-9_]*)\s*\{")
CAN_ID_RE = re.compile(r"\b(?:CAN|CMD|STATUS|TELEM|PARAM|SYNC|ID)\w*\s*=\s*(0x[0-9A-Fa-f]{2,4})\b")
YAML_GPIO_RE = re.compile(r"^\s*([A-Za-z0-9_]+)\s*:\s*gpio\.(\d+)(?:[:\w]*)?", re.M)
SCAD_PARAM_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(-?\d+(?:\.\d+)?)\s*;", re.M)
SCAD_MOD_RE = re.compile(r"^\s*module\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", re.M)


def parse_arduino_cpp(text: str, source: str) -> dict:
    pins = [{"symbol": m.group(1), "gpio": m.group(2), "source": source} for m in PIN_DEFINE_RE.finditer(text)]
    includes = sorted(set(INCLUDE_RE.findall(text)))
    structs = sorted(set(STRUCT_RE.findall(text)))
    can_ids = sorted(set(CAN_ID_RE.findall(text)))
    return {"source": source, "pins": pins, "includes": includes, "structs": structs, "can_ids": can_ids}


def parse_fluidnc_yaml(text: str, source: str) -> dict:
    pins = []
    for m in YAML_GPIO_RE.finditer(text):
        pins.append({"symbol": m.group(1), "gpio": m.group(2), "source": source})
    return {"source": source, "pins": pins}


def parse_bom_csv(text: str, source: str) -> dict:
    parts = []
    reader = csv.DictReader(io.StringIO(text))
    for row in reader:
        norm = {str(k or "").strip().lower(): str(v or "").strip() for k, v in row.items()}
        ref = norm.get("reference") or norm.get("ref") or norm.get("designator") or ""
        val = norm.get("value") or norm.get("part") or norm.get("mpn") or norm.get("description") or ""
        fp = norm.get("footprint") or norm.get("package") or ""
        if ref or val:
            parts.append({"reference": ref, "value": val, "footprint": fp, "source": source})
    return {"source": source, "parts": parts}


def parse_cad_params(text: str, source: str) -> dict:
    params, modules = [], []
    if source.lower().endswith(".scad"):
        for m in SCAD_PARAM_RE.finditer(text):
            params.append({"name": m.group(1), "value": m.group(2), "source": source})
        modules = sorted(set(SCAD_MOD_RE.findall(text)))
    elif source.lower().endswith(".py"):
        try:
            tree = ast.parse(text, filename=source)
        except SyntaxError:
            return {"source": source, "params": [], "modules": []}
        for node in tree.body:
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, (int, float)):
                for tgt in node.targets:
                    if isinstance(tgt, ast.Name):
                        params.append({"name": tgt.id, "value": str(node.value.value), "source": source})
            elif isinstance(node, ast.FunctionDef):
                modules.append(node.name)
    return {"source": source, "params": params, "modules": modules}
