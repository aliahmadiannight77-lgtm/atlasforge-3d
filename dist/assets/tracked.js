// Game-space, kinematic motion only. Travel is measured in scene units.
export function advance(a, input, seconds, limit = 56, terrain = null) {
  const throttle = Number(input.has("w")) - Number(input.has("s"));
  const steer = Number(input.has("a")) - Number(input.has("d"));
  let distance = 0;
  // Integrate bounded substeps so slow frames don't skip across the scene.
  for (let t = 0; t + 1e-10 < seconds; t += 1 / 120) {
    const dt = Math.min(1 / 120, seconds - t);
    const goal = throttle * (throttle < 0 ? 5 : 10);
    const delta = dt * (throttle && goal * a.speed >= 0 ? 7 : 14);
    a.speed += Math.max(-delta, Math.min(delta, goal - a.speed));
    a.yaw += steer * dt * 1.06;
    a.yaw = Math.atan2(Math.sin(a.yaw), Math.cos(a.yaw));
    const x = a.x + a.speed * Math.cos(a.yaw) * dt,
      z = a.z - a.speed * Math.sin(a.yaw) * dt;
    if (
      Math.abs(x) > limit ||
      Math.abs(z) > limit ||
      (terrain && !terrain(x, z))
    ) {
      a.speed = 0;
      continue;
    }
    a.x = x;
    a.z = z;
    distance += a.speed * dt;
  }
  return distance;
}
export function driver(page, active, play, pressed) {
  const root = page.querySelector("#drive"),
    keys = new Set(),
    touches = new Map();
  const signal = new AbortController(),
    opts = { signal: signal.signal };
  const stop = () => {
    keys.clear();
    touches.clear();
    const a = active();
    if (a) a.speed = 0;
    for (const b of root.children) b.classList.remove("pressed");
  };
  function down(k) {
    const a = active();
    if (!a?.turret || root.hidden || document.querySelector("dialog[open]"))
      return;
    if (!keys.size) play(true);
    if (!keys.has(k)) pressed(k);
    keys.add(k);
    root.querySelector("[data-drive=" + k + "]").classList.add("pressed");
  }
  function up(k) {
    keys.delete(k);
    root.querySelector("[data-drive=" + k + "]")?.classList.remove("pressed");
  }
  window.addEventListener(
    "keydown",
    (e) => {
      if (
        e.altKey ||
        e.ctrlKey ||
        e.metaKey ||
        e.target.closest(
          "input:not([type=range]),textarea,dialog,[contenteditable=true]",
        ) ||
        e.repeat
      )
        return;
      if (
        /^[wasdqef]$/i.test(e.key) &&
        !root.hidden &&
        !page.closest("[inert]")
      ) {
        e.preventDefault();
        down(e.key.toLowerCase());
      }
    },
    opts,
  );
  window.addEventListener(
    "keyup",
    (e) => {
      if (/^[wasdqef]$/i.test(e.key)) up(e.key.toLowerCase());
    },
    opts,
  );
  for (const btn of root.children) {
    btn.onpointerdown = (e) => {
      if (e.button) return;
      btn.setPointerCapture(e.pointerId);
      touches.set(e.pointerId, btn.dataset.drive);
      down(btn.dataset.drive);
    };
    btn.onlostpointercapture =
      btn.onpointerup =
      btn.onpointercancel =
        (e) => {
          const k = touches.get(e.pointerId);
          if (k) up(k);
          touches.delete(e.pointerId);
        };
    btn.onclick = (e) => {
      if (e.detail === 0 && !keys.has(btn.dataset.drive)) {
        down(btn.dataset.drive);
        up(btn.dataset.drive);
      }
    };
    btn.onkeydown = (e) => {
      if (e.key === " " || e.key === "Enter") e.preventDefault();
      if (e.key === " " || e.key === "Enter") down(btn.dataset.drive);
    };
    btn.onkeyup = () => up(btn.dataset.drive);
  }
  window.addEventListener("blur", stop, opts);
  document.addEventListener("visibilitychange", stop, opts);
  document.addEventListener(
    "focusin",
    (e) => {
      if (e.target.closest("dialog")) stop();
    },
    opts,
  );
  return { keys, stop, dispose: () => signal.abort() };
}
