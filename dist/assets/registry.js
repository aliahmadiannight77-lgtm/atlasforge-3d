import { numericQuery, modelIdLabel, modelIdBadge } from "./model-identifiers.js";
import { domains, parentOf, options } from "./domains.js";
import { installPickers } from "./picker.js";
installPickers();
import { haptics, collection } from "./collection.js";
import { icon } from "./icons.js";
import { mount } from "./viewport.js";
import { docs, install, example, highlight } from "./guide.js";
const $ = (q) => document.querySelector(q),
  all = (q) => document.querySelectorAll(q),
  page = $("#page");
const read = (k) => {
  try {
    return localStorage.getItem("atlas-" + k);
  } catch {}
};
const save = (k, v) => {
  try {
    localStorage.setItem("atlas-" + k, v);
  } catch {}
};
const button = (key, label, attr = "") =>
  `<button title="${label}" aria-label="${label}" ${attr}>${icon(key)}</button>`;
all("[data-i]").forEach((e) => (e.innerHTML = icon(e.dataset.i)));
let theme = read("theme") || "system",
  layout = read("layout") || "grid",
  manager = "npm",
  sort = "recent";
const modes = { system: "monitor", light: "sun", dark: "moon" };
function appearance() {
  document.documentElement.dataset.theme = theme;
  $("#theme").innerHTML = Object.entries(modes)
    .map(([k, v]) =>
      button(
        v,
        k + " theme",
        `data-theme="${k}" aria-pressed="${theme === k}"`,
      ),
    )
    .join("");
}
appearance();
haptics(read, save);
const phone = matchMedia("(max-width:640px)");
function moveTheme() {
  if (phone.matches) $("#links").before($("#theme"));
  else $("header").append($("#theme"));
}
phone.onchange = moveTheme;
moveTheme();
const small = matchMedia("(max-width: 960px)");
let collapsed = read("collapsed") === "true";
function drawer(open = false) {
  document.body.classList.toggle(
    "collapsed",
    !small.matches &&
      collapsed &&
      !document.body.classList.contains("inStudio"),
  );
  document.body.classList.toggle("drawer", open);
  $("#shade").hidden = !open;
  $("#sidebar").inert = small.matches
    ? !open
    : document.body.classList.contains("inStudio")
      ? !document.body.classList.contains("studioNav")
      : collapsed;
  $("header").inert = $("main").inert = open;
  $("#menu").setAttribute("aria-expanded", !$("#sidebar").inert);
  if (open) $("#close").focus();
}
drawer();
small.onchange = () => {
  document.body.classList.remove("studioNav");
  drawer();
};
$("#menu").onclick = () => {
  if (!small.matches) {
    if (document.body.classList.contains("inStudio")) {
      document.body.classList.toggle("studioNav");
      drawer();
      return;
    }
    collapsed = !collapsed;
    save("collapsed", collapsed);
  }
  drawer(small.matches);
};
$("#close").onclick = $("#shade").onclick = () => {
  drawer();
  $("#menu").focus();
};
const types = {
  soldiers: "person",
  "airfield-structures": "hangar",
  "field-medicine": "medical",
  "rail-logistics": "rail",
  "engineering-vehicles": "crane",
  "mobile-radar": "radar",
  "patrol-vessels": "ship",
  submarines: "sub",
  airlift: "plane",
  "uncrewed-aircraft": "drone",
  helicopters: "rotor",
  aircraft: "plane",
  naval: "ship",
  frigates: "ship",
  destroyers: "ship",
  cruisers: "ship",
  "drone-carriers": "ship",
  "support-ships": "ship",
  "commercial-ships": "ship",
  armor: "shield",
  vehicles: "truck",
  "civilian-vehicles": "car",
  facilities: "building",
  "launch-props": "layers",
  "display-props": "rocket",
};
let catalog;
try {
  const res = await fetch("catalog.json");
  if (!res.ok) throw Error();
  catalog = await res.json();
} catch {
  page.innerHTML =
    '<p>Catalog unavailable. Check your connection.</p><button class="btn">Try again</button>';
  page.querySelector("button").onclick = () => location.reload();
}
if (catalog) boot(catalog);
function boot({ version, models, categories }) {
  page.removeAttribute("role");
  const store = collection(models, page, read, save);
  let releaseStudio,
    variants,
    visit = 0;
  const count = (c) => models.filter((m) => m.category === c).length;
  const mb = (m) => (m.sizeBytes / 1e6).toFixed(2) + " MB";
  const group = (id) => categories.find((c) => c.id === id);
  const address = (m) => "asset/" + m.id;
  const library = ["library", "All models", "box", models.length];
  const general = [
    ["home", "Overview", "home"],
    ["saved", "My collection", "heart"],
    ["compare", "Compare", "compare"],
    library,
  ];
  const workspace = [["studio", "Open world", "studio"]];
  const groups = categories.map((c) => [
    "models/" + c.id,
    c.name,
    types[c.id],
    count(c.id),
  ]);
  const dev = [
    ["docs", "Installation", "terminal"],
    ["api", "API reference", "code"],
    ["changelog", "Changelog", "history", "v" + version],
  ];
  const families = domains.map((d) => [
    d.path,
    d.name,
    d.icon,
    d.ids.reduce((a, id) => a + count(id), 0),
  ]);
  const items = [...general, ...workspace, ...families, ...groups, ...dev];
  const familyNav = () =>
    domains
      .map(
        (d, i) =>
          `<details data-domain="${d.id}"><summary>${icon(d.icon)}${d.name}<small>${families[i][3]}</small>${icon("chevron")}</summary><div>${nav([[d.path, "All " + d.name, d.icon], ...d.ids.map((id) => groups.find((g) => g[0] === "models/" + id))])}</div></details>`,
      )
      .join("");
  const tabs = (rows) =>
    `<nav class="domainTabs" aria-label="Browse collections">${rows.map(([path, name, key, num]) => `<a href="#${path}" ${current === path ? 'aria-current="page"' : ""}>${icon(key)}${name}<span>${num}</span></a>`).join("")}</nav>`;
  let family;
  const nav = (rows) =>
    rows
      .map(
        ([path, name, key, num]) =>
          `<a href="#${path}">${icon(key)}${name}${num != null ? `<small>${num}</small>` : ""}</a>`,
      )
      .join("");
  $("#links").innerHTML =
    `<h3>Registry</h3>${nav(general)}<h3>Simulation</h3>${nav(workspace)}<h3>Collections</h3>${familyNav()}<h3>Developers</h3>${nav(dev)}<a href="fx/">${icon("download")}Visual effects<small>NEW</small></a>`;
  $("#foot").innerHTML =
    `<a href="catalog.json" download>${icon("download")}Catalog JSON</a><div class="row"><b class="dot"></b>${models.length} models · ${categories.length} collections</div>`;
  $("#inventory").textContent =
    models.length + " models  /  " + categories.length + " collections";
  $("#version").innerHTML =
    `<b class="dot"></b> SDK v${version} ${icon("chevron")}`;
  const palette = [
    ...models.map((m) => [
      address(m),
      m.name,
      types[m.category],
      m.id + " " + m.description + " " + m.category,
      m.numericId,
    ]),
    ...items,
  ];
  const normalize = (s) => s.toLowerCase().replace(/[\s_-]/g, "");
  const matches = (value, q) =>
    q
      .trim()
      .toLowerCase()
      .split(/\s+/)
      .every((w) => normalize(value).includes(normalize(w)));
  let idx, rows;
  const dialog = $("dialog"),
    input = $("#query");
  function select(n) {
    idx = (n + rows.length) % rows.length;
    all("#results a").forEach((a, i) =>
      a.setAttribute("aria-selected", i === idx),
    );
    const a = $("#results [aria-selected=true]");
    if (a) {
      input.setAttribute("aria-activedescendant", a.id);
      a.scrollIntoView({ block: "nearest" });
    } else input.removeAttribute("aria-activedescendant");
  }
  input.oninput = () => {
    const n = numericQuery(input.value);
    rows = palette.filter((r) => n === null ? matches(r.join(" "), input.value) : r[0].startsWith("asset/") && r[4] === n);
    $("#results").innerHTML =
      rows
        .map(
          ([path, title, key, extra, number], i) =>
            `<a id="r${i}" role="option" tabindex="-1" href="#${path}">${icon(key)}${title} <small>${path.startsWith("asset/") ? "ID #" + number : path.startsWith("models/") ? "Collection" : "Page"}</small></a>`,
        )
        .join("") || "<p>No matches. Try another name.</p>";
    select(0);
  };
  $("#search").onclick = () => {
    drawer();
    dialog.showModal();
    input.value = "";
    input.oninput();
    input.focus();
  };
  $("#esc").onclick = () => dialog.close();
  if (/Mac/.test(navigator.platform)) $("kbd").textContent = "⌘ K";
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      $("#search").click();
    }
    if (e.key === "Escape" && dialog.open) {
      e.preventDefault();
      dialog.close();
      return;
    }
    if (e.key === "Escape" && !$("#shade").hidden) $("#close").click();
    if (e.target !== input) return;
    if (["ArrowDown", "ArrowUp"].includes(e.key)) {
      e.preventDefault();
      select(idx + (e.key === "ArrowDown" ? 1 : -1));
    }
    if (e.key === "Enter" && !e.isComposing) {
      // Closing the dialog restores focus to the trigger before the default click.
      e.preventDefault();
      $("#results [aria-selected=true]")?.click();
    }
  });
  let observer,
    category,
    query = "",
    current;
  function cards() {
    observer?.disconnect();
    const n = numericQuery(query);
    let list = models.filter(
      (m) =>
        (!family || family.ids.includes(m.category)) &&
        (!category || m.category === category) &&
        (n !== null ? m.numericId === n : matches(
          [
            m.name,
            m.description,
            m.id,
            modelIdLabel(m),
            m.category,
            group(m.category).name,
            parentOf(m.category)?.name,
            m.license,
            "GLB",
          ].join(" "),
          query,
        )),
    );
    if (current === "home")
      list = [
        "launch-props",
        "mobile-radar",
        "naval",
        "aircraft",
        "armor",
        ...domains
          .flatMap((d) => d.ids)
          .filter(
            (id) =>
              ![
                "launch-props",
                "mobile-radar",
                "naval",
                "aircraft",
                "armor",
              ].includes(id),
          ),
      ]
        .map(
          (id) =>
            list.find((m) => m.category === id && m.motion) ||
            list.find((m) => m.category === id),
        )
        .filter(Boolean);
    if (current !== "home") {
      if (sort === "name") list.sort((a, b) => a.name.localeCompare(b.name));
      else if (sort === "size") list.sort((a, b) => a.sizeBytes - b.sizeBytes);
      else list.reverse();
    }
    if ($("#total")) $("#total").textContent = list.length;
    const grid = $("#cards");
    grid.className = layout;
    grid.innerHTML =
      list
        .map(
          (
            m,
          ) => `<article><a class="preview" href="#${address(m)}" data-id="${m.id}" aria-label="Inspect ${m.name}"><div class="stage" inert></div><span class="tag">${icon(types[m.category])}${group(m.category).name}</span>${m.motion || m.fleet ? '<span class="animatedMark">' + icon("play") + " Motion</span>" : ""}${icon("expand")}</a>
 <div class="caption"><div><a href="#${address(m)}">${m.name}</a>${modelIdBadge(m)}${current === "home" ? `<small><a class="link" href="#models/${m.category}">See collection · ${count(m.category)}</a></small>` : `<small>GLB <em>·</em> ${mb(m)} <em>·</em> ${m.license}</small>`}</div>${store.heart(m)}<a class="btn" download href="${m.file}" aria-label="Download ${m.name}">${icon("download")}</a></div></article>`,
        )
        .join("") ||
      `<div class="empty"><h2>${query ? "No matching models" : "No releases in this collection"}</h2><button class="btn" id="clear">Show all models</button></div>`;
    if ($("#clear"))
      $("#clear").onclick = () => {
        query = "";
        location.hash = "library";
        if (current === "library") route();
      };
    observer = new IntersectionObserver(
      (entries) =>
        entries.forEach((e) => {
          if (!e.isIntersecting) {
            const stage = e.target.firstElementChild;
            if (stage.hasChildNodes())
              stage.replaceWith(stage.cloneNode(false));
            return;
          }
          if (e.target.firstElementChild.hasChildNodes()) return;
          mount(
            e.target.firstElementChild,
            models.find((m) => m.id === e.target.dataset.id),
            false,
          );
        }),
      { rootMargin: "120px" },
    );
    all(".preview").forEach((a) => observer.observe(a));
  }

  function detail(source, mode = "original") {
    const m = { ...source, ...variants?.[source.id]?.[mode] };
    const facts = {
      "Model ID": modelIdLabel(source),
      Format: "GLB / glTF 2.0",
      Size: mb(m),
      Triangles: m.triangles.toLocaleString("en-US"),
      Meshes: m.meshCount,
      Materials: m.materialCount,
      Textures: m.textureCount,
      ...(m.visualDimensionsUnits
        ? {
            "Art length (units)": m.visualDimensionsUnits.length,
            "Art width (units)": m.visualDimensionsUnits.width,
            "Art height (units)": m.visualDimensionsUnits.height,
            ...(m.visualDimensionsUnits.carrierRatio != null ? { "Scale relative to carrier": m.visualDimensionsUnits.carrierRatio + "%" } : {}),
          }
        : {}),
      ...(m.visualDimensionsMeters
        ? m.visualDimensionsMeters.width != null
          ? {
              "Art width (approx.)": m.visualDimensionsMeters.width + " m",
              "Art depth (approx.)": m.visualDimensionsMeters.depth + " m",
              "Art height (approx.)": m.visualDimensionsMeters.height + " m",
            }
          : {
              "Art length (approx.)": m.visualDimensionsMeters.length + " m",
              "Art width (approx.)": m.visualDimensionsMeters.span + " m",
              "Art height (approx.)": m.visualDimensionsMeters.height + " m",
            }
        : {}),
      "UV mapped":
        m.uvCoverage === "partial" ? "Partial" : m.uvMapped ? "Yes" : "No",
    };
    page.innerHTML = `<div class="heading"><h1>${m.name} ${modelIdBadge(source)}</h1><a class="btn primary" href="${m.file}" download>${icon("download")} Download GLB</a></div>
 <div class="actionShelf"><select aria-label="Mesh quality" id="quality"><option value="original">Original</option><option value="detail">Detailed</option><option value="lite">Lightweight</option></select>${store.heart(m)}${m.animationPage ? (m.animationPage ? `<a class="btn" href="${m.animationPage}">${icon("play")} Motion library</a><a class="btn" href="${m.animationFile}" download>${icon("download")} Animated GLB</a>` : "") : m.staticExhibit || m.category === "soldiers" ? "" : `<a class="btn" href="#studio/${m.id}">${icon("studio")} Test in world</a>`}<a class="btn" href="#compare/${m.id}">Compare</a><button class="btn" id="ar" hidden>View in AR</button><span role="status" id="qualityMsg"></span></div>
 <div class="inspect"><section class="viewer"><div class="stage"></div>${m.category === "naval" ? '<div id="angles" hidden><button class="btn" id="deck">Flight deck</button><button class="btn" id="stern">Propellers</button><button class="btn" id="runway" aria-pressed="false">Dusk</button></div>' : ""}<div class="bar"><span role="status">Loading…</span><div class="row">
 ${button("minus", "Zoom out", 'data-control="out"')}${button("plus", "Zoom in", 'data-control="in"')}${button("history", "Reset view", 'data-control="reset"')}${button("expand", "Fullscreen", 'data-control="full"')}</div></div></section>
 <div class="panel"><div class="heading"><h2>Asset details</h2><small>Preview v${m.version}</small></div><p>${m.description}</p><dl>${Object.entries(
   facts,
 )
   .map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`)
   .join("")}</dl>
 <a class="link" href="${m.licenseUrl}">${m.license} ↗</a><p>${m.attribution}</p>
 <div class="heading"><b>SHA-256</b>${button("copy", "Copy checksum", 'data-copy="hash"')}</div><code id="hash">${m.sha256}</code></div></div>${install(version)}${example(m)}`;
    const quality = $("#quality");
    if (m.id === "f35-visual")
      quality.querySelector('[value="detail"]').remove();
    if (m.staticExhibit) {
      quality
        .querySelectorAll("option:not([value=original])")
        .forEach((option) => option.remove());
      quality.disabled = true;
    }
    quality.value = mode;
    quality.onchange = async () => {
      const next = quality.value;
      quality.disabled = true;
      try {
        variants ??= await (await fetch("variants/index.json")).json();
        if (next !== "original" && !variants[source.id]?.[next]) throw Error();
        if (!quality.isConnected) return;
        detail(source, next);
        setManager(manager);
        all("pre[data-language]").forEach(highlight);
        $("#quality").focus({ preventScroll: true });
      } catch {
        if (m.staticExhibit) {
          quality
            .querySelectorAll("option:not([value=original])")
            .forEach((option) => option.remove());
          quality.disabled = true;
        }
        quality.value = mode;
        quality.disabled = false;
        quality.parentElement.querySelector("#qualityMsg").textContent =
          "Quality unavailable. Try again.";
      }
    };
    mount($(".stage"), m, true, $("#ar"));
  }
  function route() {
    const ticket = ++visit;
    releaseStudio?.();
    releaseStudio = null;
    observer?.disconnect();
    current = location.hash.slice(1) || "home";
    const [kind, requested] = current.split("/");
    if (kind === "studio" || kind === "compare") current = kind;
    document.body.classList.toggle("inStudio", current === "studio");
    document.body.classList.remove("studioNav");
    drawer();
    const m = models.find((m) => address(m) === current || (kind === "asset" && numericQuery(requested) === m.numericId)),
      info = items.find((i) => i[0] === current);
    category = current.startsWith("models/")
      ? group(current.slice(7))?.id
      : null;
    family = domains.find((d) => d.path === current);
    const active = family || parentOf(m?.category || category);
    for (const el of all("#links details"))
      el.open = el.dataset.domain === active?.id;
    const home = current === "home",
      lib = current === "library" || category || family,
      title = m?.name || info?.[1] || "Page unavailable";
    $("#hero").hidden = !home;
    document.title = title + " · AtlasForge 3D";
    $("#crumb").innerHTML =
      `<a href="#home">Registry</a>${icon("chevron")}${active && !family ? `<a href="#${active.path}">${active.name}</a>${icon("chevron")}` : ""}${m ? `<a href="#models/${m.category}">${group(m.category).name}</a>${icon("chevron")}` : ""}<strong>${title}</strong>`;
    all("#links a").forEach((a) => {
      if (a.hash.slice(1) === (m ? "models/" + m.category : current))
        a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
    if (home || lib) {
      if (home) query = "";
      const chips = active
        ? [
            families[domains.indexOf(active)],
            ...active.ids.map((id) =>
              groups.find((g) => g[0] === "models/" + id),
            ),
          ]
        : families;
      page.innerHTML = `${home ? tabs(chips) : ""}<div class="heading"><${home ? "h2" : "h1"}>${home ? "Featured collections" : title} <span id="total" aria-live="polite"></span></${home ? "h2" : "h1"}>
 ${home ? `<a class="link" href="#library">View all ${icon("arrow")}</a>` : category === "airlift" ? `<a class="btn" href="airlift/">Scale comparison</a>` : ""}</div>
 ${
   lib
     ? `${tabs(chips)}<div class="filters"><label>${icon("search")}<input type="search" id="find" aria-label="Search models" placeholder="Search name or ID…"></label><select id="category" aria-label="Collection"><option value="library">All models</option>${options(categories, "models/")}</select>
 <select id="sort" aria-label="Sort models"><option value="recent">Newest first</option><option value="name">Name A–Z</option><option value="size">Smallest first</option></select><div class="switch">${["grid", "list"].map((k) => button(k, k + " view", `data-layout="${k}" aria-pressed="${layout === k}"`)).join("")}</div></div>`
     : ""
 }
 <div id="cards"></div>${home ? install(version) : ""}`;
      if (lib) {
        $("#find").value = query;
        $("#find").oninput = (e) => {
          query = e.target.value;
          cards();
        };
        $("#category").value = current;
        $("#category").onchange = (e) => (location.hash = e.target.value);
        $("#sort").value = sort;
        $("#sort").onchange = (e) => {
          sort = e.target.value;
          cards();
        };
      }
      cards();
    } else if (current === "saved") store.saved();
    else if (current === "compare") store.compare(requested);
    else if (current === "studio") {
      page.innerHTML = '<p role="status">Opening Sandbox…</p>';
      import("./studio.js")
        .then(({ studio }) => {
          if (ticket === visit)
            releaseStudio = studio(
              page,
              models,
              requested,
              read,
              save,
              categories,
            );
        })
        .catch((err) => {
          console.error(err);
          if (ticket === visit)
            page.innerHTML =
              '<p>Sandbox requires WebGL 2. Try a supported browser or <a class="link" href="#library">browse models</a>.</p>';
        });
    } else if (m) detail(m);
    else
      page.innerHTML = info
        ? docs(current, version, models)
        : '<h1>Page unavailable</h1><a class="link" href="#home">Return to overview</a>';
    if ($("#command")) setManager(manager);
    all("pre[data-language]").forEach(highlight);
    scrollTo(0, 0);
    $("main").focus({ preventScroll: true });
  }
  function setManager(k) {
    manager = k;
    const prefix = k === "npm" ? "npm install" : k + " add";
    all("[data-manager]").forEach((b) =>
      b.setAttribute("aria-pressed", k === b.dataset.manager),
    );
    $("#command").textContent =
      prefix +
      " https://atlasforge-3d.codebox-lab.workers.dev/downloads/atlasforge-3d-" +
      version +
      ".tgz";
    if ($("#local"))
      $("#local").textContent = prefix + " ./atlasforge-3d-" + version + ".tgz";
    all('pre[data-language="shell"]').forEach(highlight);
  }
  let timer;
  document.addEventListener("click", async (e) => {
    const a = e.target.closest("a");
    if (a?.getAttribute("href")?.startsWith("#")) {
      if (dialog.open) dialog.close();
      if (!a.hash.startsWith("#models/") || a.closest("#links")) query = "";
      if (a.hash === "#content") {
        e.preventDefault();
        $("main").focus();
        return;
      }
      if (a.hash === location.hash) route();
    }
    const b = e.target.closest("button");
    if (!b) return;
    const d = b.dataset;
    if (d.theme) {
      theme = d.theme;
      save("theme", theme);
      appearance();
      $("#theme [aria-pressed=true]").focus();
    }
    if (d.manager) setManager(d.manager);
    if (d.layout) {
      layout = d.layout;
      save("layout", layout);
      $("#cards").className = layout;
      all("[data-layout]").forEach((t) =>
        t.setAttribute("aria-pressed", t === b),
      );
    }
    if (d.copy) {
      const node = document.getElementById(d.copy);
      try {
        await navigator.clipboard.writeText(node.textContent);
        $("#toast").textContent = "Copied to clipboard";
      } catch {
        getSelection().selectAllChildren(node);
        $("#toast").textContent = "Text selected — use Copy";
      }
      $("#toast").hidden = false;
      clearTimeout(timer);
      timer = setTimeout(() => ($("#toast").hidden = true), 2000);
    }
  });
  window.addEventListener("hashchange", route);
  route();
}
