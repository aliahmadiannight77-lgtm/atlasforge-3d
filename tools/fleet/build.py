"""Run from repo root with Python 3 and numpy."""

import json, hashlib
from pathlib import Path
from ships import specs, build
from frigates import register
from carrier import refit, camera_tracks

root = Path("dist")


def read(p):
    return json.loads(Path(p).read_text())


def compact(o):
    return json.dumps(o, separators=(",", ":"), ensure_ascii=False)


catalog = read("dist/catalog.json")
variants = read("dist/variants/index.json")
# Keep the registry version selected by the release build.
naval = next(c for c in catalog["categories"] if c["id"] == "naval")
naval.update(
    name="Aircraft carriers", description="Flight decks and carrier aviation studies."
)
extra = {
    "destroyers": "Destroyers",
    "cruisers": "Cruisers",
    "support-ships": "Support ships",
    "drone-carriers": "Drone carriers",
}
catalog["categories"] = [c for c in catalog["categories"] if c["id"] not in extra]
catalog["categories"][2:2] = [
    dict(id=k, name=v, description=v + " · animated maritime exterior studies.")
    for k, v in extra.items()
]
lin = catalog["models"][1]
assert lin["id"] == "atlas-ocean-gallery"


def write(path, data, stats):
    f = root / path
    f.parent.mkdir(exist_ok=True, parents=True)
    f.write_bytes(data)
    return dict(
        file=path, sizeBytes=len(data), sha256=hashlib.sha256(data).hexdigest(), **stats
    )


for mode, target in [("original", lin), *variants[lin["id"]].items()]:
    path = (
        target["file"]
        if mode != "original"
        else "models/atlas-ocean-gallery/Lincoln-0.7.0.glb"
    )
    old = path if mode != "original" else path.replace("0.7.0", "0.6.0")
    buf = (root / old).read_bytes()
    buf, stats = refit(buf, lin["id"])
    target.update(write(path, buf, stats))
lin.update(version="0.7.0", fleet=True)
(root / lin["file"]).with_name("README.txt").write_text(
    f"{lin['name']} · {lin['file']}\n{lin['description']}\n{lin['attribution']}\n{lin['licenseUrl']}\nSHA-256 {lin['sha256']}\n"
)
catalog["models"] = [
    m for m in catalog["models"] if m["id"] not in {s[0] for s in specs}
]
for i, (key, name, cat, w, num, action) in enumerate(specs):
    print(name, flush=True)
    m = dict(
        id=key,
        name=name,
        category=cat,
        fleet=True,
        version="0.2.0",
        description=f"{name} · {num}. Original stylized exterior study with animated propellers. Visual sequences only, in illustrative proportions.",
        **{k: lin[k] for k in ["license", "licenseUrl", "attribution"]},
    )
    variants[key] = {}
    for mode, q in [("original", 2), ("lite", 1), ("detail", 4)]:
        path = (
            f"models/{key}/{key}-{m['version']}.glb"
            if mode == "original"
            else f"variants/{mode}/{key}.glb"
        )
        raw, stats = build(i, q)
        raw, details = refit(raw, key)
        stats.update(details)
        info = write(path, raw, stats)
        if mode == "original":
            m.update(info)
        else:
            variants[key][mode] = info
    catalog["models"].append(m)
    (root / m["file"]).with_name("README.txt").write_text(
        f"{name}\n{m['description']}\n{m['attribution']}\n{m['licenseUrl']}\nSHA-256 {m['sha256']}\n"
    )
for m in catalog["models"]:
    key = m["id"]
    if key not in ("reef", "abyss"):
        continue
    for mode, target in [("original", m), *variants[key].items()]:
        path = (
            target["file"]
            if mode != "original"
            else f"models/{key}/{key.title()}-09.glb"
        )
        raw, stats = refit((root / path).read_bytes(), key)
        target.update(write(path.replace("-09.glb", "-10.glb"), raw, stats))
    m.update(fleet=True, version="0.2.0")
    (root / m["file"]).with_name("README.txt").write_text(
        f"{m['name']} · {m['file']}\n{m['description']}\n{m['attribution']}\n{m['licenseUrl']}\nSHA-256 {m['sha256']}\n"
    )
register(root, catalog, variants)
camera_tracks(root, catalog)
for base in ("sdk", "dist"):
    Path(base + "/catalog.json").write_text(
        json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
    )
Path("dist/variants/index.json").write_text(
    json.dumps(variants, indent=2, ensure_ascii=False) + "\n"
)
p = Path("sdk/index.js")
p.write_text(
    "const catalog = " + compact(catalog) + ";\n" + p.read_text().split("\n", 1)[1]
)
pkg = read("sdk/package.json")
pkg["version"] = catalog["version"]
Path("sdk/package.json").write_text(compact(pkg) + "\n")
