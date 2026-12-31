import { arcade, attachment } from "./arcade.js";
import { createWorld, mapPanel } from "./world.js";
import { advance, driver } from "./tracked.js";
import * as T from "./vendor/studio.min.js";
import { environment, times } from "./environment.js";
import { icon } from "./icons.js";
import { download } from "./collection.js";
const carrier = "atlas-ocean-gallery";
const options = (items) => items.map((x) => `<option>${x}</option>`).join("");
const range = (key, label, min, max, step) =>
  `<label>${label}<input type="range" id="${key}" min="${min}" max="${max}" step="${step}"><output></output></label>`;
const button = (id, key, title) =>
  `<button id="${id}" title="${title}" aria-label="${title}">${icon(key)}</button>`;
const modes = ["Ocean", "Apron", "Desert", "World", "Cutout"],
  weather = ["Clear", "Rain", "Fog", "Storm"];
const presets = {
  "Coastal playground": [
    [carrier, 1, -2.62, -58, 0, -12],
    ["reef", 0.85, 0.2, -31, 0, 20],
    ["f35-visual", 1.24, -2.6, -21, 14, 9],
    ["vector", 1.55, 0, 9, 0, -29],
    ["f22", 0.83, -0.2, 36, 0, -18],
    ["osprey", 0.84, -0.72, 12, 0, 13],
    ["mule", 0.47, 0.5, 20, 0, -3],
    ["arden", 0.65, 0.3, 64, 0, 28],
    ["haven", 0.79, 0.1, 10, 0, 39],
  ],
  "Carrier group": [
    [carrier, 1, -2.14, 0, 0, 0],
    ["f35-visual", 0.88, -2.14, 6, 8, 3],
    ["reef", 0.78, -0.95, -17, 0, 15],
  ],
  "Air station": [
    ["vector", 1.55, -0.3, -3, 0, -4],
    ["osprey", 1.08, -0.67, 7, 0, 7],
    ["mule", 0.58, -0.26, -7, 0, 9],
  ],
  "Freight yard": [
    ["hauler", 1.85, 0.18, -1, 0, -6],
    ["forge", 0.85, -0.7, 4, 0, 5],
    ["mule", 0.66, -0.36, -7, 0, 6],
  ],
};
function dispose(obj) {
  const resources = new Set();
  obj.traverse((n) => {
    if (n.geometry) resources.add(n.geometry);
    if (n.material) {
      resources.add(n.material);
      for (const v of Object.values(n.material))
        if (v?.isTexture) resources.add(v);
    }
  });
  for (const a of resources) a.dispose();
}
function camo() {
  const c = document.createElement("canvas");
  c.width = c.height = 256;
  const ctx = c.getContext("2d");
  ctx.fillStyle = "#afb295";
  ctx.fillRect(0, 0, 256, 256);
  let seed = 7;
  const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 61; i++) {
    const x = rand() * 256,
      y = rand() * 256,
      r = rand() * 30 + 7;
    ctx.fillStyle = ["#505542", "#858964", "#393e38", "#9a906d"][i % 4];
    for (const a of [-256, 0, 256])
      for (const b of [-256, 0, 256]) {
        ctx.beginPath();
        ctx.ellipse(x + a, y + b, 1.28 * r, 0.67 * r, i * 0.79, 0, Math.PI * 2);
        ctx.fill();
      }
  }
  const tex = new T.CanvasTexture(c);
  tex.wrapS = tex.wrapT = T.RepeatWrapping;
  tex.colorSpace = T.SRGBColorSpace;
  return tex;
}
export function studio(page, models, requested, read, save) {
  const byId = (id) => models.find((m) => m.id === id);
  const one = byId(requested);
  const surfaceFor = (model) =>
    model.tracked
      ? "Desert"
      : ["naval", "submarines", "patrol-vessels"].includes(model.category)
        ? "Ocean"
        : "Apron";
  page.innerHTML = `<div class="workline"><div class="studioHeading"><h1>${requested === "world" ? "World builder" : one?.tracked ? "Tank simulator" : "3D Sandbox"}</h1>
 <a class="link" id="exitStudio" href="${one ? "#asset/" + one.id : "#library"}">${icon("chevron")}${one ? "Back to model" : "Back to library"}</a></div><div class="row">
 <button class="btn" id="keep">Save</button><button class="btn" id="restore">Restore</button>
 <select aria-label="PNG dimensions" id="qualityOut"><option value="1920">HD</option><option value="3840">4K</option></select>
 <button class="btn primary" id="capture">${icon("download")} PNG</button></div></div>
 <div class="work"><div id="world">
 <div class="tools">${button("studioPlay", "pause", "Pause animation")}${button("homeView", "history", "Reset camera")}${button("expandView", "expand", "Expand view")}</div>
 <div id="drive" hidden>${[
   ["a", "Turn left", "←"],
   ["w", "Forward", "↑"],
   ["s", "Reverse", "↓"],
   ["d", "Turn right", "→"],
   ["q", "Turret left", "↶"],
   ["e", "Turret right", "↷"],
   ["f", "Fire arcade shell", "Fire"],
 ]
   .map(
     ([k, title, glyph]) =>
       `<button data-drive="${k}" aria-label="${title}" title="${title} · ${k.toUpperCase()}">${glyph}</button>`,
   )
   .join("")}</div>
 <div id="hud" role="status">Building scene…</div></div>
 <div class="inspector">
 <div class="tabs">${["Scene", "Object", "Map", "Library"].map((s) => `<button data-tab="${s}">${s === "Library" ? "+ Add" : s}</button>`).join("")}</div>
 <section data-pane="Scene"><label>Preset<select id="preset">${options(Object.keys(presets))}<option>Empty scene</option><option hidden>Custom</option></select></label>
 <h3>Environment</h3>
 <label>Surface<select id="surface">${options(modes)}</select></label>
 <label>Light<select id="time">${options(times)}</select></label>
 <label>Weather<select id="weather">${options(weather)}</select></label>
 <label>Rendering<select id="renderMode"><option>Balanced</option><option>Performance</option><option>High</option></select></label>
 <label>Playback<select id="rate"><option value=".25">0.25×</option><option value=".5">0.5×</option><option value="1" selected>1×</option><option value="1.5">1.5×</option><option value="2">2×</option></select></label>
 <h3>Objects <span id="count"></span></h3><div id="objects"></div>
 <button class="btn wide" id="more">${icon("plus")} Add model</button>
 </section>
 <section data-pane="Object"><div id="inspected"><b id="title"></b>
 <div id="tankPanel" hidden>
 <h3>Driving</h3><label>Tank<select id="vehicle">${models
   .filter((m) => m.tracked)
   .map((m) => `<option value="${m.id}">${m.name}</option>`)
   .join("")}</select></label>
 <label>Camera<select id="tracking">${options(["Follow", "Free"])}</select></label>
 ${range("turretAngle", "Turret", -180, 180, 1)}
 <p class="help" id="driveHelp">Drive W / S · Steer A / D · Rotate turret Q / E · Fire F. Arcade effects only.</p></div>
 <h3>Transform</h3>${range("x", "X", -186, 186, 0.1)}${range("z", "Z", -186, 186, 0.1)}${range("y", "Height", -6, 100, 0.1)}${range("yaw", "Turn", -180, 180, 1)}${range("scale", "Size", 0.1, 3, 0.01)}
 <h3>Finish</h3><label>Paint<input id="paint" type="color"></label>
 <label>Pattern<select id="finish">${options(["Original", "Solid", "Camo"])}</select></label>
 <label>Motion<select id="anim"></select></label>
 <h3>Marking</h3>
 <label>Symbol<select id="symbol">${options(["Number", "Checkered", "Signal flag"])}</select></label>
 <label>Digits<input id="number" type="text" maxlength="3" size="4" inputmode="numeric" value="07"></label>
 <div class="row"><button class="btn" id="stamp">Place marking</button><button class="btn" id="erase">Clear</button></div>
 <div class="row"><button class="btn" id="clone">Duplicate</button><button id="remove" class="btn">Delete</button></div></div>
 <p id="nothing">Add or select a model first.</p></section>
 ${mapPanel}<section data-pane="Library"><label>Group<select id="groupFilter"><option value="">All models</option>${[...new Set(models.map((m) => m.category))].map((k) => '<option value="' + k + '">' + k.replaceAll("-", " ") + "</option>").join("")}</select></label><label><input type="search" id="filterModels" placeholder="Find a model…" aria-label="Find a model"></label>
 <div id="choices">${models.map((m) => `<button draggable="true" data-add="${m.id}">${icon("plus")}${m.name}</button>`).join("")}</div></section>
 </div></div><p class="help">Drag a model to move it. Drag empty space to orbit. Pinch or scroll to zoom. Sizes are artistic. Cutout exports a transparent background.</p>`;
  const $ = (q) => page.querySelector(q),
    world = $("#world"),
    canvas = document.createElement("canvas");
  const renderer = new T.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: true,
  });
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFSoftShadowMap;
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  world.prepend(canvas);
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(43, 1, 0.15, 1550),
    controls = new T.OrbitControls(camera, canvas);
  controls.maxPolarAngle = 1.53;
  controls.maxDistance = 135;
  controls.minDistance = 2;
  controls.enableDamping = false;
  const env = environment(scene),
    loader = new T.GLTFLoader();
  let dead = false,
    generation = 0,
    pending = 0,
    active = null,
    items = [],
    moving = !matchMedia("(prefers-reduced-motion:reduce)").matches,
    elapsed = 0,
    last = 0,
    frame,
    drag,
    dirty = true,
    timer,
    exporting = false;
  const drive = driver(
    page,
    () => active,
    play,
    (k) => {
      if (k === "f" && !drag) {
        effects.fire(active);
        mark();
      }
    },
  );
  const mark = () => {
    dirty = true;
  };
  const view = { time: "Golden hour", weather: "Clear", terrain: "Ocean" };
  const isWorld = () => view.terrain === "World";
  const limit = () =>
    isWorld() || items.some((a) => Math.max(Math.abs(a.x), Math.abs(a.z)) > 56)
      ? 186
      : 56;
  const clamp = (v) => Math.max(-limit(), Math.min(limit(), v));
  const ground = (x, z) => (isWorld() ? atlas.height(x, z) : 0);
  const effects = arcade(scene, ground, (n) => notice("Arcade · Shots " + n));
  const afloat = (a) =>
    a.id === carrier &&
    (view.terrain === "Ocean" || (isWorld() && !ground(a.x, a.z)));
  const atlas = createWorld(
    scene,
    $,
    () => {
      items.forEach(sync);
      mark();
    },
    (x, z) => {
      controls.target.set(x, ground(x, z), z);
      camera.position.set(x + 16, 31, z + 37);
      controls.update();
      mark();
    },
  );
  function notice(msg, hold = false) {
    clearTimeout(timer);
    $("#hud").textContent = msg;
    if (!hold)
      timer = setTimeout(() => {
        if (!dead) status();
      }, 2900);
  }
  function status() {
    notice(
      pending
        ? "Loading " + pending + "…"
        : view.terrain +
            "   /   " +
            view.time +
            "   /   " +
            items.length +
            " models",
      true,
    );
  }
  function reset() {
    if (isWorld()) {
      controls.target.set(-8, 1, 0);
      camera.position.set(33, 81, Math.max(114, 134 / camera.aspect));
      controls.update();
      mark();
      return;
    }
    if (active?.turret) {
      const d = active.size * active.scale * Math.max(1, 1.4 / camera.aspect);
      const cx = active.centerOffset * active.scale;
      controls.target.set(
        active.x + Math.cos(active.yaw) * cx,
        active.y + active.scale * 2.14,
        active.z - Math.sin(active.yaw) * cx,
      );
      camera.position.copy(controls.target);
      camera.position.y += d * 0.225;
      camera.position.z += d * 1.18;
      controls.update();
      mark();
      return;
    }
    const k =
      Math.max(1, 1.49 / camera.aspect) *
      (view.terrain === "Apron" ? 0.63 : view.terrain === "Ocean" ? 1.64 : 1);
    controls.target.set(0, 3, 0);
    camera.position.set(
      0,
      3 + (view.terrain === "Apron" ? 17 : 10) * k,
      43 * k,
    );
    controls.update();
    mark();
  }
  function resize() {
    if (dead || exporting) return;
    const w = world.clientWidth,
      h = world.clientHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    const mode = $("#renderMode").value;
    renderer.shadowMap.enabled = mode !== "Performance";
    renderer.setPixelRatio(
      mode === "Performance"
        ? Math.min(devicePixelRatio, 0.85)
        : mode === "High"
          ? Math.min(2, Math.max(1.35, devicePixelRatio))
          : Math.min(devicePixelRatio, 1.45),
    );
    renderer.setSize(w, h, false);
    mark();
  }
  $("#renderMode").onchange = resize;
  const observer = new ResizeObserver(resize);
  observer.observe(world);
  resize();
  reset();
  controls.addEventListener("change", mark);
  function tab(key) {
    if (key === "Map" && !isWorld()) {
      view.terrain = "World";
      $("#preset").value = "Custom";
      apply();
      reset();
    }
    $(".inspector").scrollTop = 0;
    page
      .querySelectorAll("[data-tab]")
      .forEach((b) => b.setAttribute("aria-pressed", b.dataset.tab === key));
    page
      .querySelectorAll("[data-pane]")
      .forEach((b) => (b.hidden = b.dataset.pane !== key));
  }
  page
    .querySelectorAll("[data-tab]")
    .forEach((b) => (b.onclick = () => tab(b.dataset.tab)));
  function sync(item) {
    const { group, scale, yaw, x, y, z } = item;
    group.position.set(x, y + ground(x, z), z);
    group.rotation.y = yaw;
    group.scale.setScalar(scale);
    group.children[0].position.y = afloat(item) ? 0 : item.floor;
    mark();
  }
  function paint(item) {
    for (const { material, original, base, detail } of item.skins) {
      material.color.copy(original);
      material.map = base;
      if (item.finish === "Solid") material.color.set(item.paint);
      if (item.finish === "Camo" && detail) {
        material.map = item.texture ??= camo();
        material.color.set(0xffffff);
      }
      material.needsUpdate = true;
    }
    mark();
  }
  const fields = ["x", "y", "z", "scale", "yaw"];
  function inspect() {
    $("#nothing").hidden = !!active;
    $("#inspected").hidden = !active;
    $("#tankPanel").hidden = !active?.turret;
    $("#drive").hidden =
      !active?.turret || !["Desert", "Apron", "World"].includes(view.terrain);
    if (!active) return;
    if (active.turret) {
      $("#vehicle").value = active.id;
      $("#tracking").value = active.tracking;
      $("#turretAngle").value = active.turretAngle;
      $("#turretAngle").nextElementSibling.value =
        Math.round(active.turretAngle) + "°";
      $("#driveHelp").textContent = $("#drive").hidden
        ? "Choose Desert, Apron or World to drive."
        : "Drive W / S · Steer A / D · Rotate turret Q / E · Fire F. Arcade effects only.";
    }
    $("#title").textContent = byId(active.id).name;
    for (const k of fields) {
      const el = $("#" + k);
      el.value = k === "yaw" ? (active.yaw * 180) / Math.PI : active[k];
      el.nextElementSibling.value = el.value + (k === "yaw" ? "°" : "");
    }
    $("#anim").innerHTML = options([
      "Still",
      "Turntable",
      "Hover",
      ...(active.parts.length ? ["Mechanical"] : []),
    ]);
    for (const k of ["paint", "finish", "anim"]) $("#" + k).value = active[k];
  }
  for (const k of [...fields, "paint", "finish", "anim"]) {
    $("#" + k).oninput = (e) => {
      if (!active) return;
      const value = e.target.value;
      if (fields.includes(k)) {
        active[k] = +value * (k === "yaw" ? Math.PI / 180 : 1);
        e.target.nextElementSibling.value = value + (k === "yaw" ? "°" : "");
        sync(active);
      } else {
        active[k] = value;
        if (k === "paint") $("#finish").value = active.finish = "Solid";
        paint(active);
        if (k === "anim" && value !== "Still") play(true);
      }
      $("#preset").value = "Custom";
    };
  }
  $("#turretAngle").oninput = (e) => {
    active.turretAngle = +e.target.value;
    e.target.nextElementSibling.value = e.target.value + "°";
    mark();
  };
  $("#tracking").onchange = (e) => {
    active.tracking = e.target.value;
    if (active.tracking === "Follow") reset();
  };
  $("#vehicle").onchange = async (e) => {
    const old = active;
    if (!old || old.id === e.target.value) return;
    const state = { ...snapshot(old), id: e.target.value, label: null };
    const replacement = await add(state, true, old);
    if (!replacement) inspect();
  };
  let stamping = false;
  function arm(on) {
    stamping = on;
    $("#stamp").textContent = on ? "Cancel placement" : "Place marking";
    canvas.style.cursor = on ? "crosshair" : "";
    if (on) {
      notice("Tap a flat surface on the selected model", true);
      world.scrollIntoView({ block: "center" });
    } else status();
  }
  function redraw(a) {
    if (a.badge) {
      a.badge.removeFromParent();
      dispose(a.badge);
      a.badge = null;
    }
    mark();
    if (!a.label) return;
    const { number, flag, matrix } = a.label;
    const c = document.createElement("canvas");
    c.width = 256;
    c.height = 128;
    const ctx = c.getContext("2d");
    if (flag === "Number") {
      ctx.font = "900 116px sans-serif";
      ctx.textAlign = "center";
      ctx.lineWidth = 7;
      ctx.strokeStyle = "#122033";
      ctx.fillStyle = "white";
      ctx.strokeText(number, 128, 107, 240);
      ctx.fillText(number, 128, 107, 240);
    } else if (flag === "Checkered") {
      for (let i = 0; i < 32; i++) {
        ctx.fillStyle = (i + Math.floor(i / 8)) % 2 ? "#151927" : "white";
        ctx.fillRect((i % 8) * 32, Math.floor(i / 8) * 32, 32, 32);
      }
    } else {
      ctx.fillStyle = "#122d62";
      ctx.fillRect(0, 0, 256, 128);
      ctx.fillStyle = "#fff";
      ctx.fillRect(0, 48, 256, 32);
      ctx.fillRect(112, 0, 32, 128);
    }
    const map = new T.CanvasTexture(c);
    map.colorSpace = T.SRGBColorSpace;
    a.badge = new T.Mesh(
      new T.PlaneGeometry(a.size * 0.092, a.size * 0.046),
      new T.MeshBasicMaterial({
        map,
        transparent: true,
        depthWrite: false,
        polygonOffset: true,
        polygonOffsetFactor: -2,
        polygonOffsetUnits: -2,
      }),
    );
    a.pivot.add(a.badge);
    a.badge.matrix
      .fromArray(matrix)
      .decompose(a.badge.position, a.badge.quaternion, a.badge.scale);
  }
  $("#stamp").onclick = () => arm(!stamping);
  $("#erase").onclick = () => {
    arm(false);
    active.label = null;
    redraw(active);
  };
  function stamp(found) {
    const normal = found.face.normal
      .clone()
      .transformDirection(found.object.matrixWorld);
    const helper = new T.Group();
    helper.position
      .copy(found.point)
      .addScaledVector(normal, active.size * active.scale * 0.0006);
    helper.lookAt(helper.position.clone().add(normal));
    helper.scale.setScalar(active.scale);
    helper.updateMatrix();
    active.label = {
      number: $("#number").value.replace(/\D/g, "").slice(0, 3) || "01",
      flag: $("#symbol").value,
      matrix: active.pivot.matrixWorld
        .clone()
        .invert()
        .multiply(helper.matrix)
        .toArray(),
    };
    redraw(active);
    arm(false);
  }
  function select(item, open = false) {
    if (stamping) arm(false);
    if (active !== item) drive.stop();
    active = item;
    mark();
    inspect();
    $("#count").textContent = items.length;
    $("#objects").innerHTML = items
      .map(
        (a, i) =>
          `<button aria-pressed="${a === active}" data-index="${i}">${icon("box")}${byId(a.id).name}${icon("chevron")}</button>`,
      )
      .join("");
    $("#objects")
      .querySelectorAll("button")
      .forEach(
        (b) => (b.onclick = () => select(items[Number(b.dataset.index)], true)),
      );
    if (open) tab("Object");
    status();
  }
  function snapshot({
    id,
    x,
    y,
    z,
    yaw,
    scale,
    finish,
    paint,
    anim,
    label,
    turretAngle = 0,
    tracking = "Follow",
  }) {
    return {
      id,
      x,
      y,
      z,
      yaw,
      scale,
      finish,
      paint,
      anim,
      label,
      turretAngle,
      tracking,
    };
  }
  function discard(a) {
    scene.remove(a.group);
    dispose(a.group);
    a.texture?.dispose();
    mark();
  }
  async function add(state, open = true, replace = null) {
    const token = generation,
      m = byId(state.id);
    if (!m) return;
    if (!replace && items.length + pending >= 48)
      return notice("Scene limit reached · 48 models");
    pending++;
    status();
    let failed = false;
    try {
      const { scene: asset } = await loader.loadAsync(
        "variants/detail/" + m.id + ".glb",
      );
      if (dead || token !== generation) {
        dispose(asset);
        return;
      }
      const group = new T.Group(),
        pivot = new T.Group(),
        skins = [],
        parts = [];
      const bounds = new T.Box3().setFromObject(asset),
        center = bounds.getCenter(new T.Vector3()),
        dim = bounds.getSize(new T.Vector3());
      const size =
        m.id === carrier
          ? 56
          : { reef: 11, abyss: 19, "f35-visual": 10, osprey: 11, atlas: 16 }[
              m.id
            ] || 12;
      const unit = size / Math.max(dim.x, dim.y, dim.z);
      asset.position.set(m.tracked ? 0 : -center.x * unit, 0, -center.z * unit);
      asset.scale.setScalar(unit);
      pivot.add(asset);
      group.add(pivot);
      asset.traverse((n) => {
        if (!n.isMesh) return;
        n.castShadow = n.receiveShadow = true;
        const material = n.material;
        if (
          (material.map && material.name !== "Worn_nonskid") ||
          /grey|slate|canvas|dune|lichen|cloud|forest|lacquer|moss/i.test(
            material.name,
          )
        ) {
          if (!skins.some((s) => s.material === material))
            skins.push({
              material,
              original: material.color.clone(),
              base: material.map,
              detail: !!n.geometry.attributes.uv,
            });
        }
        if (/^(Screw|rotorZ|wheelY|propX|tailY)/.test(n.name)) parts.push(n);
      });
      const a = {
        group,
        pivot,
        skins,
        parts,
        size,
        floor: -bounds.min.y * unit,
        scale: 1,
        x: 0,
        y: 0,
        z: 0,
        yaw: 0,
        paint: "#70879a",
        finish: "Original",
        anim: parts.length ? "Mechanical" : "Still",
        ...state,
      };
      if (m.tracked) {
        a.turret = asset.getObjectByName("Turret");
        a.tip = attachment(a.turret);
        a.wheels = asset.children.filter((n) => n.name.startsWith("RoadWheel"));
        a.trackWidth = ["ember", "vesper"].includes(m.id) ? 1.41 : 1.61;
        a.groundLength = Math.max(...a.wheels.map((w) => w.position.x)) - 0.34;
        a.centerOffset = center.x * unit;
        a.speed = 0;
        a.unit = unit;
        a.turretAngle ??= 0;
        a.tracking ??= "Follow";
      }
      if (replace) {
        if (!items.includes(replace)) {
          dispose(group);
          return;
        }
        items.splice(items.indexOf(replace), 1);
        discard(replace);
      }
      items.push(a);
      scene.add(group);
      sync(a);
      paint(a);
      redraw(a);
      select(a, open);
      if (open && a.turret && !isWorld()) reset();
      return a;
    } catch (e) {
      failed = true;
      console.error(e);
    } finally {
      if (!dead && generation === token) {
        pending--;
        if (failed) notice("Could not load " + m.name + ". Try again.");
        else status();
      }
    }
  }
  function newItem(id, p) {
    if (!byId(id)) return;
    const first = !items.length && !pending;
    if (isWorld() && !p) {
      p = controls.target.clone();
      const center = p.clone();
      for (
        let n = 1;
        n < 48 && items.some((a) => Math.hypot(a.x - p.x, a.z - p.z) < 5);
        n++
      ) {
        p.x = clamp(center.x + Math.cos(n * 2.4) * 8 * Math.sqrt(n));
        p.z = clamp(center.z + Math.sin(n * 2.4) * 8 * Math.sqrt(n));
      }
    }
    if (!isWorld() && first && !p && $("#preset").value === "Empty scene") {
      view.terrain = surfaceFor(byId(id));
      apply();
      reset();
    }
    $("#preset").value = "Custom";
    add({
      id,
      x: clamp(p?.x ?? (first ? 0 : (items.length % 3) * 6 - 4)),
      z: clamp(p?.z ?? Math.floor(items.length / 3) * 5),
      y: 0,
      yaw: id === carrier ? -2.14 : -0.45,
    });
  }
  $("#groupFilter").onchange = $("#filterModels").oninput = () =>
    $("#choices")
      .querySelectorAll("button")
      .forEach(
        (b) =>
          (b.hidden =
            ($("#groupFilter").value &&
              byId(b.dataset.add).category !== $("#groupFilter").value) ||
            !b.textContent
              .toLowerCase()
              .includes($("#filterModels").value.trim().toLowerCase())),
      );
  $("#choices")
    .querySelectorAll("button")
    .forEach((b) => {
      b.onclick = () => newItem(b.dataset.add);
      b.ondragstart = (e) =>
        e.dataTransfer.setData("text/plain", b.dataset.add);
    });
  $("#more").onclick = () => tab("Library");
  $("#clone").onclick = () => {
    if (active) newItemCopy(active);
  };
  function newItemCopy(a) {
    $("#preset").value = "Custom";
    add({ ...snapshot(a), x: clamp(a.x + 3), z: clamp(a.z + 3) });
  }
  $("#remove").onclick = () => {
    if (active) {
      discard(active);
      items.splice(items.indexOf(active), 1);
      select(items.at(-1));
      $("#preset").value = "Custom";
      tab("Scene");
    }
  };
  function apply() {
    env.set(view);
    atlas.show(isWorld());
    controls.maxDistance = isWorld() ? 480 : 170;
    for (let k of ["x", "z"]) {
      $("#" + k).min = -limit();
      $("#" + k).max = limit();
    }
    // Keep far-away placements when toggling surfaces during editing.

    if (!isWorld() && !$('[data-pane="Map"]').hidden) tab("Scene");
    drive.stop();
    inspect();
    items.forEach(sync);
    status();
    mark();
    $("#time").value = view.time;
    $("#surface").value = view.terrain;
    $("#weather").value = view.weather;
  }
  for (const [id, k] of [
    ["surface", "terrain"],
    ["time", "time"],
    ["weather", "weather"],
  ])
    $("#" + id).onchange = (e) => {
      if (k === "terrain") $("#preset").value = "Custom";
      view[k] = e.target.value;
      apply();
      if (k === "terrain") reset();
    };
  function clear() {
    env.tracks.reset();
    effects.reset();
    generation++;
    pending = 0;
    items.forEach(discard);
    items = [];
    select(null);
    tab("Scene");
  }
  function preset(key) {
    clear();
    $("#preset").value = key;
    if (key === "Coastal playground") atlas.restore();
    view.terrain =
      key === "Coastal playground"
        ? "World"
        : key === "Carrier group"
          ? "Ocean"
          : "Apron";
    view.time = key === "Carrier group" ? "Golden hour" : "Daylight";
    view.weather = "Clear";
    apply();
    reset();
    for (const [id, scale, yaw, x, y, z] of presets[key] || [])
      add({ id, scale, yaw, x, y, z }, false);
  }
  $("#preset").onchange = (e) => preset(e.target.value);
  $("#keep").onclick = () => {
    if (pending) return notice("Finish loading first");
    const json = JSON.stringify({
      map: atlas.snapshot(),
      rate: $("#rate").value,
      view,
      items: items.map(snapshot),
      pos: camera.position.toArray(),
      target: controls.target.toArray(),
    });
    save("scene", json);
    notice(
      read("scene") === json ? "Saved on this device" : "Storage unavailable",
    );
  };
  $("#restore").onclick = () => {
    try {
      const data = JSON.parse(read("scene"));
      if (!data) return notice("Save a scene first");
      if (
        !times.includes(data.view.time) ||
        !modes.includes(data.view.terrain) ||
        !weather.includes(data.view.weather) ||
        !Array.isArray(data.items)
      )
        throw Error();
      const coords = (v, l) =>
        Array.isArray(v) && v.length === l && v.every(Number.isFinite);
      if (
        !coords(data.pos, 3) ||
        !coords(data.target, 3) ||
        data.items.length > 48 ||
        data.items.some(
          (i) =>
            !byId(i.id) ||
            fields.some((k) => !Number.isFinite(i[k])) ||
            i.scale <= 0 ||
            i.scale > 3 ||
            (i.label &&
              (!coords(i.label.matrix, 16) ||
                typeof i.label.number !== "string")),
        )
      )
        throw Error();
      atlas.restore(data.map);
      clear();
      $("#rate").value = data.rate || "1";
      if (!$("#rate").value) $("#rate").value = "1";
      Object.assign(view, data.view);
      apply();
      $("#preset").value = "Custom";
      camera.position.fromArray(data.pos);
      controls.target.fromArray(data.target);
      controls.update();
      data.items.forEach((i) => add(snapshot(i), false));
    } catch {
      notice("Could not read saved scene");
    }
  };
  const ray = new T.Raycaster(),
    plane = new T.Plane(new T.Vector3(0, 1, 0));
  function aim(e) {
    const r = canvas.getBoundingClientRect();
    ray.setFromCamera(
      new T.Vector2(
        ((e.clientX - r.left) * 2) / r.width - 1,
        1 - ((e.clientY - r.top) * 2) / r.height,
      ),
      camera,
    );
  }
  function hit(h) {
    plane.constant = -h;
    return ray.ray.intersectPlane(plane, new T.Vector3());
  }
  world.ondragover = (e) => e.preventDefault();
  world.ondrop = (e) => {
    e.preventDefault();
    aim(e);
    newItem(e.dataTransfer.getData("text/plain"), hit(0));
  };
  canvas.addEventListener(
    "pointerdown",
    (e) => {
      if (e.button !== 0 || !e.isPrimary || drag) return;
      aim(e);
      const found = ray.intersectObjects(items.map((i) => i.group))[0];
      if (!found) return;
      let obj = found.object;
      while (obj.parent !== scene) obj = obj.parent;
      const item = items.find((a) => a.group === obj),
        start = hit(item.group.position.y);
      if (!start) return;
      if (stamping) {
        if (item === active) stamp(found);
        return;
      }
      drag = {
        item,
        start,
        h: item.group.position.y,
        id: e.pointerId,
        x: item.x,
        z: item.z,
      };
      controls.enabled = false;
      canvas.setPointerCapture(e.pointerId);
      select(item, true);
    },
    true,
  );
  canvas.onpointermove = (e) => {
    if (!drag || drag.id !== e.pointerId) return;
    const { item, start, x, z } = drag;
    aim(e);
    const end = hit(drag.h);
    if (!end) return;
    item.x = clamp(x + end.x - start.x);
    item.z = clamp(z + end.z - start.z);
    sync(item);
    inspect();
    $("#preset").value = "Custom";
  };
  canvas.onpointerup =
    canvas.onpointercancel =
    canvas.onlostpointercapture =
      (e) => {
        if (drag?.id === e.pointerId) {
          drag = null;
          controls.enabled = true;
        }
      };
  function play(on) {
    if (!on) drive.stop();
    moving = on;
    mark();
    const btn = $("#studioPlay");
    btn.innerHTML = icon(on ? "pause" : "play");
    btn.title = on ? "Pause animation" : "Play animation";
    btn.setAttribute("aria-label", btn.title);
  }
  $("#studioPlay").onclick = () => play(!moving);
  $("#homeView").onclick = reset;
  $("#expandView").onclick = () =>
    world.classList.toggle("bigView") && $("#expandView").focus();
  const escape = (e) => {
    if (e.key === "Escape" && !e.defaultPrevented)
      world.classList.remove("bigView");
  };
  document.addEventListener("keydown", escape);
  function updateDrive(dt) {
    const a = active;
    if (
      !a?.turret ||
      drag ||
      $("#drive").hidden ||
      (!a.speed && !drive.keys.size)
    )
      return;
    const x = a.x,
      z = a.z;
    const direction = Number(drive.keys.has("q")) - Number(drive.keys.has("e"));
    if (direction) {
      a.turretAngle = ((a.turretAngle + direction * dt * 85 + 540) % 360) - 180;
      $("#turretAngle").value = Math.round(a.turretAngle);
      $("#turretAngle").nextElementSibling.value =
        $("#turretAngle").value + "°";
    }
    if (drive.keys.has("f")) effects.fire(a);
    const distance = advance(
      a,
      drive.keys,
      dt,
      limit(),
      isWorld() ? atlas.height : null,
    );
    if (view.terrain === "Desert") env.tracks.lay(a, distance);
    a.anim = "Still";
    $("#anim").value = "Still";
    for (const wheel of a.wheels)
      wheel.rotation.z -=
        distance /
        (a.unit * a.scale * Math.max(0.25, wheel.position.y - 0.105));
    if (a.tracking === "Follow") {
      const dy = ground(a.x, a.z) - ground(x, z);
      camera.position.y += dy;
      controls.target.y += dy;
      camera.position.x += a.x - x;
      camera.position.z += a.z - z;
      controls.target.x += a.x - x;
      controls.target.z += a.z - z;
    }
    sync(a);
    for (const k of ["x", "z", "yaw"]) {
      const el = $("#" + k);
      el.value = k === "yaw" ? (a.yaw * 180) / Math.PI : a[k];
      el.nextElementSibling.value = el.value + (k === "yaw" ? "°" : "");
    }
  }
  function draw() {
    env.tick(
      elapsed,
      items.find((a) => a.id === carrier),
      active,
    );
    for (const a of items) {
      if (a.turret) a.turret.rotation.y = (a.turretAngle * Math.PI) / 180;
      a.pivot.rotation.y = a.anim === "Turntable" ? elapsed * 0.46 : 0;
      a.pivot.position.y =
        (afloat(a) ? 0 : a.floor) +
        (a.anim === "Hover" ? Math.sin(elapsed * 1.8) * 0.41 : 0);
      for (const part of a.parts) {
        const angle = a.anim === "Mechanical" ? elapsed : 0;
        if (part.name.startsWith("Screw"))
          part.rotation.z = angle * (part.position.x < 0 ? -3 : 3);
        else if (part.name.startsWith("rotor")) part.rotation.y = angle * 8;
        else if (part.name.startsWith("prop")) part.rotation.x = angle * 11;
        else
          part.rotation.z = angle * (part.name.startsWith("wheel") ? -1.6 : 10);
      }
    }
    const trigger = $("[data-drive=f]");
    if (trigger.dataset.loading !== String(effects.reloading)) {
      trigger.dataset.loading = String(effects.reloading);
      trigger.textContent = effects.reloading ? "•••" : "Fire";
    }
    renderer.render(scene, camera);
  }
  function tick(now) {
    if (dead) return;
    frame = requestAnimationFrame(tick);
    if (
      !dirty &&
      !effects.busy &&
      !drive.keys.size &&
      !active?.speed &&
      !isWorld() &&
      view.terrain !== "Ocean" &&
      !["Rain", "Storm"].includes(view.weather) &&
      !items.some((a) => a.anim !== "Still")
    ) {
      last = now;
      return;
    }
    if (
      exporting ||
      document.hidden ||
      (!dirty &&
        (!moving || now - last < (drive.keys.size || active?.speed ? 15 : 32)))
    )
      return;
    if (moving) {
      const dt = Math.min((now - last) / 1000, 0.1);
      elapsed += dt * Number($("#rate").value);
      updateDrive(dt * Number($("#rate").value));
      effects.update(dt * Number($("#rate").value));
    }
    last = now;
    dirty = false;
    draw();
  }
  $("#capture").onclick = () => {
    if (pending || exporting) return notice("Please wait for the scene");
    exporting = true;
    const width = Number($("#qualityOut").value);
    try {
      renderer.setPixelRatio(1);
      renderer.setSize(width, (width * 9) / 16, false);
      camera.aspect = 16 / 9;
      camera.updateProjectionMatrix();
      draw();
      canvas.toBlob((blob) => {
        if (blob) download(blob, "AtlasForge-" + width + ".png");
        if (!dead) notice(blob ? "PNG exported" : "Try HD instead");
      });
    } catch {
      notice("Try HD instead");
    } finally {
      exporting = false;
      resize();
    }
  };
  play(moving);
  frame = requestAnimationFrame(tick);
  if (one) {
    clear();
    view.terrain = surfaceFor(one);
    view.time = "Daylight";
    apply();
    reset();
    $("#preset").value = "Custom";
    add({
      id: one.id,
      yaw: one.id === carrier ? -2.14 : one.id === "f35-visual" ? -2.2 : -0.53,
      scale: one.id === carrier || one.tracked ? 1 : 1.52,
    });
  } else {
    preset(requested === "world" ? "Coastal playground" : "Carrier group");
    if (requested === "world") tab("Map");
  }
  return () => {
    dead = true;
    generation++;
    cancelAnimationFrame(frame);
    clearTimeout(timer);
    observer.disconnect();
    drive.dispose();
    effects.dispose();
    controls.dispose();
    document.removeEventListener("keydown", escape);
    items.forEach(discard);
    dispose(scene);
    renderer.dispose();
    renderer.forceContextLoss();
  };
}
