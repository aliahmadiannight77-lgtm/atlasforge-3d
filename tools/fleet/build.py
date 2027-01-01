"""Run from repo root with Python 3 and numpy."""

import json, hashlib, struct
from pathlib import Path
from ships import specs, build
from frigates import register
from math import pi, sin, cos

root = Path("dist")


def read(p):
    return json.loads(Path(p).read_text())


def compact(o):
    return json.dumps(o, separators=(",", ":"), ensure_ascii=False)


catalog = read("dist/catalog.json")
variants = read("dist/variants/index.json")
catalog["version"] = "0.2.8"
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


def lincoln(buf):
    n = struct.unpack_from("<I", buf, 12)[0]
    g = json.loads(buf[20 : 20 + n])
    data = bytearray(buf[28 + n :])
    g["animations"] = []

    def acc(values, typ):
        idx = len(g["accessors"])
        count = len(values)
        vals = values if typ == "SCALAR" else sum(values, [])
        raw = struct.pack("<%df" % len(vals), *vals)
        ac = dict(
            bufferView=len(g["bufferViews"]), type=typ, count=count, componentType=5126
        )
        if typ == "SCALAR":
            ac.update(min=[min(vals)], max=[max(vals)])
        g["accessors"].append(ac)
        g["bufferViews"].append(
            dict(buffer=0, byteOffset=len(data), byteLength=len(raw))
        )
        data.extend(raw)
        return idx

    for title in ["Underway", "Propellers", "Jet"]:
        anim = dict(name=title, channels=[], samplers=[])
        g["animations"].append(anim)

        def track(i, time, values, path="translation"):
            anim["channels"].append(
                dict(sampler=len(anim["samplers"]), target=dict(node=i, path=path))
            )
            anim["samplers"].append(
                dict(
                    input=acc(time, "SCALAR"),
                    output=acc(values, "VEC3" if path == "translation" else "VEC4"),
                )
            )

        for i, node in enumerate(g["nodes"]):
            name = node["name"]
            x, y, z = node.get("translation", [0, 0, 0])
            if title == "Underway":
                track(
                    i,
                    [0, 2, 4, 6, 8],
                    [
                        [x, y + b, z + d]
                        for b, d in [(0, 0), (1, -14), (0, -24), (-1, -14), (0, 0)]
                    ],
                )
            if title != "Jet" and name.startswith("Screw"):
                steps = 32 if title == "Underway" else 4
                track(
                    i,
                    [j * 0.25 for j in range(steps + 1)],
                    [
                        [0, 0, sin(j * pi / 4) * (-1 if x < 0 else 1), cos(j * pi / 4)]
                        for j in range(steps + 1)
                    ],
                    "rotation",
                )
            if title == "Jet" and name.startswith("Kestrel_13_"):
                time = [0, 1.3, 2, 3, 4, 5]
                track(
                    i,
                    time,
                    [
                        [x, y, z],
                        [4, y, z],
                        [0, y, z - 6],
                        [0, y, -70],
                        [0, y + 4, -150],
                        [0, y + 62, -235],
                    ],
                )
                track(
                    i,
                    time,
                    [node["rotation"], node["rotation"]] + [[0, 0, 0, 1]] * 4,
                    "rotation",
                )
    g["buffers"][0]["byteLength"] = len(data)
    j = compact(g).encode()
    j += b" " * (-len(j) % 4)
    return (
        struct.pack("<4sI", b"glTF", 2)
        + struct.pack("<III", 28 + len(j) + len(data), len(j), 0x4E4F534A)
        + j
        + struct.pack("<I4s", len(data), b"BIN\0")
        + data
    )


for mode, target in [("original", lin), *variants[lin["id"]].items()]:
    path = (
        target["file"]
        if mode != "original"
        else "models/atlas-ocean-gallery/Lincoln-0.6.0.glb"
    )
    old = path if mode != "original" else path.replace("0.6.0", "0.5.0")
    buf = (root / old).read_bytes()
    if b'"Underway"' not in buf[:700000]:
        buf = lincoln(buf)
    target.update(write(path, buf, {}))
lin.update(version="0.6.0", fleet=True)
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
        version="0.1.0",
        description=f"{name} · {num}. Original stylized exterior study with animated propellers. Visual sequences only, in illustrative proportions.",
        **{k: lin[k] for k in ["license", "licenseUrl", "attribution"]},
    )
    variants[key] = {}
    for mode, q in [("original", 2), ("lite", 1), ("detail", 4)]:
        path = (
            f"models/{key}/{key}-0.1.0.glb"
            if mode == "original"
            else f"variants/{mode}/{key}.glb"
        )
        info = write(path, *build(i, q))
        if mode == "original":
            m.update(info)
        else:
            variants[key][mode] = info
    catalog["models"].append(m)
    (root / m["file"]).with_name("README.txt").write_text(
        f"{name}\n{m['description']}\n{m['attribution']}\n{m['licenseUrl']}\nSHA-256 {m['sha256']}\n"
    )
register(root, catalog, variants)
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
