import { relief, region, stops } from "./region.js";
import * as T from "./vendor/studio.min.js";
const names = ["Sea", "Meadow", "Dunes", "Apron", "Runway", "Road", "Ridge"];
const colors = [
  "#247692",
  "#739154",
  "#dcb376",
  "#949990",
  "#414851",
  "#68695e",
  "#81786a",
];
const step = 24,
  half = 192;
const initial = () =>
  Array.from({ length: 256 }, (_, i) => {
    const x = i % 16,
      z = i >> 4,
      coast = Math.round(6 + 1.55 * Math.cos(z * 0.74));
    if (x < coast) return (x === 1 || x === 2) && z < 6 && z > 2 ? 6 : 0;
    if (x === 9 && z >= 3 && z <= 12) return 4;
    if (x === 8 && z >= 6 && z <= 10) return 3;
    if (x === 11) return 5;
    if (x === coast) return 2;
    if ((x > 12 && z < 7) || (z < 2 && x > 8)) return 6;
    return z > 10 || x > 11 ? 2 : 1;
  });
export const mapPanel = `<section data-pane="Map" hidden><h3>Atlas Bay · 3,456 × 3,456</h3><div class="stops">${stops.map(([name], i) => '<button data-stop="' + i + '">' + name + "</button>").join("")}</div><label>Start at<select id="startAt"><option value="">Current tank</option><option value="84,32">Runway road</option><option value="332,-288">Old city</option><option value="332,96">Fort Cedar</option><option value="648,576">South camp</option><option value="-18,-288">Port road</option></select></label><button class="btn wide" id="driveTank">Drive tank →</button><h3>Central field · 16 × 16</h3><label>Tool<select id="brush"><option value="-1">Move camera</option>${names.map((n, i) => '<option value="' + i + '">' + n + "</option>").join("")}</select></label>
<canvas id="chart" width="512" height="512" tabindex="0" aria-label="World tiles. Arrow keys move the cursor, Enter applies the tool."></canvas>
<p id="location" aria-live="polite"></p><div class="row"><button id="undoTile" class="btn" disabled>Undo paint</button><button id="resetTiles" class="btn">Reset terrain</button></div><p class="help">Choose a surface and draw on the map. Move camera selects where new models appear. Save stores the terrain and models together.</p></section>`;
export function createWorld(scene, $, change, jump) {
  let tiles = initial(),
    land,
    history = [],
    cursor = 136;
  const map = $("#chart"),
    ctx = map.getContext("2d"),
    paper = document.createElement("canvas");
  const index = (x, z) =>
    Math.floor((x + half) / step) + 16 * Math.floor((z + half) / step);
  // Blend neighboring coast tiles while keeping paved tiles flat.
  const coast = (x, z) => {
    const u = (x + half) / step - 0.5,
      v = (z + half) / step - 0.5,
      i = Math.floor(u),
      j = Math.floor(v);
    const cell = (x, y) =>
      +(x >= 0 && x < 16 && y >= 0 && y < 16 && !!tiles[y * 16 + x]);
    const mix = (a, b, t) => a + (b - a) * t;
    return (
      mix(
        mix(cell(i, j), cell(i + 1, j), u - i),
        mix(cell(i, j + 1), cell(i + 1, j + 1), u - i),
        v - j,
      ) +
      0.063 * Math.sin(x * 0.31 + z * 0.37) +
      0.034 * Math.cos(z * 0.91 - x * 0.65)
    );
  };
  const height = (x, z) => {
    if (Math.max(Math.abs(x), Math.abs(z)) >= half) return relief(x, z);
    const edge = half - Math.max(Math.abs(x), Math.abs(z));
    if (edge < 5) return relief(x, z);
    const v = tiles[index(x, z)];
    if (v >= 3 && v <= 5) return 0.68;
    const water = coast(x, z);
    if (water < 0.41) return 0;
    if (water < 0.61) return 0.06 + 3.1 * (water - 0.41);
    if (v === 6) {
      const dx = (x + half) % step,
        dz = (z + half) % step;
      const isRidge = (a, b) =>
        a >= -half &&
        b >= -half &&
        a < half &&
        b < half &&
        tiles[index(a, b)] === 6;
      const fade = Math.min(
        1,
        isRidge(x - step, z) ? 1 : dx / 12,
        isRidge(x + step, z) ? 1 : (24 - dx) / 12,
        isRidge(x, z - step) ? 1 : dz / 12,
        isRidge(x, z + step) ? 1 : (24 - dz) / 12,
      );
      return (
        0.68 +
        fade *
          (8 +
            3 * Math.sin(0.096 * x + 0.18 * z) +
            3 * Math.cos(0.16 * z - 0.08 * x) +
            1.4 * Math.cos(x * 0.52 + z * 0.37))
      );
    }
    const rim =
      Math.sin((Math.PI * (x + half)) / step) ** 2 *
      Math.sin((Math.PI * (z + half)) / step) ** 2;
    return (
      0.68 + (v === 2 ? rim * (1.9 + 1.25 * Math.sin(x * 0.54 + z * 0.31)) : 0)
    );
  };
  function chart() {
    tiles.forEach((v, i) => {
      const x = (i % 16) * 32,
        y = (i >> 4) * 32;
      ctx.fillStyle = colors[v];
      ctx.fillRect(x, y, 32, 32);
      ctx.strokeStyle = "#ffffff30";
      ctx.strokeRect(x, y, 32, 32);
      ctx.fillStyle = "#fff9";
      if (v === 4 || v === 5) ctx.fillRect(x + 15, y + 4, 2, 24);
      if (v === 6) {
        ctx.font = "17px sans-serif";
        ctx.fillText("▲", x + 7, y + 22);
      }
    });
    ctx.strokeStyle = "white";
    ctx.lineWidth = 4;
    ctx.strokeRect((cursor % 16) * 32 + 2, (cursor >> 4) * 32 + 2, 28, 28);
    ctx.lineWidth = 1;
    $("#location").textContent =
      names[tiles[cursor]] +
      " · X " +
      ((cursor % 16) * 24 - 180) +
      " · Z " +
      ((cursor >> 4) * 24 - 180);
    $("#undoTile").disabled = !history.length;
  }
  function rebuild() {
    if (!land) {
      paper.width = paper.height = 2048;
      const tex = new T.CanvasTexture(paper);
      tex.colorSpace = T.SRGBColorSpace;
      tex.anisotropy = 4;
      const geo = new T.PlaneGeometry(384, 384, 256, 256);
      geo.rotateX(-Math.PI / 2);
      land = new T.Mesh(
        geo,
        new T.MeshStandardMaterial({ map: tex, roughness: 0.95 }),
      );
      land.receiveShadow = true;
      scene.add(land);
    }
    const g = land.geometry,
      p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      let x = p.getX(i),
        z = p.getZ(i),
        h = height(x, z);

      p.setY(i, h || -0.45);
    }
    p.needsUpdate = true;
    g.computeVertexNormals();
    g.computeBoundingSphere();
    const c = paper.getContext("2d");
    let seed = 7823;
    const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    tiles.forEach((v, i) => {
      c.save();
      c.translate((i % 16) * 128, (i >> 4) * 128);
      c.fillStyle = v ? colors[v] : colors[2];
      c.fillRect(0, 0, 128, 128);
      if (v === 1 || v === 2 || v === 6) {
        for (let k = 0; k < 6; k++) {
          let x = rand() * 128,
            y = rand() * 128;
          const gradient = c.createRadialGradient(x, y, 0, x, y, 66);
          gradient.addColorStop(0, k % 2 ? "#38300e35" : "#f2df9e52");
          gradient.addColorStop(1, "transparent");
          c.fillStyle = gradient;
          c.fillRect(0, 0, 128, 128);
        }
        for (let k = 0; k < 460; k++) {
          c.fillStyle = k % 2 ? "#21261812" : "#ffedc213";
          c.fillRect(rand() * 125, rand() * 125, rand() * 3, rand() * 3);
        }
      }
      if (v === 3) {
        c.strokeStyle = "#212f3c45";
        for (let j = 0; j < 128; j += 32) {
          c.strokeRect(j, 0, 32, 128);
          c.strokeRect(0, j, 128, 32);
        }
        c.fillStyle = "#f6c559";
        c.fillRect(0, 63, 128, 2);
      }
      if (v === 5) {
        c.fillStyle = "#a5a18e";
        c.fillRect(0, 0, 128, 128);
        c.fillStyle = "#42474b";
        c.fillRect(35, 0, 58, 128);
        c.fillStyle = "#faf9de";
        for (let j of [39, 88]) c.fillRect(j, 0, 1.3, 128);
        c.fillStyle = "#ffe59e";
        for (let j = 0; j < 128; j += 16) c.fillRect(63, j + 3, 1.6, 10);
      }
      if (v === 4) {
        c.fillStyle = "#f9f7de";
        for (let j = 0; j < 128; j += 32) c.fillRect(63, j + 5, 2, 19);
        for (let j of [7, 119]) c.fillRect(j, 0, 2, 128);
        if (v === 4)
          for (let end of [0, 1])
            if (tiles[i + (end ? 16 : -16)] !== 4) {
              for (let j = 18; j < 115; j += 8)
                c.fillRect(j, end ? 101 : 4, 4, 23);
              c.font = "bold 19px monospace";
              c.fillText(end ? "36" : "18", 53, end ? 94 : 45);
            }
      }
      c.restore();
    });
    // A single geometry keeps the tree line cheap even with a full map.
    let vertices = [],
      tints = [];
    tiles.forEach((v, i) => {
      if (v !== 1) return;
      for (let k = 0; k < 17; k++) {
        let x = (i % 16) * 24 - 190 + rand() * 19,
          z = (i >> 4) * 24 - 190 + rand() * 19;
        if (
          Math.sin(x * 0.23) + Math.sin(z * 0.26) < 0.28 ||
          height(x, z) < 0.62
        )
          continue;
        const h = 1.35 + rand() * 2.75;
        for (const [low, high, r, col] of [
          [0, 0.48, 0.052, 0x6b5135],
          [0.18, 0.79, 0.252, 0x26452d],
          [0.45, 1, 0.194, 0x41633b],
        ]) {
          const color = new T.Color(col);
          for (let j = 0; j < 6; j++) {
            const a = (j * Math.PI) / 3,
              b = a + Math.PI / 3;
            vertices.push(
              x,
              0.68 + h * high,
              z,
              x + h * r * Math.sin(a),
              0.68 + h * low,
              z + h * r * Math.cos(a),
              x + h * r * Math.sin(b),
              0.68 + h * low,
              z + h * r * Math.cos(b),
            );
            for (let i = 0; i < 3; i++) tints.push(color.r, color.g, color.b);
          }
        }
      }
    });
    const trees = new T.BufferGeometry();
    trees.setAttribute("position", new T.Float32BufferAttribute(vertices, 3));
    trees.setAttribute("color", new T.Float32BufferAttribute(tints, 3));
    trees.computeVertexNormals();
    if (land.children.length) {
      land.children[0].geometry.dispose();
      land.children[0].geometry = trees;
    } else {
      const forest = new T.Mesh(
        trees,
        new T.MeshStandardMaterial({ vertexColors: true }),
      );
      forest.castShadow = true;
      land.add(forest);
    }
    land.material.map.needsUpdate = true;
    chart();
  }
  const blocks = [];
  let animate;
  stops.forEach(([name, x, z, d], i) => {
    const b = $('[data-stop="' + i + '"]');
    b.onclick = () => jump(x, z, d, i);
  });
  function remember() {
    history.push(tiles.slice());
    if (history.length > 36) history.shift();
  }
  function apply() {
    const v = Number($("#brush").value);
    if (v < 0) {
      chart();
      jump((cursor % 16) * 24 - 180, (cursor >> 4) * 24 - 180);
      return;
    }
    tiles[cursor] = v;
    rebuild();
    change();
  }
  function point(e) {
    const r = map.getBoundingClientRect(),
      at = (n) => Math.max(0, Math.min(15, Math.floor(n * 16)));
    cursor =
      at((e.clientX - r.left) / r.width) +
      16 * at((e.clientY - r.top) / r.height);
  }
  map.onpointerdown = (e) => {
    map.setPointerCapture(e.pointerId);
    point(e);
    if (+$("#brush").value >= 0) remember();
    apply();
  };
  map.onpointermove = (e) => {
    if (!map.hasPointerCapture(e.pointerId)) return;
    let last = cursor;
    point(e);
    if (cursor !== last) apply();
  };
  map.onkeydown = (e) => {
    let delta = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -16, ArrowDown: 16 }[
      e.key
    ];
    if (delta) {
      cursor = Math.max(0, Math.min(255, cursor + delta));
      chart();
    } else if (e.key === "Enter" || e.key === " ") {
      if (+$("#brush").value >= 0) remember();
      apply();
    } else return;
    e.preventDefault();
  };
  $("#undoTile").onclick = () => {
    if (history.length) {
      tiles = history.pop();
      rebuild();
      change();
    }
  };
  $("#resetTiles").onclick = () => {
    remember();
    tiles = initial();
    rebuild();
    change();
  };
  return {
    height,
    drivable: (x, z) =>
      height(x, z) > 0.3 &&
      !blocks.some(
        ([a, b, w, d]) => Math.abs(x - a) < w && Math.abs(z - b) < d,
      ),
    tick: (t) => animate?.(t),
    snapshot: () => tiles,
    restore(data) {
      if (
        data !== undefined &&
        (!Array.isArray(data) ||
          data.length !== 256 ||
          data.some((v) => !Number.isInteger(v) || v < 0 || v >= names.length))
      )
        throw Error();
      tiles = data || initial();
      history = [];
      if (land) rebuild();
    },
    show(on) {
      if (on && !land) rebuild();
      if (land) land.visible = on;
      animate ??= region(scene, blocks);
    },
  };
}
