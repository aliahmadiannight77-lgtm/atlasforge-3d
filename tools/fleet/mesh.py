"""Small flat-shaded mesh builder. Y up, bow towards -Z. Coordinates are art units."""

from finish import aircraft, texture, catalog_mesh
from collections import defaultdict
from math import pi, sin, cos
import numpy as np
import json, struct

palette = dict(
    steel="868f98",
    fog="abb4ba",
    slate="545f6b",
    deck="444951",
    glass="172f3e",
    edge="ccd1ce",
    chalk="f9f5df",
    brass="ba8748",
    ochre="ffbc32",
    rust="953e34",
    black="192028",
    carbon="303940",
    orange="f36322",
    resin="6e7975",
    flare="ffe690",
    blue="637c93",
)


class Model:
    def __init__(self, quality):
        self.compact = False
        self.airframes = {}
        self.displays = {}
        self.headings = {}
        self.q = quality
        self.parts = defaultdict(lambda: defaultdict(list))
        self.origins = {}
        self.part("Hull")

    def part(self, name="Hull", x=0, y=0, z=0):
        self.key = name
        self.origins[name] = (x, y, z)

    def face(self, m, *v):
        for i in range(1, len(v) - 1):
            self.parts[self.key][m].append([v[0], v[i], v[i + 1]])

    def loft(self, m, rings):
        for a, b in zip(rings, rings[1:]):
            for i in range(len(a)):
                self.face(m, a[i - 1], a[i], b[i], b[i - 1])
        self.face(m, *rings[0][::-1])
        self.face(m, *rings[-1])

    def box(self, m, x, y, z, w, h, l, k=1, off=0):
        self.loft(
            m,
            [
                [
                    (x + a * w * s / 2, y + b * h / 2, z + c * l * s / 2 + d)
                    for a, c in [(-1, -1), (-1, 1), (1, 1), (1, -1)]
                ]
                for b, s, d in [(-1, 1, 0), (1, k, off)]
            ],
        )

    def rod(self, m, a, b, r, t=None, n=None):
        d = np.subtract(b, a)
        d = d / np.linalg.norm(d)
        u = np.cross(d, [0, 1, 0] if abs(d[1]) < 0.95 else [1, 0, 0])
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        dirs = [
            u * cos(j) + v * sin(j)
            for j in np.linspace(0, 2 * pi, n or self.q * 3 + 4, endpoint=False)
        ]
        self.loft(
            m,
            [
                [p + i * s for i in dirs]
                for p, s in [(a, r), (b, r if t is None else t)]
            ],
        )

    def glb(self, action, animate=None):
        data = bytearray()
        g = dict(
            asset=dict(version="2.0", generator="AtlasForge Fleet"),
            scene=0,
            scenes=[dict(nodes=[])],
            nodes=[],
            meshes=[],
            materials=[],
            bufferViews=[],
            accessors=[],
            animations=[],
        )

        def add(arr, kind, target=None):
            idx = kind == "INDEX"
            a = np.asarray(arr, dtype="<u4" if idx else "<f4")
            view = dict(buffer=0, byteOffset=len(data), byteLength=a.nbytes)
            if target:
                view["target"] = target
            g["bufferViews"].append(view)
            data.extend(a.tobytes())
            ac = dict(
                bufferView=len(g["bufferViews"]) - 1,
                count=len(a),
                componentType=5125 if idx else 5126,
                type="SCALAR" if idx else kind,
            )
            if not idx:
                ac.update(
                    min=np.atleast_1d(a.min(axis=0)).tolist(),
                    max=np.atleast_1d(a.max(axis=0)).tolist(),
                )
            g["accessors"].append(ac)
            return len(g["accessors"]) - 1

        mats = {}
        tri = 0
        ids = {}
        for name, groups in self.parts.items():
            pos = self.origins[name]
            pr = []
            for m, faces in groups.items():
                a = np.array(faces) - pos
                n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
                length = np.linalg.norm(n, axis=1)
                ok = length > 1e-6
                if not ok.any():
                    continue
                vn = np.repeat(n[ok] / length[ok, None], 3, axis=0)
                verts = a[ok].reshape(-1, 3)
                if m not in mats:
                    mats[m] = len(mats)
                    col = [
                        (int(palette[m][i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)
                    ]
                    g["materials"].append(
                        dict(
                            name=m,
                            doubleSided=True,
                            pbrMetallicRoughness=dict(
                                baseColorFactor=col + [1],
                                metallicFactor=0.34 if m in ["glass", "brass"] else 0.1,
                                roughnessFactor=0.23 if m == "glass" else 0.77,
                            ),
                        )
                    )
                tri += len(verts) // 3
                indices = np.arange(len(verts))
                if self.compact:
                    # The UV projection depends only on position and face normal.
                    packed, indices = np.unique(
                        np.hstack((verts, vn)).astype("<f4"),
                        axis=0,
                        return_inverse=True,
                    )
                    verts, vn = packed[:, :3], packed[:, 3:]
                attr = dict(
                    POSITION=add(verts, "VEC3", 34962), NORMAL=add(vn, "VEC3", 34962)
                )
                if m in ("steel", "fog", "rust", "deck", "slate", "black", "carbon"):
                    dark = m in ("deck", "black", "carbon")
                    g["materials"][mats[m]]["pbrMetallicRoughness"][
                        "baseColorTexture"
                    ] = dict(index=texture(g, data, dark, self.q))
                    axis = np.abs(vn).argmax(axis=1)
                    uv = np.column_stack(
                        [
                            np.where(axis == 0, verts[:, 2], verts[:, 0]),
                            np.where(axis == 1, verts[:, 2], verts[:, 1]),
                        ]
                    )
                    attr["TEXCOORD_0"] = add(uv / 16, "VEC2", 34962)
                pr.append(
                    dict(
                        attributes=attr,
                        indices=add(indices.reshape(-1), "INDEX", 34963),
                        material=mats[m],
                    )
                )
            ids[name] = len(ids)
            g["scenes"][0]["nodes"].append(ids[name])
            g["meshes"].append(dict(name=name, primitives=pr))
            g["nodes"].append(dict(mesh=ids[name], name=name, translation=pos))
        for name, (source, pos, size) in self.displays.items():
            groups, count = catalog_mesh(g, data, source)
            (primitives,) = groups.values()
            tri += count
            ids[name] = len(g["nodes"])
            self.origins[name] = pos
            g["scenes"][0]["nodes"].append(ids[name])
            g["nodes"].append(
                dict(
                    mesh=len(g["meshes"]), name=name, translation=pos, scale=[size] * 3
                )
            )
            g["meshes"].append(dict(name=source, primitives=primitives))
        if self.airframes:
            for kind, spots in self.airframes.items():
                tri += aircraft(g, data, spots, self.q, kind, self.headings)
            self.origins.update({n["name"]: n["translation"] for n in g["nodes"]})
            ids.update({n["name"]: i for i, n in enumerate(g["nodes"])})

        def clip(label):
            anim = dict(name=label, channels=[], samplers=[])
            g["animations"].append(anim)

            def track(name, path, t, vs):
                anim["channels"].append(
                    dict(
                        sampler=len(anim["samplers"]),
                        target=dict(node=ids[name], path=path),
                    )
                )
                anim["samplers"].append(
                    dict(
                        input=add(t, "SCALAR"),
                        output=add(vs, "VEC4" if path == "rotation" else "VEC3"),
                    )
                )

            return track

        def spin(track, name, axis, turns, duration):
            a = np.linspace(0, turns * pi, int(abs(turns) * 4) + 1)
            track(
                name,
                "rotation",
                np.linspace(0, duration, len(a)),
                [
                    [
                        0,
                        sin(t) if axis == "y" else 0,
                        sin(t) if axis == "z" else 0,
                        cos(t),
                    ]
                    for t in a
                ],
            )

        if animate:
            animate(clip, spin, self.origins)
        else:
            move = clip("Underway")
            motor = clip("Propellers")
            for name in ids:
                x, y, z = self.origins[name]
                move(
                    name,
                    "translation",
                    [0, 2, 4, 6, 8],
                    [
                        [x, y + b, z + c]
                        for b, c in [(0, 0), (0.7, -9), (0, -14), (-0.5, -9), (0, 0)]
                    ],
                )
                if name.startswith("Screw"):
                    sign = -1 if x < 0 else 1
                    spin(motor, name, "z", sign, 1)
                    spin(move, name, "z", 8 * sign, 8)
            if "Scanner" in ids:
                spin(clip("Radar"), "Scanner", "y", 1, 3)
            if action and action != "Jet":
                launch = clip(action)
                if action == "Missile":
                    x, y, z = self.origins["Exhibit"]
                    launch(
                        "Exhibit",
                        "translation",
                        [0, 0.35, 1, 1.7, 2.2, 2.8],
                        [
                            [x, y + a, z - b]
                            for a, b in [
                                (0, 0),
                                (7, 0),
                                (24, 0),
                                (42, 0),
                                (55, 0),
                                (55, 0),
                            ]
                        ],
                    )
                    launch(
                        "Exhibit",
                        "scale",
                        [0, 1.7, 2.2, 2.8],
                        [[1] * 3, [1] * 3, [0.001] * 3, [0.001] * 3],
                    )
                else:
                    for name in ["Exhibit", "Rotor", "Tail", "Fan"]:
                        if name not in ids:
                            continue
                        x, y, z = self.origins[name]
                        route = (
                            [(0, 0), (1, 0), (14, -4), (27, -25), (41, -70)]
                            if action == "Helicopter"
                            else [(0, 0), (0, -14), (1, -65), (9, -114), (38, -164)]
                        )
                        launch(
                            name,
                            "translation",
                            [0, 1, 2.3, 3.2, 4.5],
                            [[x, y + a, z + b] for a, b in route],
                        )
                        # Quaternion composition with the +90 degree deck alignment.
                        if name in ("Rotor", "Tail", "Fan"):
                            times = np.linspace(0, 4.5, 97)
                            values = []
                            for angle in np.linspace(0, 18 * pi, len(times)):
                                u, v = sin(angle) * 2**-0.5, cos(angle) * 2**-0.5
                                values.append(
                                    {
                                        "Rotor": [0, v + u, 0, v - u],
                                        "Tail": [u, v, u, v],
                                        "Fan": [u, v, -u, v],
                                    }[name]
                                )
                            launch(name, "rotation", times, values)
        g["buffers"] = [dict(byteLength=len(data))]
        j = json.dumps(g, separators=(",", ":"), allow_nan=False).encode()
        j += b" " * (-len(j) % 4)
        return struct.pack(
            "<4sIII4s", b"glTF", 2, 28 + len(j) + len(data), len(j), b"JSON"
        ) + j + struct.pack("<I4s", len(data), b"BIN\0") + data, dict(
            triangles=tri,
            meshCount=len(g["meshes"]),
            materialCount=len(g["materials"]),
            textureCount=len(g["textures"]),
            uvMapped=False,
            uvCoverage="partial",
        )
