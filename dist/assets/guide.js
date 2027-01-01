import { icon } from "./icons.js";
const block = (id, lang, text = "") =>
  `<div class="snippet"><div class="heading"><span>${lang === "shell" ? "Terminal" : "JavaScript"}</span><button data-copy="${id}">${icon("copy")} Copy</button></div><pre tabindex="0" data-language="${lang}" id="${id}">${text}</pre></div>`;
export function highlight(pre) {
  const source = pre.textContent;
  const shell = pre.dataset.language === "shell";
  const pattern = shell
    ? /^(npm|bun|yarn|pnpm)|\b(?:add|install)\b|https?:\/\/\S+|\.\/\S+/g
    : /\/\/[^\n]*|'[^']*'|\b(?:import|from|const|await|if|throw|new)\b|\w+(?=\()/g;
  pre.replaceChildren();
  let i = 0;
  for (const match of source.matchAll(pattern)) {
    const s = document.createElement("span"),
      v = match[0];
    s.className = v.startsWith("//")
      ? "comment"
      : /^(?:'|http|\.)/.test(v)
        ? "string"
        : source[match.index + v.length] === "(" || (match.index === 0 && shell)
          ? "fn"
          : "keyword";
    s.textContent = v;
    pre.append(source.slice(i, match.index), s);
    i = match.index + v.length;
  }
  pre.append(source.slice(i));
}
export const install = (
  v,
) => `<section class="install"><div class="heading"><h2>${icon("terminal")} Install the SDK</h2><a href="#api" class="link">API reference ${icon("arrow")}</a></div>
 <div class="row managers">${["npm", "pnpm", "yarn", "bun"].map((k) => `<button data-manager="${k}">${k}</button>`).join("")}</div>${block("command", "shell")}
 <p>Direct package URL · <a class="link" download href="downloads/atlasforge-3d-${v}.tgz">Download SDK v${v}</a></p></section>`;
export const example = (m) =>
  `<h2>Load ${m.name}</h2>${block(
    "usage",
    "js",
    `import { getModel, getModelUrl } from 'atlasforge-3d'

const base = 'https://atlasforge-3d.codebox-lab.workers.dev/'
const model = getModel('${m.id}')
const url = ${m.file.startsWith("variants/") ? "new URL('" + m.file + "', base).href" : "getModelUrl(model.id, base)"}

// Pass the URL to your GLB loader
console.log(url, model.license)`,
  )}`;
export function docs(path, v, models) {
  if (path === "changelog")
    return (
      `<h1>Changelog</h1><section class="panel"><h2>Registry interface</h2><p>Live model cards, responsive navigation and fullscreen inspection. </p></section>` +
      [
        [
          v,
          "Explore by domain",
          "Browse 23 collections in five groups. Eight new vehicle models include drive, launch, lift or radar animations in the WebGL viewer.",
        ],
        [
          "0.2.9",
          "Carrier lighting and motion",
          "Animated propellers on all 22 vessels, five upgraded carrier sterns, luminous deck markers and a camera that follows a single aircraft from parking through climb.",
        ],
        [
          "0.2.8",
          "Frigates",
          "Explore six animated frigates, including Alvand and HMS Richmond. Each model includes original, lite and detail meshes.",
        ],
        [
          "0.2.7",
          "Fleet preview",
          "13 new ships, dedicated maritime categories and animated library previews including Lincoln 0.6.0.",
        ],
        [
          "0.2.1",
          "Lincoln flight deck",
          "Lincoln 0.5.0 restores all 24 parking positions with the original Kestrel 07 R3 artwork.",
        ],
        [
          "0.2.0",
          "World builder",
          "Paint terrain, explore nine new aircraft and 39 display props, and inspect the new Lincoln with six Kestrel R3 aircraft and animated propellers. Tanks now have touch turret controls and arcade fire.",
        ],
        [
          "0.1.8",
          "Kestrel 07 R3",
          "The fighter now uses the R3 artwork in the library and Sandbox. The SDK keeps the f35-visual ID. Earlier packages retain their original downloads.",
        ],
        [
          "0.1.7",
          "Tracked series",
          "Ten original tanks with interactive driving and turret controls in Sandbox.",
        ],
        [
          "0.1.6",
          "USS Abraham Lincoln",
          "The naval collection now features the CVN-72 exterior study. The previous SDK archive still links to Meridian 07.",
        ],
        [
          "0.1.5",
          "Studio 09",
          "Ten new collections bring the catalog to 17 models. Explore Osprey, Swift, Atlas, Abyss, Reef, Echo, Forge, Hauler, Haven and Vector.",
        ],
        [
          "0.1.4",
          "Studio 08",
          "Added Summit, Dune, Mule, Bastion and Kheibar. All seven collections now include a downloadable GLB.",
        ],
        [
          "0.1.3",
          "Studio 07",
          "Kestrel 07 and Meridian 07 replace the original previews under their existing IDs. Earlier archives retain their original files.",
        ],
        [
          "0.1.2",
          "Atlas Ocean Gallery",
          "Added the fictional maritime exhibition vessel.",
        ],
        [
          "0.1.1",
          "First model",
          "Added the F-35-inspired exterior and interactive inspection.",
        ],
        [
          "0.1.0",
          "Catalog SDK",
          "Introduced seven collections and the JavaScript catalog API.",
        ],
      ]
        .map(
          ([n, title, text]) =>
            `<section class="panel"><small>SDK v${n} ${n === v ? "· Current" : ""}</small><h2>${title}</h2><p>${text}</p><a download class="link" href="downloads/atlasforge-3d-${n}.tgz">Download archive ${icon("download")}</a></section>`,
        )
        .join("")
    );
  if (path === "docs")
    return `<h1>Installation</h1><p>The JavaScript SDK includes catalog metadata. Model files load separately from the registry.</p>${install(v)}<h2>Local installation</h2><p>Run this command in your project with the downloaded archive in the same folder.</p>${block("local", "shell")}<h2>Check the installed version</h2><p>Run this example as an ES module. Expect version ${v} and ${models.length} records.</p>${block(
      "verify",
      "js",
      `import { version, models } from 'atlasforge-3d'
console.log(version, models.length)`,
    )}${example(models[0])}`;
  return `<h1>API reference</h1><p>JavaScript · ES modules · SDK v${v} · <a class="link" href="#docs">Installation</a></p>
 ${block(
   "filter",
   "js",
   `import { listModels } from 'atlasforge-3d'

const results = listModels({
  category: '${models[0].category}',
  query: '${models[0].id}'
})
console.log(results)`,
 )}
 <section class="panel">${[
   ["version", "SDK version string."],
   ["categories", "Array of collection IDs, names and descriptions."],
   [
     "models",
     "Array of model records including file paths, credits and checksums.",
   ],
   [
     "listModels({ category, query })",
     "Both filters are optional. Category matches an exact ID. Query searches names, IDs and descriptions without regard to case. Numeric queries match the permanent numericId exactly.",
   ],
   ["getModel(id)", "Returns a record by existing slug or permanent numeric ID (number or numeric string), or null."],
   [
     "getModelUrl(id, baseUrl)",
     "Resolves the file against an absolute base URL ending in /. Returns null for an unknown ID.",
   ],
 ]
   .map(([k, d]) => `<code>${k}</code><p>${d}</p>`)
   .join("")}</section>${example(models.at(-1))}`;
}
