import { modelIdLabel, modelIdBadge } from "./model-identifiers.js";
import { icon } from "./icons.js";
import { mount } from "./viewport.js";
export function download(blob, name) {
  const a = document.createElement("a");
  a.download = name;
  a.href = URL.createObjectURL(blob);
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 60000);
}
export function haptics(read, save) {
  if (typeof navigator.vibrate !== "function" || !navigator.maxTouchPoints)
    return;
  const control = document.createElement("button");
  control.className = "btn";
  control.id = "haptic";
  document.querySelector("#links").before(control);
  let on = read("touch") !== "off";
  const update = () => {
    control.textContent = "Tap vibration · " + (on ? "On" : "Off");
    control.setAttribute("aria-pressed", on);
  };
  update();
  control.onclick = () => {
    on = !on;
    save("touch", on ? "on" : "off");
    update();
  };
  let lastTouch = 0;
  document.addEventListener(
    "pointerup",
    (e) => {
      lastTouch = e.pointerType === "touch" ? performance.now() : 0;
    },
    true,
  );
  document.addEventListener("click", (e) => {
    if (
      !e.isTrusted ||
      !on ||
      !e.target.closest("a[href],button,select,summary,[role=button]")
    )
      return;
    if (
      e.pointerType !== "touch" &&
      !(lastTouch && performance.now() - lastTouch < 500 && e.detail)
    )
      return;
    lastTouch = 0;
    try {
      navigator.vibrate(12);
    } catch {}
  });
}
export function collection(models, page, read, save) {
  let ids = [];
  try {
    ids = JSON.parse(read("favorites") || "[]").filter((id) =>
      models.some((m) => m.id === id),
    );
  } catch {}
  const heart = (m) =>
    `<button class="btn favorite" data-heart="${m.id}" aria-label="Save ${m.name}" aria-pressed="${ids.includes(m.id)}">${icon("heart")}</button>`;
  const list = () => models.filter((m) => ids.includes(m.id));
  const options = (id) =>
    models
      .map(
        (m) =>
          `<option value="${m.id}" ${id === m.id ? "selected" : ""}>${modelIdLabel(m)} · ${m.name}</option>`,
      )
      .join("");
  function compare(id) {
    const left = models.find((m) => m.id === id) || list()[0] || models[0];
    const right =
      list().find((m) => m !== left) || models.find((m) => m !== left);
    page.innerHTML =
      '<h1>Compare models</h1><p>Each preview fits its frame. Sizes are independent.</p><div class="pair"></div>';
    for (const m of [left, right]) {
      const section = document.createElement("section");
      section.className = "panel";
      section.innerHTML = `<select aria-label="Choose model ${m === left ? "A" : "B"}">${options(m.id)}</select><div class="slot"></div>`;
      page.querySelector(".pair").append(section);
      const select = section.querySelector("select");
      select.onchange = () => {
        const a = models.find((v) => v.id === select.value),
          slot = section.querySelector(".slot");
        slot.innerHTML = `<div class="viewer"><div class="stage"></div><div class="bar"><span role="status"></span><div class="row">${["out", "in", "reset", "full"].map((k, i) => `<button aria-label="${["Zoom out", "Zoom in", "Reset", "Fullscreen"][i]}" data-control="${k}">${icon(["minus", "plus", "history", "expand"][i])}</button>`).join("")}</div></div></div><dl><dt>Triangles</dt><dd>${a.triangles.toLocaleString()}</dd><dt>File size</dt><dd>${(a.sizeBytes / 1e6).toFixed(2)} MB</dd><dt>Materials</dt><dd>${a.materialCount}</dd></dl><a class="link" href="#asset/${a.id}">Inspect ${a.name} →</a>`;
        mount(slot.querySelector(".stage"), a, true);
      };
      select.onchange();
    }
  }
  page.addEventListener("click", async (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    const id = b.dataset.heart;
    if (id) {
      ids = ids.includes(id) ? ids.filter((i) => i !== id) : [...ids, id];
      save("favorites", JSON.stringify(ids));
      b.setAttribute("aria-pressed", ids.includes(id));
      if (location.hash === "#saved") saved();
    }
    if (b.id === "bundle") {
      b.disabled = true;
      try {
        const { zipSync, strToU8 } = await import("./vendor/zip.min.js"),
          files = {},
          items = list();
        for (const [i, m] of items.entries()) {
          b.textContent = `Packing ${i + 1} / ${items.length}`;
          const res = await fetch(m.file);
          if (!res.ok) throw Error();
          const bytes = new Uint8Array(await res.arrayBuffer());
          if (bytes.length !== m.sizeBytes) throw Error();
          files[m.id + ".glb"] = bytes;
        }
        files["credits.json"] = strToU8(JSON.stringify(items, null, 2));
        download(
          new Blob([zipSync(files, { level: 0 })], { type: "application/zip" }),
          "AtlasForge.zip",
        );
        b.textContent = "Download ZIP";
      } catch {
        b.textContent = "Retry download";
      } finally {
        b.disabled = false;
      }
    }
  });
  function saved() {
    const items = list();
    page.innerHTML = `<div class="heading"><h1>My collection · ${items.length}</h1><div class="row"><a class="btn" href="#compare">Compare</a><button class="btn primary" id="bundle" ${items.length ? "" : "disabled"}>Download ZIP</button></div></div>${items.length ? "" : '<p>Choose the heart on a model to save it here on this device.</p><a class="link" href="#library">Browse models →</a>'}${items.map((m) => `<div class="savedItem"><a class="link" href="#asset/${m.id}">${m.name} ${modelIdBadge(m)}</a><small>${(m.sizeBytes / 1e6).toFixed(2)} MB</small>${heart(m)}</div>`).join("")}`;
  }
  return { saved, compare, heart };
}
