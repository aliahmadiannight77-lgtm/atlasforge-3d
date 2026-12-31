/* Basic software GLB art viewer for browsers without WebGL. Renders the actual triangle mesh,
 * not a placeholder; does not implement textures, animation, physics or full PBR.
 */
export async function createSoftwarePreview(url, stage, onStatus, valid, pose) {
  const initialYaw = pose ? (-pose[0] * Math.PI) / 180 : 0.75;
  const initialPitch = pose ? ((90 - pose[1]) * Math.PI) / 180 : 0.4;
  const r = await fetch(url);
  if (!r.ok) throw Error("GLB could not be downloaded");
  let b = await r.arrayBuffer();
  const dv = new DataView(b);
  if (dv.getUint32(0, true) !== 0x46546c67 || dv.getUint32(4, true) !== 2)
    throw Error("Unsupported model file");
  const jsonBytes = dv.getUint32(12, true),
    g = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 20, jsonBytes))),
    bin = 20 + jsonBytes + 8;
  const comps = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 },
    types = {
      5121: ["getUint8", 1],
      5123: ["getUint16", 2],
      5125: ["getUint32", 4],
      5126: ["getFloat32", 4],
    };
  function read(i) {
    const a = g.accessors[i],
      v = g.bufferViews[a.bufferView],
      t = types[a.componentType],
      n = comps[a.type];
    if (!t || !n || !v || v.buffer !== 0 || a.sparse)
      throw Error("Unsupported accessor");
    const o = bin + (v.byteOffset || 0) + (a.byteOffset || 0),
      stride = v.byteStride || t[1] * n;
    return Array.from({ length: a.count }, (_, j) =>
      n === 1
        ? dv[t[0]](o + j * stride, true)
        : Array.from({ length: n }, (_, k) =>
            dv[t[0]](o + j * stride + k * t[1], true),
          ),
    );
  }
  // Catalog geometry consists of flat static nodes. Reuse accessors for deck aircraft.
  if (
    g.nodes.some(
      (n) =>
        n.matrix || n.rotation?.[0] || n.rotation?.[2] || n.children?.length,
    )
  )
    throw Error("Unsupported hierarchy");
  const cache = new Map();
  function access(id) {
    if (!cache.has(id)) cache.set(id, read(id));
    return cache.get(id);
  }
  const batches = [];
  let count = 0;
  let lo = [Infinity, Infinity, Infinity],
    hi = [-Infinity, -Infinity, -Infinity];
  for (const n of g.nodes) {
    if (n.mesh == null) continue;
    for (const p of g.meshes[n.mesh].primitives) {
      if (p.mode !== undefined && p.mode !== 4) continue;
      const vertices = access(p.attributes.POSITION);
      const idx =
        p.indices != null ? access(p.indices) : vertices.map((_, i) => i);
      count += idx.length / 3;
      if (count > 800000 || idx.some((i) => i >= vertices.length))
        throw Error("Invalid mesh or software viewer limit");
      // Static deck instances rotate about glTF's Y axis. Keep transformed
      // coordinates packed and share one projection scratch buffer.
      const [, qy, , qw] = n.rotation ?? [0, 0, 0, 1];
      const c = 1 - 2 * qy * qy,
        s = 2 * qy * qw;
      const [sx, sy, sz] = n.scale ?? [1, 1, 1],
        [tx, ty, tz] = n.translation ?? [0, 0, 0];
      const pos = new Float32Array(vertices.length * 3);
      for (let i = 0; i < vertices.length; i++) {
        const v = vertices[i],
          x = v[0] * sx,
          z = v[2] * sz;
        pos[3 * i] = c * x + s * z + tx;
        pos[3 * i + 1] = v[1] * sy + ty;
        pos[3 * i + 2] = c * z - s * x + tz;
        for (let k = 0; k < 3; k++) {
          lo[k] = Math.min(lo[k], pos[3 * i + k]);
          hi[k] = Math.max(hi[k], pos[3 * i + k]);
        }
      }
      const material = g.materials?.[p.material]?.pbrMetallicRoughness
        ?.baseColorFactor || [0.5, 0.5, 0.5, 1];
      const color = material
        .slice(0, 3)
        .map((v) => Math.round(255 * Math.pow(Math.max(0, v), 1 / 2.2)));
      batches.push({ pos, idx, color });
    }
  }
  if (!count || !valid()) throw Error("No triangles");
  const P = new Float32Array(
    batches.reduce((size, b) => Math.max(size, b.pos.length), 0),
  );
  const center = lo.map((v, i) => (v + hi[i]) / 2),
    radius = Math.max(...hi.map((v, i) => v - lo[i])) / 2 || 1;
  const canvas = document.createElement("canvas");
  canvas.className = "software-model-canvas";
  canvas.tabIndex = 0;
  canvas.setAttribute(
    "aria-label",
    "3D mesh preview. Drag or use arrows to rotate; scroll or plus/minus to zoom.",
  );
  canvas.setAttribute("role", "img");
  const tools = document.createElement("div");
  tools.className = "software-view-controls";
  for (const [txt, label, action] of [
    [
      "−",
      "Zoom out",
      () => {
        zoom = Math.max(0.5, zoom * 0.87);
        draw();
      },
    ],
    [
      "+",
      "Zoom in",
      () => {
        zoom = Math.min(2.8, zoom * 1.15);
        draw();
      },
    ],
    [
      "Reset",
      "Reset view",
      () => {
        yaw = initialYaw;
        pitch = initialPitch;
        zoom = 1;
        draw();
      },
    ],
  ]) {
    const b = document.createElement("button");
    b.textContent = txt;
    b.title = label;
    b.setAttribute("aria-label", label);
    b.onclick = action;
    tools.append(b);
  }
  const c = canvas.getContext("2d", { alpha: false, willReadFrequently: true });
  if (!c) throw Error("Canvas unavailable");
  let yaw = initialYaw,
    pitch = initialPitch,
    zoom = 1,
    drag = null,
    width = 1,
    height = 1,
    ratio = Math.min(devicePixelRatio, 2);
  // Orthographic projection keeps depth linear across each face. Per-pixel depth
  // avoids painting large hull triangles over nearby railings and parked aircraft.
  let image, depth;
  function rasterize(w, h) {
    if (image?.width !== w || image.height !== h) {
      image = c.createImageData(w, h);
      depth = new Float32Array(w * h);
    }
    depth.fill(-Infinity);
    const pixels = image.data;
    pixels.fill(255);
    const cy = Math.cos(yaw),
      sy = Math.sin(yaw),
      cp = Math.cos(pitch),
      sp = Math.sin(pitch);
    const scale =
      (Math.min(w * 0.45, h * (pose ? 0.435 : 0.55)) * zoom) / radius;
    for (const { pos, idx, color } of batches) {
      for (let i = 0; i < pos.length / 3; i++) {
        const x = pos[i * 3] - center[0],
          y = pos[i * 3 + 1] - center[1],
          z = pos[i * 3 + 2] - center[2];
        const forward = z * cy - x * sy;
        P[i * 3] = w / 2 + (x * cy + z * sy) * scale;
        P[i * 3 + 1] = h / 2 - (y * cp - forward * sp) * scale;
        P[i * 3 + 2] = (y * sp + forward * cp) * scale;
      }
      for (let i = 0; i < idx.length; i += 3) {
        const a = idx[i] * 3,
          b = idx[i + 1] * 3,
          d = idx[i + 2] * 3;
        const x = P[a],
          y = P[a + 1],
          z = P[a + 2];
        const ux = P[b] - x,
          uy = P[b + 1] - y,
          uz = P[b + 2] - z;
        const vx = P[d] - x,
          vy = P[d + 1] - y,
          vz = P[d + 2] - z;
        const nz = ux * vy - uy * vx;
        if (Math.abs(nz) < 0.001) continue;
        const left = Math.max(0, Math.ceil(Math.min(x, P[b], P[d]))),
          right = Math.min(w - 1, Math.floor(Math.max(x, P[b], P[d])));
        const top = Math.max(0, Math.ceil(Math.min(y, P[b + 1], P[d + 1]))),
          bottom = Math.min(h - 1, Math.floor(Math.max(y, P[b + 1], P[d + 1])));
        if (left > right || top > bottom) continue;
        const nx = uy * vz - uz * vy,
          ny = uz * vx - ux * vz;
        const intensity =
          0.55 +
          0.6 *
            Math.abs(
              (-0.4 * nx - 0.65 * ny + 0.64 * nz) /
                Math.sqrt(nx * nx + ny * ny + nz * nz),
            );
        for (let j = top; j <= bottom; j++)
          for (let k = left; k <= right; k++) {
            const u = ((k - x) * vy - (j - y) * vx) / nz,
              v = ((j - y) * ux - (k - x) * uy) / nz;
            if (u < 0 || v < 0 || u + v > 1) continue;
            const t = z + u * uz + v * vz,
              offset = j * w + k;
            if (t <= depth[offset]) continue;
            depth[offset] = t;
            for (let channel = 0; channel < 3; channel++)
              pixels[offset * 4 + channel] = color[channel] * intensity + 10;
          }
      }
    }
    c.putImageData(image, 0, 0);
  }
  let pending = false;
  function draw() {
    if (!pending) {
      pending = true;
      requestAnimationFrame(paint);
    }
  }
  function paint() {
    pending = false;
    if (!canvas.isConnected) return;
    const r = stage.getBoundingClientRect();
    if (!r.width || !r.height) return;
    width = r.width;
    height = r.height;
    const density = Math.min(ratio, Math.sqrt(2000000 / (width * height)));
    let w = Math.max(1, Math.round(width * density)),
      h = Math.max(1, Math.round(height * density));
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
    rasterize(w, h);
  }
  function clamp(v, a, b) {
    return Math.min(b, Math.max(a, v));
  }
  const touches = new Map();
  let pinch;
  const separation = () => {
    const [a, b] = touches.values();
    return Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY) || 1;
  };
  canvas.addEventListener("pointerdown", (e) => {
    if (e.button !== 0) return;
    canvas.setPointerCapture(e.pointerId);
    touches.set(e.pointerId, e);
    if (touches.size === 2) pinch = separation();
    drag = { x: e.clientX, y: e.clientY, yaw, pitch };
    canvas.classList.add("dragging");
  });
  canvas.addEventListener("pointermove", (e) => {
    if (!drag || !touches.has(e.pointerId)) return;
    touches.set(e.pointerId, e);
    if (touches.size >= 2) {
      const d = separation();
      zoom = clamp((zoom * d) / pinch, 0.5, 2.8);
      pinch = d;
      draw();
      return;
    }
    yaw = drag.yaw + (e.clientX - drag.x) * 0.008;
    pitch = clamp(drag.pitch + (e.clientY - drag.y) * 0.008, -1.45, 1.45);
    draw();
  });
  function end(e) {
    touches.delete(e.pointerId);
    drag = null;
    canvas.classList.remove("dragging");
  }
  canvas.addEventListener("pointerup", end);
  canvas.addEventListener("pointercancel", end);
  canvas.addEventListener("lostpointercapture", end);
  canvas.addEventListener(
    "wheel",
    (e) => {
      e.preventDefault();
      zoom = clamp(zoom * Math.exp(-e.deltaY * 0.001), 0.5, 2.8);
      draw();
    },
    { passive: false },
  );
  canvas.addEventListener("keydown", (e) => {
    let key = e.key;
    if (
      ![
        "ArrowLeft",
        "ArrowRight",
        "ArrowUp",
        "ArrowDown",
        "+",
        "-",
        "=",
      ].includes(key)
    )
      return;
    e.preventDefault();
    if (key === "ArrowLeft") yaw -= 0.12;
    if (key === "ArrowRight") yaw += 0.12;
    if (key === "ArrowUp") pitch = clamp(pitch - 0.12, -1.45, 1.45);
    if (key === "ArrowDown") pitch = clamp(pitch + 0.12, -1.45, 1.45);
    if (key === "+" || key === "=") zoom = clamp(zoom * 1.15, 0.5, 2.8);
    if (key === "-") zoom = clamp(zoom * 0.87, 0.5, 2.8);
    draw();
  });
  if (!valid()) return;
  stage.replaceChildren(canvas);
  paint();
  const ro = new ResizeObserver(() => {
    if (!canvas.isConnected) ro.disconnect();
    else if (width !== stage.clientWidth || height !== stage.clientHeight)
      draw();
  });
  ro.observe(stage);
  const mo = new MutationObserver(() => {
    if (!canvas.isConnected) {
      ro.disconnect();
      mo.disconnect();
    }
  });
  mo.observe(stage, { childList: true });
  onStatus("Software 3D · untextured");
  return tools;
}
