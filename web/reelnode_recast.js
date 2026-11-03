// ReelNode Recast & Restage: sidebar panel. MIT, (c) REEL/NODE.
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const ACC = "#38B6E8";
const CSS = `
.rnr{font:13px/1.45 Inter,system-ui,sans-serif;color:#e8eaee;padding:12px 12px 40px;box-sizing:border-box;height:100%;overflow:auto;background:#121418}
.rnr h2{font-size:15px;margin:0 0 2px;letter-spacing:.02em}.rnr .brand{color:${ACC};font-size:11px;letter-spacing:.14em;font-weight:600}
.rnr .sub{color:#8d939c;font-size:12px;margin:0 0 10px}
.rnr .card{background:#1a1d23;border:1px solid #2a2e36;border-radius:10px;padding:12px;margin:12px 0}
.rnr .card h3{margin:0 0 8px;font-size:13px}.rnr .card h3 b{color:${ACC};margin-right:6px}
.rnr label{display:block;color:#aab0b8;font-size:11px;margin:8px 0 3px}
.rnr .row{display:flex;gap:8px;align-items:center}.rnr .row>*{flex:1}
.rnr input[type=range]{width:100%;accent-color:${ACC}}.rnr .val{flex:0 0 38px;text-align:right;color:#cfd3d9;font-variant-numeric:tabular-nums}
.rnr select,.rnr input[type=text]{width:100%;background:#0f1114;color:#e8eaee;border:1px solid #2f343d;border-radius:6px;padding:5px 7px;box-sizing:border-box}
.rnr .drop{border:1px dashed #3a404a;border-radius:8px;padding:10px;text-align:center;color:#8d939c;cursor:pointer;font-size:12px;word-break:break-all}
.rnr .drop.ok{border-color:${ACC};color:#e8eaee}.rnr .drop:hover{border-color:${ACC}}
.rnr button{background:${ACC};color:#081016;border:0;border-radius:7px;padding:7px 12px;font-weight:600;cursor:pointer;margin-top:10px}
.rnr button.ghost{background:transparent;color:${ACC};border:1px solid ${ACC}}.rnr button:disabled{opacity:.5;cursor:default}
.rnr .seg{display:flex;border:1px solid #2f343d;border-radius:7px;overflow:hidden}.rnr .seg div{flex:1;text-align:center;padding:5px;cursor:pointer;font-size:12px;color:#aab0b8}
.rnr .seg div.on{background:${ACC};color:#081016;font-weight:600}
.rnr .status{margin-top:8px;font-size:12px;color:#aab0b8;min-height:16px}.rnr .status.err{color:#ff7b7b}
.rnr video{width:100%;border-radius:8px;margin-top:8px;background:#000}
.rnr table{width:100%;border-collapse:collapse;font-size:11.5px;margin-top:8px}.rnr td,.rnr th{padding:4px 3px;border-bottom:1px solid #262a31;vertical-align:top;text-align:left}
.rnr td{color:#e8eaee}.rnr th{color:#8d939c;font-weight:500}.rnr td.p{color:#aab0b8}.rnr tr:hover td{background:#1f232a}
.rnr code{display:block;background:#0f1114;border:1px solid #2a2e36;border-radius:6px;padding:7px;font-size:11px;white-space:pre-wrap;word-break:break-all;color:#cfd3d9;margin-top:6px}
.rnr .hint{color:#7d838c;font-size:11px;margin-top:6px}
`;

function el(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") e.className = v; else if (k.startsWith("on")) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v);
  }
  for (const k of kids) e.append(k instanceof Node ? k : document.createTextNode(String(k)));
  return e;
}

async function upload(file) {
  const fd = new FormData();
  fd.append("image", file, file.name);
  fd.append("overwrite", "true");
  const r = await api.fetchApi("/upload/image", { method: "POST", body: fd });
  if (!r.ok) throw new Error(`Upload failed (${r.status})`);
  const j = await r.json();
  return j.subfolder ? `${j.subfolder}/${j.name}` : j.name;
}

function dropZone(label, accept, onFile) {
  const inp = el("input", { type: "file", accept, style: "display:none" });
  const box = el("div", { class: "drop" }, label);
  const take = async (f) => {
    if (!f) return;
    box.textContent = `Uploading ${f.name}…`;
    try { const name = await upload(f); box.textContent = `✓ ${f.name}`; box.classList.add("ok"); onFile(name); }
    catch (e) { box.textContent = `✗ ${e.message}`; }
  };
  box.addEventListener("click", () => inp.click());
  box.addEventListener("dragover", (e) => { e.preventDefault(); });
  box.addEventListener("drop", (e) => { e.preventDefault(); take(e.dataTransfer.files[0]); });
  inp.addEventListener("change", () => take(inp.files[0]));
  return el("div", {}, box, inp);
}

function slider(label, key, min, max, step, val, state) {
  state[key] = val;
  const v = el("span", { class: "val" }, val);
  const r = el("input", { type: "range", min, max, step, value: val });
  r.addEventListener("input", () => { state[key] = parseFloat(r.value); v.textContent = r.value; });
  return el("div", {}, el("label", {}, label), el("div", { class: "row" }, r, v));
}

function seg(options, state, key) {
  state[key] = options[0][0];
  const wrap = el("div", { class: "seg" });
  for (const [val, text] of options) {
    const d = el("div", {}, text);
    if (val === state[key]) d.classList.add("on");
    d.addEventListener("click", () => { state[key] = val; [...wrap.children].forEach((c) => c.classList.remove("on")); d.classList.add("on"); wrap.dispatchEvent(new Event("change")); });
    wrap.append(d);
  }
  return wrap;
}

// ---- run a prompt and wait for its outputs ----
const waiting = new Map();
api.addEventListener("executed", (ev) => {
  const d = ev.detail; const w = waiting.get(d?.prompt_id);
  if (w) w.outputs[d.node] = d.output;
});
api.addEventListener("execution_success", (ev) => {
  const w = waiting.get(ev.detail?.prompt_id); if (w) { waiting.delete(ev.detail.prompt_id); w.resolve(w.outputs); }
});
api.addEventListener("execution_error", (ev) => {
  const d = ev.detail; const w = waiting.get(d?.prompt_id);
  if (w) { waiting.delete(d.prompt_id); w.reject(new Error(`${d.node_type || "node"}: ${d.exception_message || "error"}`)); }
});
api.addEventListener("execution_interrupted", (ev) => {
  const w = waiting.get(ev.detail?.prompt_id); if (w) { waiting.delete(ev.detail.prompt_id); w.reject(new Error("Stopped.")); }
});

async function queue(prompt) {
  const r = await api.fetchApi("/prompt", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt, client_id: api.clientId }) });
  const j = await r.json();
  if (!r.ok || j.error) {
    const ne = j.node_errors ? Object.values(j.node_errors).map((n) => `${n.class_type}: ${(n.errors || []).map((e) => e.details || e.message).join("; ")}`).join(" | ") : "";
    throw new Error((j.error?.message || "The prompt was refused") + (ne ? ` — ${ne}` : ""));
  }
  return new Promise((resolve, reject) => waiting.set(j.prompt_id, { resolve, reject, outputs: {} }));
}

function mediaUrl(o) {
  const q = new URLSearchParams({ filename: o.filename, subfolder: o.subfolder || "", type: o.type || "output" });
  return api.apiURL(`/view?${q}`);
}

function firstMedia(outputs, node) {
  const o = outputs[node]; if (!o) return null;
  const list = o.images || o.gifs || o.videos || o.animated || [];
  return list.find((x) => x && x.filename) || null;
}

// ---- build the graphs ----
async function template(name) {
  const r = await api.fetchApi(`/reelnode_recast/workflow/${name}`);
  if (!r.ok) throw new Error("Workflow template missing (is the pack installed?)");
  return r.json();
}

function compositeOnly(s) {
  return {
    "1": { class_type: "LoadVideo", inputs: { file: s.subject } },
    "2": { class_type: "GetVideoComponents", inputs: { video: ["1", 0] } },
    "3": { class_type: "LoadVideo", inputs: { file: s.matte } },
    "4": { class_type: "GetVideoComponents", inputs: { video: ["3", 0] } },
    "5": { class_type: "RNAlphaToMask", inputs: { images: ["4", 0], black_point: 0.02, white_point: 0.98, invert: false } },
    ...plateNodes(s),
    "41": { class_type: "RNRecastComposite", inputs: { subject: ["2", 0], matte: ["5", 0], plate: ["40", 0],
      x: s.x, floor: s.floor, height: s.height, feather: s.feather, tone: s.tone, plate_mode: s.plate_mode } },
    "42": { class_type: "CreateVideo", inputs: { images: ["41", 0], fps: ["2", 2], audio: ["2", 1] } },
    "43": { class_type: "SaveVideo", inputs: { video: ["42", 0], filename_prefix: "reelnode_recast/composite", format: "auto", codec: "auto" } },
  };
}

function plateNodes(s) {
  if (s.plateIsVideo) {
    return { "40a": { class_type: "LoadVideo", inputs: { file: s.plate } },
             "40": { class_type: "GetVideoComponents", inputs: { video: ["40a", 0] } } };
  }
  return { "40": { class_type: "LoadImage", inputs: { image: s.plate } } };
}

async function alphaGen(s) {
  const g = await template("alphagen_composite");
  g["1"].inputs.file = s.subject;
  const [w, h] = s.orient === "landscape" ? [832, 480] : [480, 832];
  g["4"].inputs.width = w; g["4"].inputs.height = h;
  g["18"].inputs.width = w; g["18"].inputs.height = h;
  delete g["40"];
  Object.assign(g, plateNodes(s));
  Object.assign(g["41"].inputs, { x: s.x, floor: s.floor, height: s.height, feather: s.feather, tone: s.tone, plate_mode: s.plate_mode });
  return g;
}

// ---- panel ----
function render(root) {
  if (!document.getElementById("rnr-css")) document.head.append(el("style", { id: "rnr-css" }, CSS));
  root.innerHTML = "";
  const s = {};
  const wrap = el("div", { class: "rnr" },
    el("div", { class: "brand" }, "REEL/NODE"),
    el("h2", {}, "Recast & Restage"),
    el("p", { class: "sub" }, "Recast a performance, put it on any plate, read the camera, restage it in Blender."));

  // 1. Recast & Composite
  const status = el("div", { class: "status" });
  const out = el("div");
  const matteBox = el("div", { style: "display:none" }, el("label", {}, "Matte video (white = subject)"),
    dropZone("Drop or click: matte.mp4 (e.g. from a Pose prep)", "video/*", (n) => (s.matte = n)));
  const orientBox = el("div", {}, el("label", {}, "Shape (Alpha Gen size)"), seg([["portrait", "Portrait 480×832"], ["landscape", "Landscape 832×480"]], s, "orient"));
  const mode = seg([["alpha", "Make the matte (LTX Alpha Gen)"], ["matte", "I have a matte"]], s, "mode");
  mode.addEventListener("change", () => { const a = s.mode === "alpha"; matteBox.style.display = a ? "none" : ""; orientBox.style.display = a ? "" : "none"; });
  const run = el("button", {}, "▶ Recast onto plate");
  const toGraph = el("button", { class: "ghost", style: "margin-left:6px" }, "Open as workflow");
  const build = async () => {
    if (!s.subject) throw new Error("Add the subject clip first (your H3 swap render or any clip with one person).");
    if (!s.plate) throw new Error("Add a plate (a still or a video).");
    if (s.mode === "matte" && !s.matte) throw new Error("Add the matte video, or switch to Make the matte.");
    return s.mode === "alpha" ? alphaGen(s) : compositeOnly(s);
  };
  run.addEventListener("click", async () => {
    status.className = "status"; out.innerHTML = ""; run.disabled = true;
    try {
      const g = await build();
      status.textContent = s.mode === "alpha" ? "Running LTX-2.5 Alpha Gen + composite… (about 3–5 min on 16 GB)" : "Compositing…";
      const t0 = Date.now();
      const o = await queue(g);
      const m = firstMedia(o, "43");
      status.textContent = `Done in ${Math.round((Date.now() - t0) / 1000)} s.`;
      if (m) out.append(el("video", { src: mediaUrl(m), controls: "", autoplay: "", loop: "" }));
      const mt = firstMedia(o, "45");
      if (mt) out.append(el("div", { class: "hint" }, "Matte: "), el("video", { src: mediaUrl(mt), controls: "", loop: "", muted: "" }));
    } catch (e) { status.className = "status err"; status.textContent = e.message; }
    run.disabled = false;
  });
  toGraph.addEventListener("click", async () => {
    status.className = "status";
    try {
      const g = await build();
      if (app.loadApiJson) { await app.loadApiJson(g, "reelnode_recast"); status.textContent = "Opened in the graph."; }
      else throw new Error("This ComfyUI can't open API graphs from extensions; load workflows/recast_alphagen_composite_api.json instead.");
    } catch (e) { status.className = "status err"; status.textContent = e.message; }
  });

  wrap.append(el("div", { class: "card" },
    el("h3", {}, el("b", {}, "1"), "Recast & Composite"),
    el("div", { class: "hint" }, "Step 0 (optional): recast the actor with workflows/third_party/h3_character_swap_v1.1.0.json, then use that render here."),
    el("label", {}, "Subject clip"), dropZone("Drop or click: a clip with one person", "video/*", (n) => (s.subject = n)),
    el("label", {}, "Plate (still or video)"), dropZone("Drop or click: background picture or video", "image/*,video/*", (n) => { s.plate = n; s.plateIsVideo = /\.(mp4|mov|webm|mkv|avi)$/i.test(n); }),
    el("label", {}, "Matte"), mode, matteBox, orientBox,
    slider("Across (0 = left, 1 = right)", "x", 0, 1, 0.01, 0.5, s),
    slider("Floor line (where the feet land)", "floor", 0.3, 1.2, 0.01, 0.92, s),
    slider("Height (tallest pose ÷ plate height)", "height", 0.1, 1.5, 0.01, 0.7, s),
    slider("Feather (px)", "feather", 0, 10, 0.1, 1.5, s),
    slider("Colour match", "tone", 0, 1, 0.05, 0.35, s),
    el("label", {}, "Video plate shorter than the subject"), seg([["loop", "Loop"], ["hold", "Hold last"], ["still", "First frame"]], s, "plate_mode"),
    el("div", {}, run, toGraph), status, out));

  // 2. Camera Read
  const cs = {};
  const cstatus = el("div", { class: "status" });
  const table = el("div");
  const subj = el("input", { type: "text", value: "the hero" });
  const read = el("button", {}, "▶ Read the camera");
  read.addEventListener("click", async () => {
    cstatus.className = "status"; table.innerHTML = "";
    if (!cs.file) { cstatus.className = "status err"; cstatus.textContent = "Add a reference clip first."; return; }
    read.disabled = true; cstatus.textContent = "Reading cuts and camera motion… (CPU)";
    try {
      const r = await api.fetchApi("/reelnode_recast/camera_read", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ file: cs.file, subject: subj.value || "{subject}" }) });
      const j = await r.json();
      if (!r.ok || j.error) throw new Error(j.error || `Error ${r.status}`);
      cstatus.textContent = `${j.shots.length} shot(s). Click a row to copy its prompt.`;
      const t = el("table", {}, el("tr", {}, el("th", {}, "#"), el("th", {}, "Time"), el("th", {}, "Move"), el("th", {}, "Prompt line")));
      for (const sh of j.shots) {
        const tr = el("tr", {}, el("td", {}, sh.shot), el("td", {}, `${sh.start}–${sh.end}s`), el("td", {}, sh.label), el("td", { class: "p" }, sh.prompt));
        tr.style.cursor = "pointer";
        tr.addEventListener("click", () => { navigator.clipboard?.writeText(sh.prompt); cstatus.textContent = `Copied shot ${sh.shot}'s prompt.`; });
        t.append(tr);
      }
      table.append(t, el("div", { class: "hint" }, j.note));
    } catch (e) { cstatus.className = "status err"; cstatus.textContent = e.message; }
    read.disabled = false;
  });
  wrap.append(el("div", { class: "card" },
    el("h3", {}, el("b", {}, "2"), "Camera Read"),
    el("label", {}, "Reference clip"), dropZone("Drop or click: any clip or reel", "video/*", (n) => (cs.file = n)),
    el("label", {}, "Subject words for the prompts"), subj, read, cstatus, table));

  // 3. Restage in Blender
  const code = el("code", {}, "…");
  api.fetchApi("/reelnode_recast/examples").then((r) => r.json()).then((j) => {
    const lines = [`blender -b -P "${j.restage_script}" -- shot004 --render`];
    for (const sp of j.specs) lines.push(`blender -b -P "${j.restage_script}" -- --spec "${sp}" --render`);
    code.textContent = lines.join("\n\n");
  }).catch(() => (code.textContent = "blender -b -P blender/restage.py -- shot004 --render"));
  wrap.append(el("div", { class: "card" },
    el("h3", {}, el("b", {}, "3"), "Restage in Blender"),
    el("div", { class: "hint" }, "Rebuilds a camera move as a grey-geometry scene: keyed RN_ClipCam + a walking 1.70 m stand-in. Copy a spec, edit the keys, and swap RN_Subject for your character."),
    code,
    el("div", { class: "hint" }, "39 camera-move cards with prompts: library/camera_moves_cmv.md")));

  wrap.append(el("div", { class: "hint", style: "margin-top:14px" }, "Open source (MIT) · github.com/sonicule/reelnode-recast · #OpenSourceHiggsfield"));
  root.append(wrap);
}

app.registerExtension({
  name: "reelnode.recast",
  async setup() {
    const em = app.extensionManager;
    if (em?.registerSidebarTab) {
      em.registerSidebarTab({ id: "reelnode-recast", icon: "pi pi-video", title: "Recast", tooltip: "ReelNode Recast & Restage", type: "custom", render: (e) => render(e) });
    } else {
      // older frontends: floating button + panel
      const panel = el("div", { style: "position:fixed;top:60px;right:12px;width:380px;height:80vh;z-index:9999;display:none;border-radius:10px;overflow:hidden;box-shadow:0 8px 30px #0008" });
      const btn = el("button", { style: `position:fixed;bottom:16px;right:16px;z-index:9999;background:${ACC};border:0;border-radius:18px;padding:8px 14px;font-weight:600;cursor:pointer` }, "🎬 Recast");
      btn.addEventListener("click", () => { if (panel.style.display === "none") { render(panel); panel.style.display = ""; } else panel.style.display = "none"; });
      document.body.append(panel, btn);
    }
  },
});
