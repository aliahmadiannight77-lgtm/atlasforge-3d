import { mount } from "./viewport.js";
import { icon } from "./icons.js";

const looks = {
  graphite: { label: "Graphite", exposure: 1.05, shadow: 0.8 },
  pearl: { label: "Pearl", exposure: 1.15, shadow: 0.65 },
  dusk: { label: "Dusk", exposure: 0.9, shadow: 0.75 },
};
const control = (key, glyph, label) =>
  `<button data-control="${key}" aria-label="${label}" title="${label}">${icon(glyph)}</button>`;

export function showroom(page, models, categories, requested) {
  const nameOf = (id) => categories.find((c) => c.id === id)?.name || id;
  let active = models.find((m) => m.id === requested) || models.find((m) => m.id === "hauler") || models[0];
  let look = "graphite", spin = false, disposed = false, observer;
  if (!active) {
    page.textContent = "The gallery is empty. Add models to the registry first.";
    return () => {};
  }
  page.innerHTML = `
    <div class="showroom">
      <div class="showroom-top">
        <div><div class="sh-kicker"><span></span> ATLASFORGE / VISUAL STUDIO</div><h1>Model showroom</h1><p>Explore the entire collection in one dedicated presentation space.</p></div>
        <div class="sh-top-actions"><a class="btn" href="#library">${icon("box")} Registry</a><a class="btn" href="#studio">${icon("studio")} Sandbox</a></div>
      </div>
      <div class="sh-workspace">
        <aside class="sh-library" aria-label="Model library">
          <div class="sh-panel-head"><span>COLLECTION</span><strong>Choose an asset</strong><small id="sh-total"></small></div>
          <label class="sh-search">${icon("search")}<input type="search" id="sh-query" placeholder="Find a model" aria-label="Find a model"></label>
          <select id="sh-category" aria-label="Filter by collection"><option value="">All collections</option></select>
          <div class="sh-list" id="sh-list"></div>
        </aside>
        <article class="sh-main" aria-label="Model preview">
          <div class="sh-view-header"><div><span class="sh-stage-kicker">VISUAL PREVIEW</span><h2 id="sh-title"></h2></div><div class="sh-index" id="sh-index" aria-live="polite"></div></div>
          <div id="sh-display"></div>
          <div class="sh-foot"><span>${icon("eye")} Static artwork preview</span><span>Drag to orbit · Scroll or pinch to zoom</span></div>
        </article>
        <aside class="sh-controls" aria-label="Presentation controls">
          <div class="sh-panel-head"><span>PRESENTATION</span><strong>Studio settings</strong><small>Display appearance only</small></div>
          <div class="sh-section"><h3>Stage atmosphere</h3><div id="sh-looks">${Object.entries(looks).map(([id, v]) => `<button data-look="${id}" aria-pressed="${id === look}"><span class="sh-swatch" data-swatch="${id}"></span><span>${v.label}</span>${icon("check")}</button>`).join("")}</div></div>
          <div class="sh-section"><h3>Camera</h3><button class="sh-action" id="sh-spin" aria-pressed="false">${icon("play")} Slow orbit</button><p id="sh-render-note">Preparing preview…</p></div>
          <div class="sh-section"><h3>Selected asset</h3><dl><div><dt>Collection</dt><dd id="sh-collection"></dd></div><div><dt>File format</dt><dd>GLB</dd></div><div><dt>Version</dt><dd id="sh-version"></dd></div></dl><a id="sh-details" class="btn" href="#library">${icon("box")} Asset page</a></div>
          <div class="sh-note">${icon("check")} Original model files remain untouched.</div>
        </aside>
      </div>
    </div>`;
  const $ = (q) => page.querySelector(q);
  const list = $("#sh-list");
  for (const c of categories) {
    const o = document.createElement("option"); o.value = c.id; o.textContent = c.name; $("#sh-category").append(o);
  }
  const root = $(".showroom");
  root.dataset.look = look;
  const normalized = (s) => String(s || "").toLowerCase().trim();
  function filter() {
    const q = normalized($("#sh-query").value), category = $("#sh-category").value;
    const filtered = models.filter((m) =>
      (!category || m.category === category) && (!q || normalized(m.name + " " + nameOf(m.category)).includes(q))
    );
    $("#sh-total").textContent = filtered.length + " of " + models.length + " assets";
    list.replaceChildren();
    for (const m of filtered) {
      const row = document.createElement("button");
      row.className = "sh-asset";
      row.dataset.asset = m.id;
      row.setAttribute("aria-pressed", String(m.id === active.id));
      row.innerHTML = `<span class="sh-model-icon">${icon("box")}</span><span class="sh-asset-copy"><strong></strong><small></small></span>${icon("chevron")}`;
      row.querySelector("strong").textContent = m.name;
      row.querySelector("small").textContent = nameOf(m.category);
      row.onclick = () => select(m);
      list.append(row);
    }
    if (!filtered.length) {
      const empty = document.createElement("p"); empty.className = "sh-empty"; empty.textContent = "No matching assets. Try another search."; list.append(empty);
    }
  }
  function applyAppearance() {
    if (disposed) return;
    const mv = $("#sh-display model-viewer");
    const sw = $("#sh-spin");
    root.dataset.look = look;
    sw.disabled = !mv;
    sw.setAttribute("aria-pressed", String(spin && !!mv));
    $("#sh-render-note").textContent = mv ? "Smooth visual orbit, paused by default." : "Software preview supports manual orbit and zoom.";
    if (mv) {
      const v = looks[look];
      mv.setAttribute("exposure", String(v.exposure));
      mv.setAttribute("shadow-intensity", String(v.shadow));
      mv.toggleAttribute("auto-rotate", spin);
      mv.setAttribute("rotation-per-second", "9deg");
      mv.setAttribute("auto-rotate-delay", "2000");
    }
  }
  function select(m) {
    if (disposed) return;
    active = m;
    spin = false;
    observer?.disconnect();
    $("#sh-title").textContent = m.name;
    $("#sh-index").textContent = String(models.indexOf(m) + 1).padStart(2, "0") + " / " + String(models.length).padStart(2,"0");
    $("#sh-collection").textContent = nameOf(m.category);
    $("#sh-version").textContent = m.version || "Original";
    $("#sh-details").href = "#asset/" + encodeURIComponent(m.id);
    filter();
    const selectedRow = [...list.children].find((row) => row.dataset.asset === m.id);
    if (selectedRow) list.scrollTop = Math.max(0, selectedRow.offsetTop - (list.clientHeight - selectedRow.offsetHeight) / 2);
    const host = $("#sh-display");
    host.innerHTML = `<section class="viewer sh-viewer"><div class="stage sh-stage" aria-label="Visual model preview"></div><div class="bar sh-bar"><span role="status">Preparing artwork…</span><div class="row">${control("out","minus","Zoom out")}${control("in","plus","Zoom in")}${control("reset","history","Reset view")}${control("full","expand","Fullscreen")}</div></div></section>`;
    const stage = host.querySelector(".stage");
    observer = new MutationObserver(applyAppearance);
    observer.observe(stage, {childList:true});
    mount(stage, m, true);
    applyAppearance();
    if (location.hash.startsWith("#showroom")) history.replaceState(history.state, "", "#showroom/" + encodeURIComponent(m.id));
  }
  $("#sh-query").oninput = filter;
  $("#sh-category").onchange = filter;
  root.querySelectorAll("[data-look]").forEach((b) => {
    b.onclick = () => {
      look = b.dataset.look;
      root.querySelectorAll("[data-look]").forEach((v) => v.setAttribute("aria-pressed", String(v === b)));
      applyAppearance();
    };
  });
  $("#sh-spin").onclick = () => { spin = !spin; applyAppearance(); };
  select(active);
  return () => {
    disposed = true;
    observer?.disconnect();
    const viewer = $("#sh-display");
    if (viewer) viewer.replaceChildren();
  };
}
