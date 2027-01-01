// Keep the original naval route for carrier bookmarks and SDK clients.
export const isVessel = (model) =>
  model?.fleet ||
  ["naval", "patrol-vessels", "submarines"].includes(model?.category);
const labels = {
  Underway: "Cruise",
  Propellers: "Spin props",
  Radar: "Rotate radar",
  Jet: "Launch jet",
  Drone: "Launch drone",
  Helicopter: "Lift off",
  Missile: "Missile effect",
};
let paths;
export function fleetControls(mv, viewer, status, id) {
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
  group.setAttribute("aria-label", "Ship animation previews");
  viewer.querySelector(".bar").before(group);
  let current = null;
  mv.animationCrossfadeDuration = 0;
  mv.minCameraOrbit = "auto auto 3%";
  const stop = () => {
    cancelAnimationFrame(raf);
    if (current?.dataset.clip === "Jet") wide();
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
      mv.cameraOrbit = props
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
      mv.jumpCameraToGoal();
      mv.updateComplete.then(() => {
        if (current !== button) return;
        mv.currentTime = 0;
        mv.play(
          ["Jet", "Drone", "Missile", "Helicopter"].includes(clip)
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
  return stop;
}
