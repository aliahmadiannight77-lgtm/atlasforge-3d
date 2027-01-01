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
export function fleetControls(mv, viewer, status, lincoln) {
  const group = document.createElement("div");
  group.className = "fleetControls";
  group.setAttribute("role", "group");
  group.setAttribute("aria-label", "Ship animation previews");
  viewer.querySelector(".bar").before(group);
  let current = null;
  mv.animationCrossfadeDuration = 0;
  mv.minCameraOrbit = "auto auto 3%";
  const stop = () => {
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
          : "0m -4m 92m"
        : "auto auto auto";
      mv.cameraOrbit = props
        ? lincoln
          ? "2deg 109deg 50m"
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
        status(labels[clip] + " · tap again to stop");
      });
    };
    group.append(button);
  }
  return stop;
}
