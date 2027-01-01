"""Procedural rolled steel and non-skid surfaces. No source photographs embedded."""

import json, struct
from math import sin, cos
from pathlib import Path
from io import BytesIO
import numpy as np
from PIL import Image
from functools import lru_cache


@lru_cache(None)
def patina(dark, q):
    n = 128 if q == 1 else 512
    rng = np.random.default_rng(302 + dark)

    def mottling(size):
        return np.asarray(
            Image.fromarray(rng.normal(0, 1, (size, size)).astype("f")).resize((n, n))
        )

    v = 239 + rng.normal(0, 6, (n, n)) + mottling(9) * 4 + mottling(48) * 3
    v[:: n // 4, :] -= 19
    v[:, :: n // (8 if dark else 4)] -= 18
    v[1 :: n // 4, :] += 8
    if dark:
        for i in range(n // 32, n, n // 16):
            for j in range(n // 32, n, n // 16):
                v[i - 1 : i + 2, j - 1 : j + 2] -= 70
    else:
        for i in range(50):
            x = rng.integers(1, n - 3)
            y = rng.integers(2, n - 31)
            v[y : y + 30, x : x + 2] -= np.linspace(32, 0, 30)[:, None]
    raw = BytesIO()
    Image.fromarray(v.clip(0, 255).astype("uint8")).save(raw, "PNG")
    return raw.getvalue()


def texture(g, data, dark, q):
    name = "Deck grit" if dark else "Panel seams"
    if not g.get("textures"):
        g.update(images=[], textures=[])
    for i, t in enumerate(g["textures"]):
        if t["name"] == name:
            return i
    raw = patina(dark, q)
    g["textures"].append(dict(source=len(g["images"]), name=name))
    g["images"].append(dict(bufferView=len(g["bufferViews"]), mimeType="image/png"))
    g["bufferViews"].append(dict(buffer=0, byteOffset=len(data), byteLength=len(raw)))
    data.extend(raw + b"\0" * (-len(raw) % 4))
    return len(g["textures"]) - 1


def aircraft(g, data, spots, q, key, headings):
    # Share the published catalog jet buffers across the deck.
    path = (
        "variants/lite/f35-visual.glb" if q == 1 else "models/f35-visual/Kestrel-R3.glb"
    )
    if key != "f35-visual":
        path = "variants/" + ("lite" if q == 1 else "detail") + "/" + key + ".glb"
    if key in ("fa18", "su27", "rafale") and q != 1:
        path = f"models/{key}/{key}.glb"
    groups, tri = catalog_mesh(g, data, path)
    lateral = key in ("osprey", "swift")
    size = {"osprey": 1.18, "swift": 0.49, "mig29": 1.15}.get(key, 1.08)
    if not lateral:
        size = 0.755
    if "Rescue" in spots:
        size = 0.78
    for (kind, (dx, dy, dz)), pr in groups.items():
        for name, (x, y, z) in spots.items():
            ident = (
                name if kind == "Body" else kind if name == "Exhibit" else name + kind
            )
            pos = (
                (x + size * dz, y + size * dy, z - size * dx) if lateral else (x, y, z)
            )
            node = dict(
                mesh=len(g["meshes"]), name=ident, translation=pos, scale=[size] * 3
            )
            if lateral:
                node["rotation"] = [0, 2**-0.5, 0, 2**-0.5]
            elif name in headings:
                half = headings[name] / 2
                node["rotation"] = [0, sin(half), 0, cos(half)]
            g["scenes"][0]["nodes"].append(len(g["nodes"]))
            g["nodes"].append(node)
        g["meshes"].append(dict(name=key + "_" + kind, primitives=pr))
    return len(spots) * tri


def catalog_mesh(g, data, path):
    """Embed catalog primitives with their existing normals, UVs and materials."""
    buf = Path("dist", path).read_bytes()
    n = struct.unpack_from("<I", buf, 12)[0]
    j = json.loads(buf[20 : 20 + n])
    for extension in j.get("extensionsUsed", []):
        if extension not in g.setdefault("extensionsUsed", []):
            g["extensionsUsed"].append(extension)
    offsets = {
        key: len(g.setdefault(key, []))
        for key in ("bufferViews", "accessors", "images", "textures", "materials")
    }
    for v in j["bufferViews"]:
        v["byteOffset"] = v.get("byteOffset", 0) + len(data)
    for a in j["accessors"] + j.get("images", []):
        a["bufferView"] += offsets["bufferViews"]
    for t in j.get("textures", []):
        t["source"] += offsets["images"]
        if "sampler" in t:
            t["sampler"] += len(g.get("samplers", []))
    for mat in j["materials"]:
        p = mat["pbrMetallicRoughness"]
        if "baseColorTexture" in p:
            p["baseColorTexture"]["index"] += offsets["textures"]
    if j.get("samplers"):
        g.setdefault("samplers", []).extend(j["samplers"])
    # Retain authored part pivots. Share one copy of the aircraft buffers.
    groups = {}
    tri = 0
    for node in j["nodes"]:
        mesh = j["meshes"][node["mesh"]]
        kind = {"rotorZ": "Rotor", "tailY": "Tail", "propX": "Fan"}.get(
            node["name"].split(".")[0], "Body"
        )
        shift = tuple(node.get("translation", [0, 0, 0]))
        pr = groups.setdefault((kind, shift), [])
        for p in mesh["primitives"]:
            tri += j["accessors"][p["indices"]]["count"] // 3
            p["material"] += offsets["materials"]
            p["indices"] += offsets["accessors"]
            for k in p["attributes"]:
                p["attributes"][k] += offsets["accessors"]
            pr.append(p)
    for k in offsets:
        g[k] += j.get(k, [])
    data.extend(buf[28 + n :])
    # The catalog's detached rotor primitives have no UVs despite inheriting
    # painted materials. Add a planar UV stream without changing source buffers.
    for group in groups.values():
        for prim in group:
            attrs = prim["attributes"]
            mat = g["materials"][prim["material"]]["pbrMetallicRoughness"]
            if "TEXCOORD_0" in attrs or "baseColorTexture" not in mat:
                continue
            src = g["accessors"][attrs["POSITION"]]
            view = g["bufferViews"][src["bufferView"]]
            assert src["componentType"] == 5126
            xyz = np.ndarray(
                (src["count"], 3),
                dtype="<f4",
                buffer=data,
                offset=view["byteOffset"] + src.get("byteOffset", 0),
                strides=(view.get("byteStride", 12), 4),
            ).copy()
            uv = np.delete(xyz, np.ptp(xyz, axis=0).argmin(), axis=1)
            tex = (
                ((uv - uv.min(axis=0)) / np.maximum(np.ptp(uv, axis=0), 1e-5))
                .astype("<f4")
                .tobytes()
            )
            attrs["TEXCOORD_0"] = len(g["accessors"])
            g["accessors"].append(
                dict(
                    bufferView=len(g["bufferViews"]),
                    count=len(xyz),
                    componentType=5126,
                    type="VEC2",
                )
            )
            g["bufferViews"].append(
                dict(buffer=0, byteOffset=len(data), byteLength=len(tex), target=34962)
            )
            data.extend(tex)
    return groups, tri
