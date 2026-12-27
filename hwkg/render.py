"""Self-contained interactive HTML viewer for Hardware-Knowledge-Graph-MCP."""
import json


def render_html(graph: dict, title: str = "Hardware Knowledge Graph") -> str:
    safe_json = json.dumps(graph, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>
  :root {{ --bg:#050b16; --panel:#0c172a; --line:#1e3050; --ink:#e2e8f0; --mut:#94a3b8; --ac:#38bdf8; --ok:#4ade80; --bad:#f87171; --warn:#fbbf24; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:radial-gradient(circle at 80% 10%,#0d2542,transparent 40%),var(--bg); color:var(--ink); font:14px/1.5 system-ui,-apple-system,Segoe UI,sans-serif; }}
  main {{ max-width:1260px; margin:0 auto; padding:26px 20px 60px; }}
  h1 {{ margin:0 0 6px; font-size:clamp(24px,4vw,38px); }}
  .sub {{ color:var(--mut); margin:0 0 18px; }}
  .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(130px,1fr)); gap:10px; margin:16px 0; }}
  .card {{ background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:12px 14px; }}
  .card b {{ display:block; font-size:24px; color:var(--ac); }}
  .card.bad b {{ color:var(--bad); }}
  .card.ok b {{ color:var(--ok); }}
  .card span {{ font-size:11px; color:var(--mut); text-transform:uppercase; letter-spacing:.08em; }}
  .grid {{ display:grid; grid-template-columns:1.2fr 1fr; gap:14px; align-items:start; }}
  @media(max-width:900px) {{ .grid {{ grid-template-columns:1fr; }} }}
  canvas {{ width:100%; height:auto; aspect-ratio:640/540; display:block; background:#071122; border:1px solid var(--line); border-radius:12px; }}
  table {{ width:100%; border-collapse:collapse; background:var(--panel); border:1px solid var(--line); border-radius:12px; overflow:hidden; }}
  th,td {{ padding:8px 10px; border-bottom:1px solid var(--line); text-align:left; font-size:13px; }}
  th {{ color:var(--mut); font-size:11px; text-transform:uppercase; background:#0a1324; }}
  input {{ width:100%; padding:9px 12px; margin-bottom:10px; border-radius:8px; border:1px solid var(--line); background:var(--panel); color:var(--ink); }}
  .tag {{ display:inline-block; padding:1px 7px; border-radius:5px; font-size:11px; border:1px solid var(--line); }}
</style>
</head>
<body><main>
  <h1>{title}</h1>
  <p class="sub">Cross-domain embedded hardware index (Firmware GPIOs · FluidNC YAML · Structs · CAN IDs · BOM · CAD params) · Authored by <strong>Muhammad Zeeshan</strong></p>
  <div class="stats" id="stats"></div>
  <div class="grid">
    <div><canvas id="cv" width="640" height="540"></canvas></div>
    <div>
      <input id="q" type="search" placeholder="Search GPIO, struct, symbol, file, or part…">
      <table><thead><tr><th>Kind</th><th>Label</th><th>File / Details</th></tr></thead><tbody id="rows"></tbody></table>
    </div>
  </div>
</main>
<script>window.__HWKG__ = {safe_json};</script>
<script>
const G = window.__HWKG__;
const S = G.stats || {{}};
document.getElementById("stats").innerHTML = [
  ["Nodes", S.nodes, ""], ["Edges", S.edges, ""], ["GPIO Pins", S.pins, ""],
  ["Structs", S.structs, ""], ["BOM Parts", S.parts, ""], ["CAD Params", S.params, ""],
  ["Conflicts", S.conflicts, S.conflicts ? "bad" : "ok"]
].map(([k,v,c])=>`<div class="card ${{c}}"><b>${{v||0}}</b><span>${{k}}</span></div>`).join("");

function esc(s){{ return String(s||"").replace(/[&<>"']/g,c=>({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c])); }}
function drawTable(){{
  const q = document.getElementById("q").value.trim().toLowerCase();
  const list = (G.nodes||[]).filter(n=>!q || `${{n.kind}} ${{n.label}} ${{n.id}}`.toLowerCase().includes(q)).slice(0,120);
  document.getElementById("rows").innerHTML = list.map(n=>`<tr>
    <td><span class="tag">${{esc(n.kind)}}</span></td>
    <td><strong>${{esc(n.label)}}</strong></td>
    <td style="color:#94a3b8">${{esc(n.footprint || n.id.split(":").slice(1).join(":"))}}</td>
  </tr>`).join("");
}}
document.getElementById("q").addEventListener("input", drawTable);
drawTable();

// Clean radial layout on HTML5 Canvas
const cv = document.getElementById("cv"), ctx = cv.getContext("2d");
const nodes = (G.nodes||[]).slice(0, 90);
const pos = {{}};
const colors = {{ firmware:"#38bdf8", config:"#2dd4bf", gpio:"#4ade80", struct:"#a78bfa", library:"#64748b", can_id:"#fbbf24", bom:"#fb7185", part:"#fda4af", cad:"#60a5fa", param:"#93c5fd" }};
const files = nodes.filter(n=>["firmware","config","bom","cad"].includes(n.kind));
const leaves = nodes.filter(n=>!["firmware","config","bom","cad"].includes(n.kind));
const cx = cv.width/2, cy = cv.height/2;
files.forEach((n,i)=>{{ const a=-Math.PI/2+i*2*Math.PI/Math.max(files.length,1); pos[n.id]=[cx+Math.cos(a)*118, cy+Math.sin(a)*118]; }});
leaves.forEach((n,i)=>{{ const a=-Math.PI/2+i*2*Math.PI/Math.max(leaves.length,1); pos[n.id]=[cx+Math.cos(a)*245, cy+Math.sin(a)*220]; }});
ctx.strokeStyle = "rgba(56,189,248,0.18)";
(G.edges||[]).forEach(e=>{{ const a=pos[e.source], b=pos[e.target]; if(a&&b){{ ctx.beginPath(); ctx.moveTo(a[0],a[1]); ctx.lineTo(b[0],b[1]); ctx.stroke(); }} }});
nodes.forEach(n=>{{
  const p = pos[n.id]; if(!p) return;
  const isFile = ["firmware","config","bom","cad"].includes(n.kind);
  ctx.fillStyle = colors[n.kind] || "#cbd5e1";
  ctx.beginPath(); ctx.arc(p[0],p[1], isFile?7:3.5, 0, Math.PI*2); ctx.fill();
  if(isFile){{
    const ang = Math.atan2(p[1]-cy, p[0]-cx);
    ctx.fillStyle="#e2e8f0"; ctx.font="600 10.5px system-ui";
    ctx.textAlign = Math.cos(ang) >= 0 ? "left" : "right";
    const lbl = n.label.split("/").pop().replace(/\\.(ino|cpp|hpp|yaml|csv|py|scad)$/i,"").slice(0,18);
    ctx.fillText(lbl, p[0]+Math.cos(ang)*11, p[1]+Math.sin(ang)*11+3);
  }}
}});
</script></body></html>
"""
