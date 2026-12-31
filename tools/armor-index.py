"""Regenerate the tank collection and synchronize SDK metadata."""

import json, struct, hashlib, ast
from pathlib import Path


def compact(d):
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"))


catalog = json.loads(Path("sdk/catalog.json").read_text())
catalog["version"] = json.loads(Path("sdk/package.json").read_text())["version"]
models = catalog["models"]
for c in catalog["categories"]:
    if c["id"] == "armor":
        c["description"] = "Tracked vehicle artwork and drivable tank studies."
specs = next(
    ast.literal_eval(s.value)
    for s in ast.parse(Path("tools/armor.py").read_text()).body
    if isinstance(s, ast.Assign) and s.targets[0].id == "designs"
)
models[:] = [m for m in models if not m.get("tracked")]
for i, (name, base, trim, n, l, w, h, x, kind) in enumerate(specs):
    id = name.lower()
    file = "models/" + id + "/" + id + ".glb"
    d = (Path("dist") / file).read_bytes()
    g = json.loads(d[20 : 20 + struct.unpack_from("<I", d, 12)[0]])
    ps = [p for m in g["meshes"] for p in m["primitives"]]
    assert all("TEXCOORD_0" in p["attributes"] for p in ps)
    assert len(g["nodes"]) == len(g["meshes"]) == n + 4
    title = name + " " + str(10 + i)
    models.append(
        dict(
            id=id,
            name=title,
            category="armor",
            tracked=True,
            file=file,
            description=f"Fictional {kind} tank · {n} road wheels per side. Drive and rotate the turret in Sandbox. (تانک)",
            license="CC BY 4.0",
            licenseUrl="https://creativecommons.org/licenses/by/4.0/",
            attribution=title
            + " by AtlasForge 3D. Credit the artist, link to CC BY 4.0 and indicate changes.",
            version="0.1.0",
            triangles=sum(g["accessors"][p["indices"]]["count"] // 3 for p in ps),
            meshCount=len(g["meshes"]),
            materialCount=len(g["materials"]),
            textureCount=len(g.get("textures", [])),
            uvMapped=True,
            uvCoverage="full",
            sizeBytes=len(d),
            sha256=hashlib.sha256(d).hexdigest(),
        )
    )
for p in ["sdk/catalog.json", "dist/catalog.json"]:
    Path(p).write_text(compact(catalog) + "\n")
p = Path("sdk/index.js")
p.write_text(
    "const catalog = " + compact(catalog) + ";\n" + p.read_text().split("\n", 1)[1]
)
for m in models:
    if m.get("tracked"):
        path = Path("dist") / m["file"]
        path.with_name("README.txt").write_text(
            f"{m['name']} · v{m['version']} · {path.name}\n{m['description']}\n"
            f"https://atlasforge-3d.codebox-lab.workers.dev/#asset/{m['id']}\n\n"
            f"{m['attribution']}\n{m['licenseUrl']}\n"
            "The original and alternative meshes are fictional exterior game art.\n"
            "Motion is supplied by the Sandbox runtime. The GLB contains no animation clips.\n"
            f"Original SHA-256 {m['sha256']}\n"
        )
