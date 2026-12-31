"""Regenerate the exhibition collection and synchronize SDK metadata."""

import json, struct, hashlib
from pathlib import Path


def compact(d):
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"))


catalog = json.loads(Path("sdk/catalog.json").read_text())
catalog["version"] = json.loads(Path("sdk/package.json").read_text())["version"]
models = catalog["models"]
models[:] = [m for m in models if not m.get("exhibit")]
for c in catalog["categories"]:
    if c["id"] == "display-props":
        c.update(name="Missile displays", description="Decorative exterior studies.")
ship = next(m for m in models if m["id"] == "atlas-ocean-gallery")
ship.update(
    file="models/atlas-ocean-gallery/Lincoln-0.5.0.glb",
    version="0.5.0",
    description="CVN-72 (آبراهام لینکلن) · enlarged carrier artwork with 24 Kestrel 07 R3 aircraft in the original deck arrangement, four propellers and twin rudders. Inspect the stern below the waterline.",
)
for category, rows in json.loads(Path("tools/exhibits.json").read_text()).items():
    for id, title, *_ in rows:
        models.append(
            dict(
                id=id,
                name=title,
                category=category,
                exhibit=True,
                file=f"models/{id}/{id}.glb",
                license=ship["license"],
                licenseUrl=ship["licenseUrl"],
                attribution=ship["attribution"],
                version="0.1.0",
                description=f"Original stylized artwork inspired by the {title}. Visual study only, not a scale replica.",
            )
        )
assert len(set(m["id"] for m in models)) == len(models)
for m in models:
    if m != ship and not m.get("exhibit"):
        continue
    path = Path("dist") / m["file"]
    d = path.read_bytes()
    g = json.loads(d[20 : 20 + struct.unpack_from("<I", d, 12)[0]])
    ps = [
        p
        for n in g["nodes"]
        if "mesh" in n
        for p in g["meshes"][n["mesh"]]["primitives"]
    ]
    uv = all("TEXCOORD_0" in p["attributes"] for p in ps)
    m.update(
        triangles=sum(g["accessors"][p["indices"]]["count"] // 3 for p in ps),
        meshCount=len(g["meshes"]),
        materialCount=len(g["materials"]),
        textureCount=len(g.get("textures", [])),
        uvMapped=uv,
        uvCoverage="full" if uv else "partial",
        sizeBytes=len(d),
        sha256=hashlib.sha256(d).hexdigest(),
    )
    path.with_name("README.txt").write_text(
        f"{m['name']} · v{m['version']} · {path.name}\n{m['description']}\nhttps://atlasforge-3d.codebox-lab.workers.dev/#asset/{m['id']}\n\n{m['attribution']}\n{m['licenseUrl']}\nOriginal SHA-256 {m['sha256']}\n"
    )
print(ship["triangles"])
for p in ["sdk/catalog.json", "dist/catalog.json"]:
    Path(p).write_text(compact(catalog) + "\n")
p = Path("sdk/index.js")
p.write_text(
    "const catalog = " + compact(catalog) + ";\n" + p.read_text().split("\n", 1)[1]
)
