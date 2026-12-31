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

// Short-lived, cartoon projectiles. Distances and time are game units.
export function arcade(scene, ground, report) {
  const pool = [];
  const ball = new T.SphereGeometry(1, 12, 8);
  const glow = new T.MeshBasicMaterial({
    color: 0xff9b23,
    transparent: true,
    opacity: 0.56,
    depthWrite: false,
  });
  const core = new T.MeshBasicMaterial({ color: 0xffeb9f });
  const holders = new T.Group();
  scene.add(holders);
  let cooldown = 0,
    total = 0;
  function sphere(material) {
    const mesh = new T.Mesh(ball, material);
    holders.add(mesh);
    return mesh;
  }
  function fire(a) {
    if (cooldown > 0 || !a?.tip) return;
    let fx = pool.find((f) => !f.live);
    if (!fx) {
      fx = {
        shot: sphere(core),
        burst: sphere(glow),
        trail: Array.from({ length: 6 }, () => sphere(glow)),
      };
      pool.push(fx);
    }
    a.turret.rotation.y = (a.turretAngle * Math.PI) / 180;
    a.turret.updateWorldMatrix(true, false);
    fx.start = a.tip.clone().applyMatrix4(a.turret.matrixWorld);
    fx.dir = new T.Vector3(1, 0, 0).transformDirection(a.turret.matrixWorld);
    fx.scale = Math.max(0.4, a.scale);
    fx.age = 0;
    fx.live = true;
    fx.end = null;
    cooldown = 0.74;
    update(0);
    report(++total);
  }
  function update(dt) {
    cooldown = Math.max(0, cooldown - dt);
    for (const f of pool) {
      if (!f.live) continue;
      f.age += dt;
      const place = (mesh, t) => {
        mesh.position.copy(f.start).addScaledVector(f.dir, t * 27);
        mesh.position.y += 3.8 * t - 4.1 * t * t;
      };
      if (f.end !== null) {
        const t = (f.age - f.end) / 0.29;
        f.burst.scale.setScalar(Math.max(0, 1 - t) * 1.4);
        if (t >= 1) {
          f.burst.visible = false;
          f.live = false;
        }
        continue;
      }
      f.shot.visible = true;
      f.shot.scale.setScalar(0.23 * f.scale);
      place(f.shot, f.age);
      f.burst.visible = f.age < 0.25;
      f.burst.scale.setScalar(Math.max(0.01, 1 - f.age * 4) * 1.19 * f.scale);
      f.burst.position.copy(f.start);
      f.trail.forEach((m, j) => {
        let t = f.age - (j + 1) * 0.018;
        m.visible = t >= 0;
        m.scale.setScalar((0.26 - 0.034 * j) * f.scale);
        place(m, t);
      });
      const p = f.shot.position;
      if (p.y <= ground(p.x, p.z) + 0.15 || f.age > 2) {
        f.end = f.age;
        f.shot.visible = false;
        f.trail.forEach((m) => (m.visible = false));
        f.burst.position.copy(p);
        f.burst.visible = true;
        f.burst.scale.setScalar(1.34);
      }
    }
  }
  return {
    fire,
    update,
    get reloading() {
      return cooldown > 0;
    },
    get busy() {
      return pool.some((f) => f.live);
    },
    reset() {
      total = 0;
      cooldown = 0;
      pool.forEach((f) => (f.live = false));
      holders.children.forEach((n) => (n.visible = false));
    },
    dispose() {
      ball.dispose();
      core.dispose();
      glow.dispose();
      scene.remove(holders);
    },
  };
}
