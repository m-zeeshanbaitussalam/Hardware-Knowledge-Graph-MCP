"""Self-contained interactive Force-Directed HTML viewer for Hardware-Knowledge-Graph-MCP."""
import json
from html import escape


def render_html(graph: dict, title: str = "Hardware Knowledge Graph") -> str:
    safe_json = json.dumps(graph, ensure_ascii=False).replace("</", "<\\/")
    safe_title = escape(title)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{safe_title}</title>
<style>
  :root {{
    --bg:#040a14; --panel:#0b1526; --panel2:#0f1d35; --line:#1d3150;
    --ink:#e6eef8; --mut:#8fa3be; --ac:#38bdf8; --ok:#4ade80; --bad:#f87171; --warn:#fbbf24;
  }}
  * {{ box-sizing:border-box; }}
  body {{
    margin:0;
    background:radial-gradient(circle at 82% 8%,rgba(14,165,233,.16),transparent 36%),
               radial-gradient(circle at 12% 24%,rgba(167,139,250,.10),transparent 34%),
               var(--bg);
    color:var(--ink);
    font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;
  }}
  main {{ max-width:1360px; margin:0 auto; padding:22px 20px 64px; }}
  header {{ display:flex; justify-content:space-between; align-items:flex-end; gap:16px; flex-wrap:wrap; margin-bottom:14px; }}
  h1 {{ margin:0 0 4px; font-size:clamp(22px,3.2vw,34px); letter-spacing:-.02em; }}
  .sub {{ color:var(--mut); margin:0; font-size:13.5px; }}
  .sub strong {{ color:#f1f5f9; }}
  .repo-link {{
    color:#7dd3fc; text-decoration:none; font:600 12.5px ui-monospace,Consolas,monospace;
    padding:7px 12px; border:1px solid #1e3a5f; border-radius:8px; background:rgba(14,165,233,.1);
    white-space:nowrap;
  }}
  .repo-link:hover {{ background:rgba(14,165,233,.2); }}
  .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(120px,1fr)); gap:9px; margin:12px 0 14px; }}
  .card {{ background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:10px 13px; }}
  .card b {{ display:block; font-size:22px; color:var(--ac); font-variant-numeric:tabular-nums; line-height:1.15; }}
  .card.bad b {{ color:var(--bad); }}
  .card.ok b {{ color:var(--ok); }}
  .card span {{ font-size:10.5px; color:var(--mut); text-transform:uppercase; letter-spacing:.08em; }}
  .stage {{
    position:relative; background:linear-gradient(180deg,#061020 0%,#040b17 100%);
    border:1px solid var(--line); border-radius:14px; overflow:hidden; margin-bottom:16px;
    box-shadow:0 20px 44px -22px rgba(0,0,0,.75);
  }}
  .toolbar {{
    display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px;
    padding:10px 12px; background:rgba(11,21,38,.92); border-bottom:1px solid var(--line);
  }}
  .pills {{ display:flex; flex-wrap:wrap; gap:6px; }}
  .pill {{
    display:inline-flex; align-items:center; gap:6px; cursor:pointer;
    padding:4px 10px; border-radius:999px; font-size:11.5px; font-weight:600;
    border:1px solid var(--line); background:#081223; color:#cbd5e1; transition:.15s;
  }}
  .pill:hover {{ border-color:#38bdf8; color:#fff; }}
  .pill.active {{ background:#0f2a47; border-color:#38bdf8; color:#7dd3fc; }}
  .dot {{ width:8px; height:8px; border-radius:50%; display:inline-block; }}
  .tools-right {{ display:flex; align-items:center; gap:8px; flex:1 1 260px; max-width:440px; justify-content:flex-end; }}
  .tools-right input {{
    flex:1; min-width:160px; padding:6px 11px; border-radius:8px;
    border:1px solid var(--line); background:#060f1e; color:var(--ink); font-size:13px;
  }}
  .tools-right button {{
    padding:6px 10px; border-radius:8px; border:1px solid var(--line); background:#0d1a30;
    color:#cbd5e1; font-size:12px; font-weight:600; cursor:pointer; white-space:nowrap;
  }}
  .tools-right button:hover {{ border-color:#38bdf8; color:#fff; }}
  .canvas-wrap {{ position:relative; width:100%; height:clamp(420px,62vh,580px); }}
  canvas {{ width:100%; height:100%; display:block; cursor:grab; touch-action:none; }}
  canvas:active {{ cursor:grabbing; }}
  .hud-hint {{
    position:absolute; left:12px; bottom:10px; pointer-events:none;
    padding:4px 10px; border-radius:7px; background:rgba(4,10,20,.78); border:1px solid var(--line);
    color:var(--mut); font:11px ui-monospace,Consolas,monospace;
  }}
  .inspector {{
    position:absolute; right:12px; top:12px; width:272px; max-height:calc(100% - 24px); overflow-y:auto;
    background:rgba(9,18,33,.92); backdrop-filter:blur(10px);
    border:1px solid #264166; border-radius:11px; padding:12px 14px; font-size:12.5px;
    box-shadow:0 12px 30px rgba(0,0,0,.55); display:none;
  }}
  .inspector.show {{ display:block; }}
  .inspector h3 {{ margin:0 0 4px; font-size:13.5px; color:#f8fafc; word-break:break-word; }}
  .inspector .meta {{ color:var(--mut); font:11px ui-monospace,Consolas,monospace; margin-bottom:8px; word-break:break-all; }}
  .inspector ul {{ margin:6px 0 0; padding:0; list-style:none; display:grid; gap:4px; }}
  .inspector li {{ padding:4px 7px; border-radius:6px; background:#0d1a30; border:1px solid #1b2f4d; cursor:pointer; font-size:11.5px; color:#cbd5e1; }}
  .inspector li:hover {{ border-color:#38bdf8; color:#fff; }}
  .inspector .close {{ float:right; background:none; border:0; color:var(--mut); cursor:pointer; font-size:15px; line-height:1; }}
  .tip {{
    position:absolute; pointer-events:none; display:none; z-index:4;
    padding:5px 9px; border-radius:7px; background:#0f172a; border:1px solid #38bdf8;
    color:#f8fafc; font-size:11.5px; white-space:nowrap; box-shadow:0 6px 18px rgba(0,0,0,.5);
  }}
  .table-wrap {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; overflow:hidden; }}
  .table-head {{ display:flex; justify-content:space-between; align-items:center; padding:10px 14px; border-bottom:1px solid var(--line); background:#091223; }}
  .table-head span {{ font-size:12px; color:var(--mut); font-family:ui-monospace,Consolas,monospace; }}
  table {{ width:100%; border-collapse:collapse; }}
  th,td {{ padding:8px 12px; border-bottom:1px solid #14243d; text-align:left; font-size:13px; }}
  th {{ color:var(--mut); font-size:11px; text-transform:uppercase; letter-spacing:.05em; background:#0a1527; }}
  tbody tr {{ cursor:pointer; }}
  tbody tr:hover {{ background:#11223d; }}
  tbody tr.selected {{ background:#123055; }}
  .tag {{ display:inline-flex; align-items:center; gap:5px; padding:1px 8px; border-radius:999px; font-size:11px; border:1px solid var(--line); background:#071122; }}
</style>
</head>
<body><main>
  <header>
    <div>
      <h1>{safe_title}</h1>
      <p class="sub">Interactive cross-domain force graph (Firmware GPIOs · FluidNC YAML · Structs · CAN IDs · BOM · CAD params) · <strong>Muhammad Zeeshan</strong></p>
    </div>
    <a class="repo-link" href="https://github.com/m-zeeshanbaitussalam/Hardware-Knowledge-Graph-MCP">GitHub · hwkg MCP →</a>
  </header>

  <div class="stats" id="stats"></div>

  <section class="stage">
    <div class="toolbar">
      <div class="pills" id="filters"></div>
      <div class="tools-right">
        <input id="q" type="search" placeholder="Search GPIO, struct, symbol, part, or file…">
        <button id="fitBtn" type="button">Reset View</button>
      </div>
    </div>
    <div class="canvas-wrap" id="wrap">
      <canvas id="cv"></canvas>
      <div class="tip" id="tip"></div>
      <aside class="inspector" id="insp">
        <button class="close" id="inspClose" title="Close">×</button>
        <h3 id="inspTitle"></h3>
        <div class="meta" id="inspMeta"></div>
        <div style="font-size:11px;color:#8fa3be;text-transform:uppercase;letter-spacing:.07em;">Connected Nodes (<span id="inspCount">0</span>)</div>
        <ul id="inspList"></ul>
      </aside>
      <div class="hud-hint" id="hudHint">Drag nodes · Scroll zoom · Drag background to pan · Click node to inspect</div>
    </div>
  </section>

  <section class="table-wrap">
    <div class="table-head">
      <strong>Indexed Hardware Entities</strong>
      <span id="tblMeta">0 / 0 shown</span>
    </div>
    <table>
      <thead><tr><th>Kind</th><th>Label</th><th>File / Details</th></tr></thead>
      <tbody id="rows"></tbody>
    </table>
  </section>
</main>
<script>window.__HWKG__ = {safe_json};</script>
<script>
(() => {{
  const G = window.__HWKG__ || {{ nodes: [], edges: [], stats: {{}} }};
  const S = G.stats || {{}};
  const COLORS = {{
    firmware: "#38bdf8",
    config: "#2dd4bf",
    gpio: "#4ade80",
    struct: "#a78bfa",
    library: "#94a3b8",
    can_id: "#fbbf24",
    bom: "#fb7185",
    part: "#fda4af",
    cad: "#60a5fa",
    param: "#93c5fd",
  }};
  const HUBS = new Set(["firmware", "config", "bom", "cad"]);

  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => (
    {{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]
  ));

  document.getElementById("stats").innerHTML = [
    ["Nodes", S.nodes, ""], ["Edges", S.edges, ""], ["GPIO Pins", S.pins, ""],
    ["Structs", S.structs, ""], ["BOM Parts", S.parts, ""], ["CAD Params", S.params, ""],
    ["Conflicts", S.conflicts, S.conflicts ? "bad" : "ok"],
  ].map(([k,v,c]) => `<div class="card ${{c}}"><b>${{v ?? 0}}</b><span>${{k}}</span></div>`).join("");

  // Build deterministic node/edge graph
  const rawNodes = Array.isArray(G.nodes) ? G.nodes : [];
  const rawEdges = Array.isArray(G.edges) ? G.edges : [];
  const nodes = rawNodes.map((n, i) => ({{
    ...n,
    idx: i,
    isHub: HUBS.has(n.kind),
    color: COLORS[n.kind] || "#cbd5e1",
    x: 0, y: 0, vx: 0, vy: 0,
    deg: 0,
    short: String(n.label || "").split("/").pop().replace(/\\.(ino|cpp|hpp|h|c|yaml|csv|py|scad)$/i, "").slice(0, 22),
  }}));
  const byId = new Map(nodes.map((n) => [n.id, n]));
  const edges = [];
  const adj = new Map(nodes.map((n) => [n.id, new Set()]));
  for (const e of rawEdges) {{
    const a = byId.get(e.source), b = byId.get(e.target);
    if (!a || !b || a === b) continue;
    edges.push({{ a, b, rel: e.rel || e.kind || "link" }});
    a.deg++; b.deg++;
    adj.get(a.id).add(b);
    adj.get(b.id).add(a);
  }}

  // Deterministic ring seeding around hubs (fast convergence, zero flicker)
  const hubs = nodes.filter((n) => n.isHub);
  hubs.forEach((h, i) => {{
    const ang = -Math.PI / 2 + (i * 2 * Math.PI) / Math.max(hubs.length, 1);
    const rad = Math.max(180, Math.min(310, hubs.length * 24));
    h.x = Math.cos(ang) * rad;
    h.y = Math.sin(ang) * rad * 0.72;
  }});
  nodes.forEach((n, i) => {{
    if (n.isHub) return;
    const nbrs = [...(adj.get(n.id) || [])];
    const hub = nbrs.find((m) => m.isHub) || nbrs[0];
    const ang = ((i * 2.399963) % (Math.PI * 2));
    if (hub) {{
      n.x = hub.x + Math.cos(ang) * (58 + (i % 5) * 14);
      n.y = hub.y + Math.sin(ang) * (58 + (i % 5) * 14);
    }} else {{
      n.x = Math.cos(ang) * 260;
      n.y = Math.sin(ang) * 180;
    }}
  }});

  // State & filters (declared before physics warm-up)
  let activeKind = "all";
  let query = "";
  let hovered = null;
  let selected = null;
  let dragged = null;
  let panning = false;
  let dragStart = null;
  let cam = {{ x: 0, y: 0, k: 1 }};

  // Fast physics warm-up (O(N^2) fine for N <= 600)
  function stepPhysics(alpha) {{
    const n = nodes.length;
    const rep = n > 200 ? 1150 : 1900;
    for (let i = 0; i < n; i++) {{
      const a = nodes[i];
      for (let j = i + 1; j < n; j++) {{
        const b = nodes[j];
        let dx = b.x - a.x, dy = b.y - a.y;
        let d2 = dx * dx + dy * dy + 25;
        if (d2 > 140000) continue;
        const mult = (a.isHub && b.isHub) ? 3.2 : (a.isHub || b.isHub) ? 1.4 : 0.85;
        const f = (rep * mult * alpha) / d2;
        const fx = dx * f, fy = dy * f;
        a.vx -= fx; a.vy -= fy;
        b.vx += fx; b.vy += fy;
      }}
    }}
    for (const e of edges) {{
      const dx = e.b.x - e.a.x, dy = e.b.y - e.a.y;
      const dist = Math.hypot(dx, dy) || 1;
      const target = (e.a.isHub && e.b.isHub) ? 150 : 62;
      const k = 0.045 * alpha;
      const f = (dist - target) * k;
      const fx = (dx / dist) * f, fy = (dy / dist) * f;
      e.a.vx += fx; e.a.vy += fy;
      e.b.vx -= fx; e.b.vy -= fy;
    }}
    for (const nd of nodes) {{
      nd.vx -= nd.x * 0.008 * alpha;
      nd.vy -= nd.y * 0.011 * alpha;
      if (nd === dragged) continue;
      nd.vx *= 0.80; nd.vy *= 0.80;
      nd.x += nd.vx; nd.y += nd.vy;
    }}
  }}
  for (let s = 0; s < 140; s++) stepPhysics(1.0 - s / 160);

  const kindCounts = {{}};
  for (const n of nodes) kindCounts[n.kind] = (kindCounts[n.kind] || 0) + 1;
  const filterOrder = ["all", ...Object.keys(kindCounts).sort((a,b) => kindCounts[b] - kindCounts[a])];
  const filtersEl = document.getElementById("filters");
  function renderFilters() {{
    filtersEl.innerHTML = filterOrder.map((k) => {{
      const cnt = k === "all" ? nodes.length : kindCounts[k];
      const dot = k === "all" ? "" : `<span class="dot" style="background:${{COLORS[k] || '#cbd5e1'}}"></span>`;
      const cls = k === activeKind ? "pill active" : "pill";
      return `<button class="${{cls}}" data-kind="${{esc(k)}}" type="button">${{dot}}${{esc(k === "all" ? "All" : k)}} <span style="opacity:.65">${{cnt}}</span></button>`;
    }}).join("");
  }}
  filtersEl.addEventListener("click", (ev) => {{
    const btn = ev.target.closest("button[data-kind]");
    if (!btn) return;
    activeKind = btn.dataset.kind;
    renderFilters();
    drawTable();
  }});
  renderFilters();

  const matches = (n) => {{
    if (activeKind !== "all" && n.kind !== activeKind) return false;
    if (!query) return true;
    return `${{n.kind}} ${{n.label}} ${{n.id}} ${{n.footprint || ""}}`.toLowerCase().includes(query);
  }};

  // Canvas setup
  const wrap = document.getElementById("wrap");
  const cv = document.getElementById("cv");
  const ctx = cv.getContext("2d");
  const tip = document.getElementById("tip");
  let W = 900, H = 520, dpr = 1;

  function fitView() {{
    if (!nodes.length) return;
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    for (const n of nodes) {{
      if (n.x < x0) x0 = n.x; if (n.x > x1) x1 = n.x;
      if (n.y < y0) y0 = n.y; if (n.y > y1) y1 = n.y;
    }}
    const bw = Math.max(120, x1 - x0 + 120), bh = Math.max(120, y1 - y0 + 120);
    cam.k = Math.max(0.28, Math.min(2.2, Math.min(W / bw, H / bh) * 0.92));
    cam.x = -(x0 + x1) / 2;
    cam.y = -(y0 + y1) / 2;
  }}

  function resize() {{
    const r = wrap.getBoundingClientRect();
    W = Math.max(300, r.width);
    H = Math.max(300, r.height);
    dpr = Math.min(2, window.devicePixelRatio || 1);
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    fitView();
  }}
  resize();
  new ResizeObserver(resize).observe(wrap);

  const worldToScreen = (x, y) => [W / 2 + (x + cam.x) * cam.k, H / 2 + (y + cam.y) * cam.k];
  const screenToWorld = (sx, sy) => [(sx - W / 2) / cam.k - cam.x, (sy - H / 2) / cam.k - cam.y];
  const radiusOf = (n) => n.isHub ? Math.max(9.5, Math.min(18, 7 + Math.sqrt(n.deg) * 1.9)) : Math.max(3.6, Math.min(7.5, 3.2 + Math.sqrt(n.deg) * 0.8));

  function pickNode(sx, sy) {{
    const [wx, wy] = screenToWorld(sx, sy);
    let best = null, bestD = Infinity;
    for (const n of nodes) {{
      const hit = radiusOf(n) + 7 / cam.k;
      const d = Math.hypot(n.x - wx, n.y - wy);
      if (d <= hit && d < bestD) {{ best = n; bestD = d; }}
    }}
    return best;
  }}

  function selectNode(n, center = false) {{
    selected = n;
    const insp = document.getElementById("insp");
    if (!n) {{
      insp.classList.remove("show");
      drawTable();
      return;
    }}
    const nbrs = [...(adj.get(n.id) || [])].sort((a,b) => (b.isHub - a.isHub) || a.label.localeCompare(b.label));
    document.getElementById("inspTitle").textContent = n.label;
    document.getElementById("inspMeta").textContent = `${{n.kind.toUpperCase()}} · ${{n.footprint || n.id}}`;
    document.getElementById("inspCount").textContent = String(nbrs.length);
    document.getElementById("inspList").innerHTML = nbrs.slice(0, 24).map((m) =>
      `<li data-id="${{esc(m.id)}}"><span class="dot" style="background:${{m.color}};margin-right:6px;"></span>${{esc(m.short || m.label)}} <span style="opacity:.55">(${{esc(m.kind)}})</span></li>`
    ).join("");
    insp.classList.add("show");
    if (center) {{
      cam.x = -n.x;
      cam.y = -n.y;
      cam.k = Math.max(cam.k, 1.35);
    }}
    drawTable();
  }}
  document.getElementById("inspClose").addEventListener("click", () => selectNode(null));
  document.getElementById("inspList").addEventListener("click", (ev) => {{
    const li = ev.target.closest("li[data-id]");
    if (li && byId.has(li.dataset.id)) selectNode(byId.get(li.dataset.id), true);
  }});
  document.getElementById("fitBtn").addEventListener("click", () => {{
    selectNode(null);
    activeKind = "all";
    query = "";
    document.getElementById("q").value = "";
    renderFilters();
    fitView();
    drawTable();
  }});

  function drawTable() {{
    const matched = nodes.filter(matches);
    const list = matched.slice(0, 120);
    document.getElementById("tblMeta").textContent = `${{list.length}} / ${{matched.length}} matched (${{nodes.length}} total)`;
    document.getElementById("rows").innerHTML = list.map((n) => {{
      const cls = selected && selected.id === n.id ? ' class="selected"' : "";
      return `<tr data-id="${{esc(n.id)}}"${{cls}}>
        <td><span class="tag"><span class="dot" style="background:${{n.color}}"></span>${{esc(n.kind)}}</span></td>
        <td><strong>${{esc(n.label)}}</strong></td>
        <td style="color:#94a3b8">${{esc(n.footprint || n.id.split(":").slice(1).join(":"))}}</td>
      </tr>`;
    }}).join("");
  }}
  document.getElementById("rows").addEventListener("click", (ev) => {{
    const tr = ev.target.closest("tr[data-id]");
    if (tr && byId.has(tr.dataset.id)) {{
      selectNode(byId.get(tr.dataset.id), true);
      window.scrollTo({{ top: 0, behavior: "smooth" }});
    }}
  }});
  document.getElementById("q").addEventListener("input", (ev) => {{
    query = ev.target.value.trim().toLowerCase();
    drawTable();
  }});
  drawTable();

  // Pointer interactions
  cv.addEventListener("pointerdown", (ev) => {{
    const r = cv.getBoundingClientRect();
    const sx = ev.clientX - r.left, sy = ev.clientY - r.top;
    const hit = pickNode(sx, sy);
    dragStart = {{ sx, sy, cx: cam.x, cy: cam.y, moved: false }};
    if (hit) {{
      dragged = hit;
    }} else {{
      panning = true;
    }}
    cv.setPointerCapture(ev.pointerId);
  }});
  cv.addEventListener("pointermove", (ev) => {{
    const r = cv.getBoundingClientRect();
    const sx = ev.clientX - r.left, sy = ev.clientY - r.top;
    if (dragged) {{
      const [wx, wy] = screenToWorld(sx, sy);
      dragged.x = wx; dragged.y = wy; dragged.vx = 0; dragged.vy = 0;
      dragStart.moved = true;
      tip.style.display = "none";
      return;
    }}
    if (panning && dragStart) {{
      const dx = sx - dragStart.sx, dy = sy - dragStart.sy;
      if (Math.hypot(dx, dy) > 3) dragStart.moved = true;
      cam.x = dragStart.cx + dx / cam.k;
      cam.y = dragStart.cy + dy / cam.k;
      return;
    }}
    const hit = pickNode(sx, sy);
    hovered = hit;
    if (hit) {{
      cv.style.cursor = "pointer";
      tip.innerHTML = `<span class="dot" style="background:${{hit.color}};margin-right:6px;"></span><b>${{esc(hit.label)}}</b> <span style="opacity:.7">· ${{esc(hit.kind)}} (${{hit.deg}} links)</span>`;
      tip.style.left = `${{Math.min(sx + 14, W - 260)}}px`;
      tip.style.top = `${{Math.max(10, sy - 30)}}px`;
      tip.style.display = "block";
    }} else {{
      cv.style.cursor = "grab";
      tip.style.display = "none";
    }}
  }});
  cv.addEventListener("pointerup", (ev) => {{
    if (dragStart && !dragStart.moved) {{
      const r = cv.getBoundingClientRect();
      selectNode(pickNode(ev.clientX - r.left, ev.clientY - r.top), false);
    }}
    dragged = null; panning = false; dragStart = null;
  }});
  cv.addEventListener("pointerleave", () => {{ hovered = null; tip.style.display = "none"; }});
  cv.addEventListener("wheel", (ev) => {{
    ev.preventDefault();
    const factor = ev.deltaY < 0 ? 1.12 : 0.89;
    cam.k = Math.max(0.28, Math.min(3.4, cam.k * factor));
  }}, {{ passive: false }});

  // Expose light hook for automated testing/demos
  window.__HWKG_UI__ = {{
    setFilter(kind) {{ activeKind = kind; renderFilters(); drawTable(); }},
    setSearch(txt) {{ query = String(txt || "").trim().toLowerCase(); document.getElementById("q").value = txt; drawTable(); }},
    selectFirstHub() {{ if (hubs.length) selectNode(hubs[0], false); }},
    selectByKind(kind) {{ const f = nodes.find((n) => n.kind === kind); if (f) selectNode(f, true); }},
    resetView() {{ fitView(); selectNode(null); }},
    stats() {{ return {{ nodes: nodes.length, edges: edges.length, hubs: hubs.length }}; }},
  }};

  // Smooth render loop with faint ambient breathing on hub rings
  let t0 = performance.now();
  function render(now) {{
    const t = (now - t0) * 0.001;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);

    // Subtle blueprint dot grid
    const step = 44 * Math.max(0.6, Math.min(1.5, cam.k));
    const ox = ((W / 2 + cam.x * cam.k) % step + step) % step;
    const oy = ((H / 2 + cam.y * cam.k) % step + step) % step;
    ctx.fillStyle = "rgba(56,189,248,0.08)";
    for (let x = ox; x < W; x += step) {{
      for (let y = oy; y < H; y += step) {{
        ctx.fillRect(x, y, 1.4, 1.4);
      }}
    }}

    const focus = hovered || selected;
    const focusSet = focus ? adj.get(focus.id) : null;
    const hasFilter = activeKind !== "all" || !!query;

    // Edges
    for (const e of edges) {{
      const [ax, ay] = worldToScreen(e.a.x, e.a.y);
      const [bx, by] = worldToScreen(e.b.x, e.b.y);
      const touchFocus = focus && (e.a === focus || e.b === focus);
      const matchBoth = !hasFilter || (matches(e.a) && matches(e.b));
      ctx.beginPath();
      ctx.moveTo(ax, ay); ctx.lineTo(bx, by);
      if (touchFocus) {{
        ctx.strokeStyle = "rgba(56,189,248,0.88)";
        ctx.lineWidth = 1.9;
      }} else if (focus) {{
        ctx.strokeStyle = "rgba(56,189,248,0.045)";
        ctx.lineWidth = 0.8;
      }} else if (hasFilter) {{
        ctx.strokeStyle = matchBoth ? "rgba(56,189,248,0.36)" : "rgba(100,116,139,0.05)";
        ctx.lineWidth = matchBoth ? 1.25 : 0.7;
      }} else {{
        ctx.strokeStyle = (e.a.isHub && e.b.isHub) ? "rgba(56,189,248,0.30)" : "rgba(56,189,248,0.16)";
        ctx.lineWidth = (e.a.isHub && e.b.isHub) ? 1.4 : 0.9;
      }}
      ctx.stroke();
    }}

    // Nodes
    for (const n of nodes) {{
      const [sx, sy] = worldToScreen(n.x, n.y);
      if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;
      const r = radiusOf(n) * Math.max(0.75, Math.min(1.3, cam.k));
      const inFocus = !focus || n === focus || focusSet.has(n);
      const matched = matches(n);
      const alpha = focus ? (inFocus ? 1 : 0.14) : (hasFilter ? (matched ? 1 : 0.12) : 0.95);

      ctx.globalAlpha = alpha;
      if (n.isHub || n === focus || (hasFilter && matched)) {{
        const glowR = r + (n === focus ? 9 + Math.sin(t * 4) * 2 : 5);
        ctx.fillStyle = n.color;
        ctx.globalAlpha = alpha * (n === focus ? 0.28 : 0.13);
        ctx.beginPath(); ctx.arc(sx, sy, glowR, 0, Math.PI * 2); ctx.fill();
        ctx.globalAlpha = alpha;
      }}
      ctx.fillStyle = n.color;
      ctx.beginPath(); ctx.arc(sx, sy, r, 0, Math.PI * 2); ctx.fill();
      if (n.isHub || n === selected || n === hovered) {{
        ctx.strokeStyle = n === selected ? "#ffffff" : "#040a14";
        ctx.lineWidth = n === selected ? 2.2 : 1.3;
        ctx.stroke();
      }}
      if (n.isHub || n === focus || (cam.k > 1.35 && matched)) {{
        ctx.font = n.isHub ? "700 11.5px system-ui,Segoe UI,sans-serif" : "600 10.5px system-ui,Segoe UI,sans-serif";
        ctx.textAlign = "center";
        ctx.fillStyle = "#f1f5f9";
        ctx.fillText(n.short, sx, sy - r - 5);
      }}
    }}
    ctx.globalAlpha = 1;
    requestAnimationFrame(render);
  }}
  requestAnimationFrame(render);
}})();
</script></body></html>
"""
