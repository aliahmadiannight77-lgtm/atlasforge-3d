"""Build verified metadata for alternative GLBs after refine.py."""

from pathlib import Path
import json, hashlib, struct

root = Path("dist")
data = {}
for m in json.loads((root / "catalog.json").read_text())["models"]:
    variants = data[m["id"]] = {}
    for mode in ("detail", "lite"):
        file = f"variants/{mode}/{m['id']}.glb"
        d = (root / file).read_bytes()
        assert struct.unpack_from("<4sII", d) == (b"glTF", 2, len(d))
        g = json.loads(d[20 : 20 + struct.unpack_from("<I", d, 12)[0]])
        ps = [
            p
            for n in g["nodes"]
            if "mesh" in n
            for p in g["meshes"][n["mesh"]]["primitives"]
        ]
        triangles = sum(g["accessors"][p["indices"]]["count"] // 3 for p in ps)
        unique = sum(
            g["accessors"][p["indices"]]["count"] // 3
            for mesh in g["meshes"]
            for p in mesh["primitives"]
        )
        assert (
            0 < unique < 250000
            and triangles < 800000
            and all("uri" not in x for x in g["buffers"] + g.get("images", []))
        )
        uvs = sum("TEXCOORD_0" in p["attributes"] for p in ps)
        variants[mode] = dict(
            file=file,
            sizeBytes=len(d),
            triangles=triangles,
            meshCount=len(g["meshes"]),
            materialCount=len(g["materials"]),
            textureCount=len(g.get("textures", [])),
            uvMapped=uvs == len(ps),
            uvCoverage="partial" if 0 < uvs < len(ps) else "full" if uvs else "none",
            sha256=hashlib.sha256(d).hexdigest(),
        )
    print(
        m["id"],
        m["triangles"],
        variants["lite"]["triangles"],
        variants["detail"]["triangles"],
    )
(root / "variants/index.json").write_text(json.dumps(data, indent=2) + "\n")
