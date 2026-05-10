// web.app.py/static/app.js

let unsubscribe = null;

document.getElementById("uploadForm").addEventListener("submit", async (e) => {
  e.preventDefault();

  const file = document.getElementById("fileInput").files[0];
  if (!file) return;

  const prefix = document.getElementById("prefix").value;
  let saveMode = document.getElementById("saveMode").value;

  if (prefix === "comparison_runs" && saveMode === "storage") {
    saveMode = "geometry_debug";
  }

  const panelTop = document.getElementById("panelTop").value;
  const tabStrip = document.getElementById("tabStrip").value;
  const panelBottom = document.getElementById("panelBottom").value;

  const formData = new FormData();
  formData.append("file", file);
  formData.append("prefix", prefix);
  formData.append("save_mode", saveMode);
  formData.append("panel_top_threshold", panelTop);
  formData.append("tab_strip_threshold", tabStrip);
  formData.append("panel_bottom_threshold", panelBottom);

  const res = await fetch("http://localhost:5000/run", {
    method: "POST",
    body: formData
  });

  const json = await res.json();
  document.getElementById("result").innerText = JSON.stringify(json, null, 2);

  renderDebugPanels(json);
});

function renderDebugPanels(result) {
  const debug = document.getElementById("debug-section");
  debug.innerHTML = "";

  if (!result.images) return;

  const panels = [
    ["Original", result.images.original],
    ["Content Slice", result.images.content_slice],
    ["Panel Overlay", result.images.panel_overlay],
    ["Tab Strip", result.images.tab_strip],
    ["Tab Overlay", result.images.tab_overlay],
    ["Full Overlay", result.images.full_overlay],
    ["Brightness Heatmap", result.images.brightness_heatmap],
    ["Montage", result.images.E_montage]
  ];

  panels.forEach(([title, url]) => {
    if (!url) return;

    const el = document.createElement("details");
    el.innerHTML = `
      <summary>${title}</summary>
      <img class="debug-img" src="${url}">
    `;
    debug.appendChild(el);
  });
}


async function loadRecentRuns() {
  const res = await fetch("/recent");
  const runs = await res.json();

  const list = runs.map(r => `
    <div style="padding:10px 0; border-bottom:1px solid #eee;">
      <div><b>${r.id}</b></div>
      <div>${new Date(r.timestamp).toLocaleString()}</div>
      <button onclick="viewRun('${r.id}')" style="
        margin-top:6px;
        padding:6px 12px;
        border-radius:6px;
        border:none;
        background:#0078ff;
        color:white;
        cursor:pointer;
      ">View</button>
    </div>
  `).join("");

  document.getElementById("runs-list").innerHTML = list;
}

loadRecentRuns();

function startLiveMode(run_id) {
  if (unsubscribe) unsubscribe();

  unsubscribe = db.collection("vision_runs")
    .doc(run_id)
    .collection("samples")
    .onSnapshot(snapshot => {
      const samples = [];
      snapshot.forEach(doc => samples.push({ id: doc.id, ...doc.data() }));
      renderLiveSamples(run_id, samples);
    });
}

function renderLiveSamples(run_id, samples) {
  const html = samples.map(s => `
    <div class="card" style="width:200px;">
      <span class="label">${s.id}</span>
      ${s.images?.panel ? `<img src="${s.images.panel}">` : ""}
    </div>
  `).join("");

  document.getElementById("run-details").innerHTML = `
    <h2>Live Run: ${run_id}</h2>
    <p>Samples processed: ${samples.length}</p>
    <div class="row">${html}</div>
  `;
}

async function viewRun(run_id) {
  if (unsubscribe) unsubscribe();

  const res = await fetch(`/run/${run_id}`);
  const data = await res.json();

  const samples = data.samples.map(s => `
    <div class="card" style="width:200px;">
      <span class="label">${s.id}</span>
      ${s.images?.panel ? `<img src="${s.images.panel}">` : ""}
      <button onclick="viewSample('${run_id}', '${s.id}')" style="
        margin-top:8px;
        padding:6px 12px;
        border-radius:6px;
        border:none;
        background:#0078ff;
        color:white;
        cursor:pointer;
        width:100%;
      ">Open</button>
    </div>
  `).join("");

  document.getElementById("run-details").innerHTML = `
    <h2>Run: ${run_id}</h2>
    <p><b>Timestamp:</b> ${new Date(data.run.timestamp).toLocaleString()}</p>
    <p><b>Samples:</b> ${data.samples.length}</p>
    <div class="row">${samples}</div>
  `;
}

async function viewSample(run_id, sample_id) {
  const res = await fetch(`/run/${run_id}`);
  const data = await res.json();
  const sample = data.samples.find(s => s.id === sample_id);

  document.getElementById("sample-viewer").innerHTML = `
    <h2>Sample: ${sample_id}</h2>
    <p><b>Screen Type:</b> ${sample.screen_type}</p>
    <p><b>Confidence:</b> ${sample.confidence}</p>

    <div class="row">
      ${sample.images?.panel ? `
        <div class="card">
          <span class="label">Panel</span>
          <img src="${sample.images.panel}">
        </div>` : ""}

      ${sample.images?.tab_row ? `
        <div class="card">
          <span class="label">Tab Row</span>
          <img src="${sample.images.tab_row}">
        </div>` : ""}

      ${sample.images?.content ? `
        <div class="card">
          <span class="label">Content</span>
          <img src="${sample.images.content}">
        </div>` : ""}

      ${sample.images?.overlay ? `
        <div class="card">
          <span class="label">Overlay</span>
          <img src="${sample.images.overlay}">
        </div>` : ""}
    </div>
  `;
}
