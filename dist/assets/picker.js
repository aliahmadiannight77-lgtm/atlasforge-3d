import { icon } from "./icons.js";
// Retain native controls for values, form semantics, screen readers and fallback.
export function installPickers() {
  if (!window.HTMLDialogElement) return;
  const sheet = document.createElement("dialog");
  sheet.className = "picker";
  sheet.setAttribute("aria-labelledby", "pickerTitle");
  sheet.innerHTML = `<div class="pickTop"><i>${icon("panel")}</i><h2 id="pickerTitle"></h2><button aria-label="Close options">${icon("close")}</button></div>
 <input type="search" placeholder="Filter options…" aria-label="Filter options">
 <div class="pickList"></div><p role="status" hidden>No matching options</p>`;
  document.body.append(sheet);
  const get = (q) => sheet.querySelector(q),
    filter = get("input"),
    list = get(".pickList");
  get("button").onclick = () => sheet.close();
  for (const d of [
    sheet,
    document.querySelector('dialog[aria-label="Search registry"]'),
  ]) {
    d.addEventListener("click", (e) => {
      if (e.target !== d) return;
      const r = d.getBoundingClientRect();
      if (
        e.clientX < r.left ||
        e.clientX > r.right ||
        e.clientY < r.top ||
        e.clientY > r.bottom
      )
        d.close();
    });
  }
  const visible = () =>
    Array.from(list.querySelectorAll("button:not([hidden]):enabled"));
  filter.oninput = () => {
    for (const b of list.children)
      b.hidden = !b.textContent
        .toLowerCase()
        .includes(filter.value.trim().toLowerCase());
    get("p").hidden = visible().length > 0;
    list.scrollTop = 0;
  };
  function open(s) {
    if (sheet.open || s.disabled || s.multiple || s.size > 1) return;
    s.focus({ preventScroll: true });
    get("h2").textContent =
      s.getAttribute("aria-label") ||
      s.labels?.[0]?.firstChild?.textContent.trim() ||
      "Choose an option";
    list.replaceChildren();
    for (const opt of s.options) {
      if (opt.hidden) continue;
      const b = document.createElement("button");
      b.type = "button";
      const swatch = {
        Sea: "#247692",
        Ocean: "#247692",
        World: "#28ac85",
        Meadow: "#739154",
        Dunes: "#dcb376",
        Apron: "#949990",
        Runway: "#414851",
        Road: "#68695e",
        Ridge: "#81786a",
        Desert: "#e0ae6b",
        Daylight: "#73c2fa",
        "Golden hour": "#f5a447",
        Night: "#233870",
        Rain: "#5d87ad",
        Storm: "#474b61",
        Fog: "#bec5c9",
        Clear: "#58b8e3",
      }[opt.label];
      if (swatch) b.style.setProperty("--swatch", swatch);
      b.disabled = opt.disabled;
      b.setAttribute("aria-pressed", opt.selected);
      const span = document.createElement("span");
      span.textContent = opt.label;
      if (opt.parentElement.tagName === "OPTGROUP") {
        const prefix = document.createElement("small");
        prefix.textContent = opt.parentElement.label;
        prefix.className = "optionDomain";
        span.prepend(prefix);
      }
      b.append(span);
      if (opt.selected) b.insertAdjacentHTML("beforeend", icon("check"));
      b.onclick = () => {
        sheet.close();
        if (!s.isConnected || s.selectedIndex === opt.index) return;
        s.selectedIndex = opt.index;
        for (const type of ["input", "change"])
          s.dispatchEvent(new Event(type, { bubbles: true }));
      };
      list.append(b);
    }
    filter.value = "";
    filter.hidden = list.children.length < 8;
    get("p").hidden = true;
    sheet.showModal();
    const selected = list.querySelector("[aria-pressed=true]") || visible()[0];
    if (!filter.hidden && matchMedia("(pointer:fine)").matches) filter.focus();
    else selected?.focus({ preventScroll: true });
    selected?.scrollIntoView({ block: "nearest" });
  }
  sheet.onkeydown = (e) => {
    if (e.key === "Escape") {
      e.preventDefault();
      sheet.close();
      return;
    }
    const rows = visible(),
      i = rows.indexOf(e.target);
    if (e.target === filter && e.key === "Enter") {
      e.preventDefault();
      rows[0]?.click();
      return;
    }
    if (
      ["ArrowUp", "ArrowDown", "Home", "End"].includes(e.key) &&
      rows.length
    ) {
      if (e.target === filter && ["Home", "End"].includes(e.key)) return;
      e.preventDefault();
      const k =
        e.key === "Home"
          ? 0
          : e.key === "End"
            ? rows.length - 1
            : e.key === "ArrowDown"
              ? i + 1
              : i < 0
                ? -1
                : i - 1;
      rows[(k + rows.length) % rows.length].focus();
    }
  };
  const eligible = (e) =>
    e.target instanceof HTMLSelectElement &&
    !e.target.disabled &&
    !e.target.multiple &&
    e.target.size <= 1;
  document.addEventListener(
    "mousedown",
    (e) => {
      if (eligible(e) && !e.button) {
        e.preventDefault();
        e.target.focus({ preventScroll: true });
      }
    },
    true,
  );
  document.addEventListener(
    "click",
    (e) => {
      if (eligible(e)) {
        e.preventDefault();
        open(e.target);
      }
    },
    true,
  );
  document.addEventListener(
    "keydown",
    (e) => {
      if (eligible(e) && ["Enter", " ", "F4"].includes(e.key)) {
        e.preventDefault();
        open(e.target);
      }
      if (sheet.open && (e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k")
        sheet.close();
    },
    true,
  );
  window.addEventListener("hashchange", () => {
    if (sheet.open) sheet.close();
  });
}
