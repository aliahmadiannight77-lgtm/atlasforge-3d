import { fleetControls } from "./fleet.js";
let webgl;
function supportsGL() {
  if (webgl === undefined) {
    const gl = document.createElement("canvas").getContext("webgl2");
    webgl = !!gl;
    gl?.getExtension("WEBGL_lose_context")?.loseContext();
  }
  return webgl;
}
export function mount(stage, m, interactive, ar) {
  const viewer = stage.parentElement;
  // Match each model’s forward axis in both renderers.
  const pose = m.motion
    ? [-131, 66]
    : m.exhibit && m.category === "aircraft"
      ? [-151, 54]
      : m.tracked
        ? [34, 71]
        : {
            "atlas-ocean-gallery": [128, 69],
            kheibar: [11, 84],
            bastion: [32, 72],
            mule: [32, 70],
            dune: [33, 69],
            summit: [16, 57],
            vector: [22, 62],
            haven: [22, 62],
            hauler: [24, 71],
            forge: [28, 73],
            echo: [28, 73],
            reef: [124, 68],
            abyss: [111, 70],
            atlas: [42, 68],
            swift: [51, 65],
            osprey: [26, 72],
          }[m.id];
  const status = (s) => {
    if (interactive) viewer.querySelector("[role=status]").textContent = s;
  };
  const control = (k) => viewer.querySelector(`[data-control="${k}"]`);
  const camera = ["out", "in", "reset"];
  function controls(fn) {
    if (interactive)
      camera.forEach((k, i) => {
        const btn = control(k);
        btn.disabled = !fn;
        btn.onclick = fn ? () => fn(i) : null;
      });
  }
  if (interactive) {
    const full = control("full");
    full.onclick = async () => {
      if (document.fullscreenElement) return document.exitFullscreen();
      try {
        await viewer.requestFullscreen();
      } catch {
        const overlay = document.createElement("dialog");
        overlay.className = "expanded";
        viewer.before(overlay);
        overlay.append(viewer);
        overlay.showModal();
        full.onclick = () => overlay.close();
        overlay.onclose = () => {
          overlay.replaceWith(viewer);
          full.onclick = expand;
          full.focus();
        };
      }
    };
    const expand = full.onclick;
  }
  let token = 0;
  async function load() {
    const id = ++token,
      valid = () => id === token && stage.isConnected;
    controls(null);
    status("Loading GLB…");
    stage.replaceChildren();
    stage.setAttribute("aria-busy", "true");
    function ready() {
      stage.setAttribute("aria-busy", "false");
    }
    function still() {
      if (!valid() || !m.poster) return false;
      const image = document.createElement("img");
      image.src = m.poster;
      image.alt = m.name + " actual 3D render";
      image.style.cssText =
        "width:100%;height:100%;object-fit:contain;display:block";
      stage.replaceChildren(image);
      ready();
      status("Static render · Download GLB for 3D");
      return true;
    }
    async function software() {
      if (!valid()) return;
      if ((!interactive || m.triangles > 160000) && still()) return;
      try {
        const { createSoftwarePreview } =
          await import("./software-preview-white-v012.js");
        if (!valid()) return;
        const tools = await createSoftwarePreview(
          m.file,
          stage,
          status,
          valid,
          pose,
        );
        if (valid()) {
          controls((i) => tools.children[i].click());
          ready();
          if (interactive && m.motion)
            status("Static view · Animation requires WebGL 2");
        }
      } catch {
        if (!valid()) return;
        if (still()) return;
        ready();
        const msg = document.createElement("div");
        msg.textContent = interactive
          ? "Could not load this model. "
          : "Open model to retry";
        if (interactive) {
          const retry = document.createElement("button");
          retry.className = "btn";
          retry.textContent = "Retry";
          retry.onclick = load;
          msg.append(retry);
        }
        stage.replaceChildren(msg);
        status("Preview unavailable");
      }
    }
    try {
      if (!supportsGL()) return software();
      await import("./vendor/model-viewer.min.js");
      if (!valid()) return;
      const mv = document.createElement("model-viewer");
      const orbit =
        m.id === "atlas-ocean-gallery"
          ? "128deg 69deg 88%"
          : m.category === "display-props" && m.exhibit
            ? "-105deg 68deg 84%"
            : pose
              ? `${pose[0]}deg ${pose[1]}deg 100%`
              : m.fleet
                ? "121deg 65deg 94%"
                : m.category === "naval"
                  ? "56deg 68deg 101%"
                  : "-134deg 62deg 91%";
      if (ar) {
        mv.setAttribute("ar", "");
        mv.setAttribute("ar-modes", "webxr scene-viewer quick-look");
        const hidden = document.createElement("button");
        hidden.slot = "ar-button";
        hidden.hidden = true;
        mv.append(hidden);
        ar.onclick = async () => {
          try {
            await mv.activateAR();
          } catch {
            status("AR could not start on this device.");
          }
        };
        mv.addEventListener("ar-status", (event) => {
          if (event.detail.status === "failed")
            status("AR could not start on this device.");
        });
      }
      mv.alt = m.name;
      if (m.poster) mv.poster = m.poster;
      mv.cameraOrbit = orbit;
      mv.interactionPrompt = "none";
      mv.shadowIntensity = 0.65;
      mv.environmentImage = "neutral";
      mv.cameraControls = interactive;
      mv.touchAction = "pan-y";
      mv.addEventListener(
        "load",
        () => {
          if (!valid() || !mv.isConnected) return;
          ready();
          if (ar) ar.hidden = !mv.canActivateAR;
          const stop =
            interactive && (m.fleet || m.motion)
              ? fleetControls(mv, viewer, status, m.id, m.motion)
              : null;
          const angles = viewer.querySelector("#angles");
          if (angles) {
            angles.hidden = false;
            mv.minCameraOrbit = "auto auto 3%";
            function closeup(target, orbit) {
              stop?.();
              mv.cameraTarget = target;
              mv.cameraOrbit = orbit;
              mv.fieldOfView = "35deg";
              mv.jumpCameraToGoal();
            }
            const lincoln = m.id === "atlas-ocean-gallery";
            const ramp = ["queen-elizabeth", "kuznetsov"].includes(m.id);
            const deck = () =>
              lincoln
                ? closeup("0m 16m -38m", "-28deg 67deg 91m")
                : closeup(
                    ramp ? "-5m 11m -46m" : "0m 11m -46m",
                    "-28deg 68deg 68m",
                  );
            angles.querySelector("#deck").onclick = deck;
            angles.querySelector("#stern").onclick = () =>
              lincoln
                ? closeup("0m -6m 133m", "2deg 109deg 50m")
                : closeup("0m -4m 90m", "5deg 110deg 36m");
            const dusk = angles.querySelector("#runway");
            dusk.onclick = () => {
              const dim = dusk.getAttribute("aria-pressed") !== "true";
              dusk.setAttribute("aria-pressed", String(dim));
              mv.exposure = dim ? 0.26 : 1;
              if (dim && mv.paused) deck();
            };
          }
          status("Drag to rotate · Pinch or scroll to zoom");
          controls((i) => {
            if (i === 2) {
              stop?.();
              mv.exposure = 1;
              angles
                ?.querySelector("#runway")
                ?.setAttribute("aria-pressed", "false");
              mv.resetTurntableRotation();
              mv.cameraTarget = "auto auto auto";
              mv.cameraOrbit = orbit;
              mv.fieldOfView = "auto";
              mv.jumpCameraToGoal();
            } else mv.zoom(i ? 3 : -3);
          });
        },
        { once: true },
      );
      mv.addEventListener(
        "error",
        () => {
          if (valid()) {
            mv.remove();
            software();
          }
        },
        { once: true },
      );
      stage.append(mv);
      mv.src = m.file;
    } catch {
      await software();
    }
  }
  load();
}
