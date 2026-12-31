import * as T from "./vendor/studio.min.js";

// Locate the end of the decorative tube in the model's own coordinate system.
// All ten tank artworks point toward local +X.
export function attachment(root) {
  root.updateWorldMatrix(true, true);
  const inverse = root.matrixWorld.clone().invert(),
    result = new T.Vector3(-Infinity, 0, 0);
  root.traverse((n) => {
    if (!n.isMesh) return;
    const transform = inverse.clone().multiply(n.matrixWorld),
      p = n.geometry.attributes.position;
    const v = new T.Vector3();
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i).applyMatrix4(transform);
      if (v.x > result.x) result.copy(v);
    }
  });
  result.z = 0;
  return result;
}

// Animate the visible barrel relative to its original vertex positions.
function barrel(a) {
  const parts = [];
  a.turret.traverse((n) => {
    if (!n.isMesh) return;
    const p = n.geometry.attributes.position,
      rest = [];
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i);
      if (
        x > a.tip.x * 0.48 &&
        Math.abs(p.getY(i) - a.tip.y) < 0.31 &&
        Math.abs(p.getZ(i)) < 0.32
      )
        rest.push([i, x]);
    }
    if (rest.length) parts.push({ p, rest });
  });
  return (offset) => {
    for (const { p, rest } of parts) {
      for (const [i, x] of rest) p.setX(i, x - offset);
      p.needsUpdate = true;
    }
  };
}
function cloudTexture() {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext("2d");
  let seed = 68;
  for (let j = 0; j < 68; j++) {
    seed = (seed * 16807) % 2147483647;
    let t = seed / 2147483647,
      r = 11 + 17 * t,
      x = 64 + 36 * t * Math.cos(j * 2.39),
      y = 64 + 36 * t * Math.sin(j * 2.39);
    let g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, "#ffffff75");
    g.addColorStop(1, "#ffffff00");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 128, 128);
  }
  return new T.CanvasTexture(canvas);
}
export function arcade(scene, ground, report, camera) {
  const pool = [],
    holders = new T.Group(),
    tex = cloudTexture(),
    quad = new T.PlaneGeometry(1, 1);
  scene.add(holders);
  const materials = [];
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let cooldown = 0,
    total = 0;
  function puff(color) {
    const material = new T.MeshBasicMaterial({
      color,
      map: tex,
      transparent: true,
      depthWrite: false,
      toneMapped: false,
    });
    const plane = new T.Mesh(quad, material);
    holders.add(plane);
    materials.push(material);
    return plane;
  }
  function show(m, origin, x, y, z, width, height, opacity, angle = 0) {
    m.visible = opacity > 0.008;
    if (!m.visible) return;
    m.position.set(origin.x + x, origin.y + y, origin.z + z);
    m.scale.set(width, height, 1);
    m.quaternion.copy(camera.quaternion);
    m.rotateZ(angle);
    m.material.opacity = opacity;
  }
  function fire(a) {
    if (cooldown > 0 || !a?.tip) return;
    let f = pool.find((f) => !f.live);
    if (!f) {
      const group = (n, c) => Array.from({ length: n }, () => puff(c));
      f = {
        flame: group(8, 0xffa029),
        core: group(5, 0xfff8d7),
        smoke: group(10, 0xaaa79c),
        dust: group(10, 0xc3ac88),
        impact: group(10, 0xd4b992),
        trail: group(5, 0xffdc8e),
      };
      pool.push(f);
    }
    a.turret.rotation.y = (a.turretAngle * Math.PI) / 180;
    a.turret.updateWorldMatrix(true, false);
    f.origin = a.tip.clone().applyMatrix4(a.turret.matrixWorld);
    f.dir = new T.Vector3(1, 0, 0).transformDirection(a.turret.matrixWorld);
    f.scale = Math.max(0.35, a.scale);
    f.age = 0;
    f.live = true;
    f.hit = null;
    f.base = a.group.position.clone();
    f.kick = a.kick ??= barrel(a);
    cooldown = 0.82;
    update(0);
    report(++total);
  }
  function update(dt) {
    cooldown = Math.max(0, cooldown - dt);
    for (const f of pool) {
      if (!f.live) continue;
      const t = (f.age += dt),
        s = f.scale,
        o = f.origin,
        d = f.dir;
      if (f.kick) {
        f.kick(
          reduced
            ? 0
            : 0.32 * Math.min(1, t * 21) * Math.max(0, 1 - t / 0.43) ** 2,
        );
        if (t >= 0.43) f.kick = null;
      }
      const flash = Math.max(0, 1 - t / 0.17) * (reduced ? 0.36 : 1);
      for (const [j, m] of f.flame.entries()) {
        const l = s * (0.38 + j * 0.37),
          w = s * (2.18 - j * 0.198),
          b = Math.sin(j * 6.86) * 0.23;
        show(m, o, d.x * l, b, d.z * l, w, w * 0.93, flash * 0.9, j);
        if (j < 5)
          show(
            f.core[j],
            o,
            d.x * l,
            b * 0.3,
            d.z * l,
            w * 0.61,
            w * 0.58,
            flash * 1.6,
            j,
          );
      }
      for (let i = 0; i < 10; i++) {
        const a = i * 2.4,
          r = Math.sqrt(t) * s * (1 + i * 0.24),
          v = t * (1.9 + i * 0.51) * s;
        const width = s * (0.48 + Math.sqrt(t) * (2.2 + i * 0.19));
        show(
          f.smoke[i],
          o,
          d.x * v + Math.sin(a) * r + t * 0.67,
          t * (0.95 + i * 0.16) + 0.28 * r * Math.sin(i),
          d.z * v + Math.cos(a) * r,
          width,
          width * 0.92,
          Math.min(0.57, t * 4) * (1 - t / 2.5),
          a + t * 0.41,
        );
        const step = s * (1.7 + Math.sqrt(t) * 3.1);
        show(
          f.dust[i],
          f.base,
          Math.cos(a) * step,
          0.24 + t * 0.59,
          Math.sin(a) * step,
          width * 1.53,
          width * 0.7,
          Math.min(0.36, t * 3) * (1 - t / 1.53),
          a,
        );
      }
      // Stylized tracer and terrain-only impact, independent of the model type.
      const pos = (u) =>
        o
          .clone()
          .addScaledVector(d, u * 48)
          .add(new T.Vector3(0, 2 * u - 5 * u * u, 0));
      const p = pos(t),
        h = ground(p.x, p.z);
      if (!f.hit && (p.y < h + 0.1 || t > 3)) {
        f.hit = p;
        f.hit.y = h;
        f.at = t;
      }
      f.trail.forEach((m, j) =>
        show(
          m,
          pos(Math.max(0, t - j * 0.006)),
          0,
          0,
          0,
          0.26,
          0.23,
          f.hit ? 0 : 0.95 - j * 0.14,
        ),
      );
      for (let i = 0; i < 10; i++) {
        const m = f.impact[i];
        if (!f.hit) {
          m.visible = false;
          continue;
        }
        const u = t - f.at,
          r = (i + 1) * 0.52 * Math.sqrt(u);
        m.material.color.set(f.hit.y === 0 ? 0xcdeaff : 0xb79b78);
        show(
          m,
          f.hit,
          Math.cos(i * 2.4) * r,
          (1 + i * 0.37) * Math.sqrt(u),
          Math.sin(i * 2.4) * r,
          1 + 2 * u,
          1.3 + 3 * u,
          0.81 * (1 - u / 1.28),
          i,
        );
      }
      if (f.hit && t > Math.max(2.51, f.at + 1.3)) f.live = false;
    }
  }
  return {
    fire,
    update,
    get reloading() {
      return cooldown > 0;
    },
    reset() {
      total = 0;
      cooldown = 0;
      pool.forEach((f) => {
        f.kick?.(0);
        f.live = false;
      });
      holders.children.forEach((n) => (n.visible = false));
    },
    dispose() {
      quad.dispose();
      tex.dispose();
      materials.forEach((m) => m.dispose());
      scene.remove(holders);
    },
  };
}

// Optional synthesized effects, created only after a user gesture.
export function soundEffects() {
  let context, buffer;
  return {
    enable() {
      if (!window.AudioContext) return false;
      context ??= new AudioContext();
      context.resume().catch(() => {});
      if (!buffer) {
        buffer = context.createBuffer(
          1,
          Math.floor(context.sampleRate * 1.35),
          context.sampleRate,
        );
        const samples = buffer.getChannelData(0);
        let bass = 0,
          rumble = 0;
        for (let i = 0; i < samples.length; i++) {
          const t = i / context.sampleRate,
            v = Math.random() * 2 - 1;
          bass += 0.07 * (v - bass);
          rumble += 0.016 * (bass - rumble);
          samples[i] =
            Math.tanh(
              (v * 0.53 * Math.exp(-t * 79) +
                bass * 2.7 * Math.exp(-t * 11) +
                rumble * 4.8 * Math.exp(-t * 3.7)) *
                Math.min(1, t * 1200),
            ) * 0.42;
        }
      }
      return true;
    },
    play() {
      if (!buffer || context.state === "closed") return;
      const src = context.createBufferSource();
      src.buffer = buffer;
      src.playbackRate.value = 0.94 + Math.random() * 0.1;
      src.connect(context.destination);
      src.start();
    },
    dispose() {
      context?.close().catch(() => {});
    },
  };
}
