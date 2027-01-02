// Display hierarchy only. SDK category IDs and bookmarked URLs stay stable.
export const domains = [
  [
    "air",
    "Aviation",
    "plane",
    ["aircraft", "helicopters", "airlift", "uncrewed-aircraft"],
  ],
  [
    "sea",
    "Naval",
    "ship",
    [
      "naval",
      "drone-carriers",
      "destroyers",
      "cruisers",
      "frigates",
      "patrol-vessels",
      "submarines",
      "support-ships",
      "commercial-ships",
    ],
  ],
  [
    "land",
    "Ground",
    "truck",
    ["armor", "vehicles", "civilian-vehicles", "engineering-vehicles", "soldiers"],
  ],
  [
    "defense",
    "Defense",
    "radar",
    ["launch-props", "mobile-radar", "display-props"],
  ],
  [
    "sites",
    "Infrastructure",
    "building",
    ["facilities", "airfield-structures", "rail-logistics", "field-medicine"],
  ],
].map(([id, name, icon, ids]) => ({
  id,
  name,
  icon,
  ids,
  path: "domain/" + id,
}));
export const parentOf = (id) => domains.find((d) => d.ids.includes(id));
export function options(categories, prefix = "") {
  return domains
    .map(
      (d) =>
        `<optgroup label="${d.name}"><option value="${d.path}">All ${d.name}</option>${d.ids.map((id) => `<option value="${prefix + id}">${categories.find((c) => c.id === id)?.name || id}</option>`).join("")}</optgroup>`,
    )
    .join("");
}
