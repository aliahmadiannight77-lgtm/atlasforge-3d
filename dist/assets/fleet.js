// Keep the original naval route for carrier bookmarks and SDK clients.
export const isVessel = (model) =>
  model?.fleet ||
  ["naval", "patrol-vessels", "submarines"].includes(model?.category);
const labels = {
  Drive: "Drive",
  Elevate: "Raise launcher",
  Launch: "Launch effect",
  Underway: "Cruise",
  Propellers: "Spin props",
  Radar: "Rotate radar",
  Jet: "Launch jet",
  Drone: "Launch drone",
  Helicopter: "Lift off",
  Missile: "Missile effect",
};
let paths;
export function fleetControls(mv, viewer, status, id, ground = false) {
  const lincoln = id === "atlas-ocean-gallery";
  const hasJet = mv.availableAnimations.includes("Jet");
  if (hasJet)
    paths ??= fetch(new URL("./flight-paths.json", import.meta.url))
      .then((r) => (r.ok ? r.json() : null))
      .catch(() => null);
  let raf;
  function follow(path) {
    if (!mv.isConnected || current?.dataset.clip !== "Jet") return;
    const u =
      Math.min(1, mv.currentTime / (mv.duration || 9.4)) * (path.length - 1);
    const i = Math.min(Math.floor(u), path.length - 2);
    const [x, y, z] = path[i].map((v, k) => v + (path[i + 1][k] - v) * (u - i));
    mv.cameraTarget = `${x}m ${y + 0.55}m ${z - 1.4}m`;
    mv.jumpCameraToGoal();
    if (!mv.paused) raf = requestAnimationFrame(() => follow(path));
  }
  function wide() {
    mv.cameraTarget = "auto auto auto";
    mv.cameraOrbit = "120deg 64deg 108%";
    mv.jumpCameraToGoal();
  }
  const group = document.createElement("div");
  group.className = "fleetControls";
  group.setAttribute("role", "group");
  group.setAttribute(
    "aria-label",
    ground ? "Vehicle animation previews" : "Ship animation previews",
  );
  viewer.querySelector(".bar").before(group);
  let current = null;
  const pause = document.createElement("button");
  const speed = document.createElement("button");
  if (ground) {
    pause.className = speed.className = "btn";
    pause.disabled = true;
    pause.textContent = "Pause";
    pause.dataset.transport = "pause";
    speed.textContent = "Speed 1×";
    speed.dataset.transport = "speed";
    speed.onclick = () => {
      mv.timeScale = mv.timeScale === 1 ? 1.5 : mv.timeScale === 1.5 ? 0.5 : 1;
      speed.textContent = "Speed " + mv.timeScale + "×";
    };
    pause.onclick = () => {
      if (!current) return;
      if (mv.paused) {
        mv.play(current.dataset.clip === "Launch" ? { repetitions: 1 } : {});
        pause.textContent = "Pause";
        status(labels[current.dataset.clip]);
      } else {
        mv.pause();
        pause.textContent = "Resume";
        status("Animation paused");
      }
    };
  }
  mv.animationCrossfadeDuration = 0;
  if (ground) mv.maxCameraOrbit = "auto auto 100m";
  mv.minCameraOrbit = "auto auto 3%";
  const stop = () => {
    cancelAnimationFrame(raf);
    pause.disabled = true;
    pause.textContent = "Pause";
    if (current?.dataset.clip === "Jet") wide();
    if (ground && current) {
      mv.cameraTarget = "auto auto auto";
      mv.fieldOfView = "auto";
      mv.cameraOrbit = "-131deg 66deg 100%";
    }
    mv.pause();
    mv.currentTime = 0;
    current?.setAttribute("aria-pressed", "false");
    current = null;
    status("Drag to rotate · Pinch or scroll to zoom");
  };
  mv.addEventListener("finished", stop);
  for (const clip of mv.availableAnimations) {
    if (!labels[clip]) continue;
    const button = document.createElement("button");
    button.className = "btn";
    button.dataset.clip = clip;
    button.textContent = labels[clip];
    button.setAttribute("aria-pressed", "false");
    button.onclick = () => {
      const toggle = current === button;
      stop();
      if (toggle) return;
      current = button;
      button.setAttribute("aria-pressed", "true");
      mv.animationName = clip;
      const props = clip === "Propellers";
      mv.cameraTarget = props
        ? lincoln
          ? "0m -6m 133m"
          : id === "reef"
            ? "0m -11m 90m"
            : ["abyss", "ssn-virginia", "ssgn-ohio"].includes(id)
              ? "0m -3.5m 98m"
              : "0m -4m 92m"
        : "auto auto auto";
      mv.cameraOrbit = ground
        ? clip === "Launch"
          ? "-97deg 83deg 42m"
          : "-124deg 70deg 106%"
        : props
          ? lincoln
            ? "2deg 109deg 50m"
            : hasJet
              ? "5deg 110deg 36m"
              : id === "reef"
                ? "18deg 105deg 62m"
                : "9deg 106deg 42m"
          : clip === "Radar"
            ? "105deg 74deg 165m"
            : "120deg 64deg 108%";
      mv.fieldOfView = "auto";
      if (ground && clip === "Launch") {
        const high = ["aegis-field","citadel-sky"].includes(id);
        mv.cameraTarget = high ? "0m 9.8m -1.4m" : "0m 8.6m -2.3m";
        mv.fieldOfView = high ? "32deg" : "29deg";
      }
      mv.jumpCameraToGoal();
      mv.updateComplete.then(() => {
        if (current !== button) return;
        pause.disabled = false;
        mv.currentTime = 0;
        mv.play(
          ["Launch", "Jet", "Drone", "Missile", "Helicopter"].includes(clip)
            ? { repetitions: 1 }
            : {},
        );
        if (
          clip === "Jet" &&
          !matchMedia("(prefers-reduced-motion: reduce)").matches
        ) {
          paths.then((routes) => {
            if (current !== button || !routes?.[id]) return;
            mv.cameraOrbit = lincoln ? "-66deg 70deg 62m" : "-66deg 70deg 39m";
            cancelAnimationFrame(raf);
            follow(routes[id]);
          });
        }
        status(labels[clip] + " · tap again to stop");
      });
    };
    group.append(button);
  }
  if (ground) group.append(pause, speed);
  return stop;
}
