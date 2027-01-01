"""Carrier exterior art and animation in glTF Y-up coordinates. All timings are illustrative."""

import json, struct
from math import pi, sin, cos, atan2, sqrt, radians
import numpy as np
from mesh import Model

LINCOLN = "atlas-ocean-gallery"
# Ship-specific deck centre, bow and ramp stations (z, rise).
RAMPS = {
    "queen-elizabeth": [(-95, 5), (-83, 2), (-65, 0)],
    "kuznetsov": [(-98, 5), (-85, 2), (-65, 0)],
}
PAINT = {
    "Bearing": ("263039", 0.44, 0.55),
    "Alloy": ("a6afb6", 0.66, 0.31),
    "Nickel bronze": ("d5a35f", 0.65, 0.31),
    "Polished edge": ("f3cf83", 0.62, 0.24),
    "Seal": ("131f2a", 0.12, 0.7),
    "Primer": ("953c32", 0.19, 0.55),
    "Shaft support": ("722f2a", 0.22, 0.46),
    "Inset": ("353c43", 0.3, 0.55),
}
LAMPS = {
    "Ice": (0.17, 0.69, 1),
    "Green": (0.015, 1, 0.3),
    "Amber": (1, 0.36, 0.018),
    "Red": (1, 0.035, 0.017),
    "White": (0.96, 0.96, 0.89),
}


CARRIERS = {LINCOLN, "gerald-ford", "lha-america", *RAMPS}


def drive(a, key):
    # Keep a clear aperture for each screw. Port and starboard are mirrored.
    queen = key == "queen-elizabeth"
    count = 4 if key in ("gerald-ford", "kuznetsov") else 2
    sub = key in {"ssn-virginia", "ssgn-ohio", "abyss"}
    if sub or key in {"makran", "bagheri"}:
        count = 1
    for side in (() if sub else (-1, 1)):
        x = side * (4.78 if count == 4 else 3.3)
        a.part("Stern fittings")
        if key == "reef":
            # Transom-mounted rudder outriggers and struts for the patrol hull.
            x = side * 9.72
            a.rod("Bearing", (x, -4, 70), (x, -4, 96), 0.79)
            a.rod("Alloy", (x, -4, 95), (x, -15, 95), 0.49)
            a.rod("Shaft support", (x, -5, 70), (x, -12.7, 84), 0.66)
            a.loft(
                "Primer",
                [
                    [
                        (x + u * w, y, z + v * d)
                        for u, v in [(-1, -1), (-1, 1), (1, 1), (1, -1)]
                    ]
                    for y, z, w, d in [(-9, 95, 0.38, 2.1), (-17, 96, 0.21, 1.48)]
                ],
            )
            continue
        a.rod("Shaft support", (x, 0.35, 95), (x, -3.3, 95), 0.46, n=16)
        for y in (-0.65, -1.1, -1.8):
            a.rod("Bearing", (x, y, 95), (x, y + 0.16, 95), 0.57, n=16)
        a.loft(
            "Primer",
            [
                [
                    (x + u * w, y, z + v * d)
                    for u, v in [
                        (-1, -1),
                        (-1.3, 0),
                        (-0.4, 1),
                        (0.4, 1),
                        (1.3, 0),
                        (1, -1),
                    ]
                ]
                for y, z, w, d in [
                    (-1.9, 95, 0.36, 1.67),
                    (-6.9, 95.65, 0.22, 1.16),
                    (-7, 95.65, 0.16, 0.95),
                ]
            ],
        )
        for y in [-3, -5.7]:
            a.rod(
                "Bearing",
                (x, y, 93.42 + (abs(y) - 2) * 0.22),
                (x, y - 0.46, 93.53 + (abs(y) - 2) * 0.22),
                0.26,
                n=12,
            )
    for k in range(count):
        outside = count == 4 and k in (0, 3)
        x = (k - (count - 1) / 2) * (4.8 if count == 4 else 10.8)
        y = -4.76 if outside else -4.87
        z = 89.6 if outside else 91.6
        radius = 2.13 if count == 4 else 2.84
        if sub:
            z = 98
            y = -3.78 if key == "ssn-virginia" else -3.36
            if key == "abyss":
                radius = 8.6
        if key == "reef":
            x *= 1.8
            y = -12.7
            z = 90
            radius = 4.4
        sign = -1 if x < 0 else 1
        a.part("Stern fittings")

        def tube(m, b, e, r, t=None):
            a.rod(
                m, (x, y, z + b), (x, y, z + e), r, t, n=20 if key in CARRIERS else 10
            )

        if sub:
            tube("Bearing", -6, -0.58, 1.2, 0.52)
        else:
            tube("Primer", -25, -8, 1.26, 0.61)
            tube("Alloy", -8, -0.28, 0.37)
            for d in [-7.8, -3.25, -1.69]:
                tube("Shaft support", d - 0.48, d + 0.48, 0.66)
                for v in [-0.52, 0.42]:
                    tube("Bearing", d + v, d + v + 0.1, 0.72)
            for s in (-1, 1):
                a.rod(
                    "Primer",
                    (x + s * 1.83, 0.1, z - 5),
                    (x, y, z - 3.2),
                    0.47,
                    0.23,
                    n=10,
                )
        for k2 in range(5):
            tube(
                "Alloy" if k2 % 2 else "Seal", -1.22 + 0.12 * k2, -1.1 + 0.12 * k2, 0.5
            )
        a.part("Screw" + str(k), x, y, z)
        if radius > 3:
            tube("Nickel bronze", -0.63, 0.33, radius * 0.215, radius * 0.207)
            tube("Polished edge", 0.33, 0.56, radius * 0.207, 0.48)
        tube("Nickel bronze", -0.66, 0.44, 0.54, 0.51)
        tube("Polished edge", 0.44, 0.61, 0.51, 0.45)
        tube("Nickel bronze", 0.61, 1, 0.44, 0.12)
        tube("Bearing", 1, 1.04, 0.12)
        blades = 5 if queen or count == 4 else 6
        for blade in range(blades):
            phase = (blade + 0.17 * k) * 2 * pi / blades
            # Elliptical blade sections curved in plan and twisted along the span.
            rows = []
            for u, w, sweep, pitch in [
                (0.16, 0.087, 0, 0.83),
                (0.33, 0.172, 0.018, 0.67),
                (0.55, 0.232, 0.092, 0.51),
                (0.76, 0.237, 0.216, 0.39),
                (0.91, 0.169, 0.322, 0.32),
                (0.99, 0.071, 0.416, 0.23),
                (1, 0.012, 0.43, 0.18),
            ]:
                row = []
                for t in np.linspace(
                    0, 2 * pi, 12 if key in CARRIERS else 7, endpoint=False
                ):
                    chord = w * cos(t)
                    b = sign * (sweep + chord * cos(pitch))
                    h = chord * sin(pitch) + 0.021 * sin(t)
                    row.append(
                        (
                            x + radius * (u * cos(phase) - b * sin(phase)),
                            y + radius * (u * sin(phase) + b * cos(phase)),
                            z + radius * h,
                        )
                    )
                rows.append(row)
            a.loft("Nickel bronze", rows)
            for r, s in zip(rows[1:], rows[2:]):
                a.face("Polished edge", r[0], r[1], s[1], s[0])
        for j in range(8):
            xx = x + 0.41 * cos(j * pi / 4)
            yy = y + 0.41 * sin(j * pi / 4)
            a.rod("Bearing", (xx, yy, z + 0.55), (xx, yy, z + 0.65), 0.055, n=6)


def lincoln_trim(a, nodes):
    a.part("Stern fittings")
    for node in nodes:
        if not node["name"].startswith("Screw"):
            continue
        x, y, z = node["translation"]
        for dz, r, m in [
            (-2.38, 0.89, "Bearing"),
            (-2.17, 0.94, "Alloy"),
            (-1.89, 0.91, "Seal"),
            (-1.65, 0.95, "Alloy"),
            (-1.44, 0.93, "Bearing"),
            (-1.22, 0.82, "Nickel bronze"),
        ]:
            a.rod(m, (x, y, z + dz), (x, y, z + dz + 0.22), r, n=24)
        for s in [-1, 1]:
            a.rod(
                "Shaft support",
                (x, y, z - 2.52),
                (x + s * 1.82, y + 4.84, z - 5.1),
                0.33,
                0.56,
                n=12,
            )
        # Added rotating hardware is local to the existing glTF propeller pivot.
        a.part(node["name"])
        for depth, r, col in [
            (0.48, 0.44, "Polished edge"),
            (0.58, 0.379, "Bearing"),
            (0.64, 0.346, "Nickel bronze"),
            (0.81, 0.187, "Polished edge"),
        ]:
            a.rod(col, (0, 0, depth), (0, 0, depth + 0.07), r, n=24)
        for j in range(10):
            u = 0.305 * cos(j * pi / 5)
            v = 0.305 * sin(j * pi / 5)
            a.rod("Alloy", (u, v, 0.65), (u, v, 0.752), 0.046, n=6)
        a.part("Stern fittings")
    for x in [-8.112, 8.112]:
        for y in [-2, -2.45, -3.2, -4.52]:
            a.rod("Bearing", (x, y, 136), (x, y + 0.22, 136), 0.74, n=20)


def layout(key):
    bow = {
        LINCOLN: -137.6,
        "queen-elizabeth": -95,
        "kuznetsov": -98,
        "lha-america": -99,
    }.get(key, -100)
    return (-5 if key in RAMPS else 0), bow


def rise(key, z):
    if key not in RAMPS:
        return 0
    zs, hs = zip(*RAMPS[key])
    return float(np.interp(z, zs, hs))


def lights(a, key):
    a.part("Runway lights")
    centre, bow = layout(key)
    lin = key == LINCOLN

    def lens(x, z, col, r):
        y = (15.65 if lin else 10.21) + rise(key, z)
        a.rod("Inset", (x, y - 0.17, z), (x, y + 0.01, z), r * 1.38, r * 1.18, n=8)
        a.rod(col, (x, y + 0.01, z), (x, y + 0.098, z), r, r * 0.8, n=8)
        for m, d in [(col + "Inner", 1.84), (col + "Outer", 2.8)]:
            a.face(
                m,
                *[
                    (x + r * d * cos(k * pi / 4), y + 0.11, z + r * d * sin(k * pi / 4))
                    for k in range(8)
                ]
            )

    span = 6.6 if lin else 3.52
    start = 25 if lin else 61
    for j, z in enumerate(np.linspace(start, bow + 3, 42)):
        for side in [-1, 1]:
            lens(
                centre + side * span,
                z,
                "Green" if j == 0 else "Amber" if j > 35 else "Ice",
                0.213 if lin else 0.162,
            )
        if j % 2 == 0:
            lens(centre, z, "White", 0.12 if lin else 0.09)
    for k in range(-3, 4):
        lens(centre + k * span / 4, bow + 1.4, "Red", 0.17)
        lens(centre + k * span / 4, start + 2, "Green", 0.17)
    if lin:
        for z in range(-32, 135, 5):
            for s in (-1, 1):
                lens(
                    -0.157 * (129.6 - z) + s * 10.2,
                    z,
                    "Amber" if z > 110 else "Ice",
                    0.178,
                )
    else:
        for z in range(-58, 84, 6):
            lens(-10.48, z, "White" if z % 4 else "Amber", 0.123)


def attitude(yaw, pitch, bank):
    cy, sy = cos(yaw / 2), sin(yaw / 2)
    cx, sx = cos(pitch / 2), sin(pitch / 2)
    cz, sz = cos(bank / 2), sin(bank / 2)
    return [
        cy * sx * cz + sy * cx * sz,
        sy * cx * cz - cy * sx * sz,
        cy * cx * sz - sy * sx * cz,
        cy * cx * cz + sy * sx * sz,
    ]


def flight(key, plane):
    x, y, z = plane["translation"]
    centre, bow = layout(key)
    angle = 2 * atan2(plane["rotation"][1], plane["rotation"][3])
    r = (x - centre) / (1 - cos(angle))
    end = z - r * sin(angle)
    run = end - bow

    def smooth(v):
        v = max(0, min(1, v))
        return v * v * (3 - 2 * v)

    pos = []
    rot = []
    gear = []
    times = np.linspace(0, 9.4, 283)
    for t in times:
        # Ease away from parking on a tangent arc, settle, then accelerate.
        if t < 3.7:
            yaw = angle * (1 - smooth(t / 3.35))
            px = centre + r * (1 - cos(yaw))
            pz = end + r * sin(yaw)
            py = y
            pitch = bank = 0
        else:
            u = (t - 3.7) / 4.2
            travel = run * (u * u if u <= 1 else 1 + 2 * (u - 1))
            pz = end - travel
            air = max(0, bow - pz)
            ramp = key in RAMPS
            h = rise(key, pz)
            lip = atan2(rise(key, pz - 1.2) - rise(key, pz + 1.2), 2.4)
            lift = smooth((travel - run + 12) / 12)
            pitch = (
                lip * (1 - lift)
                + radians(14 if ramp else 9) * lift
                + radians(9) * smooth(air / 62)
            )
            py = (
                y
                + h
                + 0.52 * lift
                + air * ((0.24 if ramp else 0.115) + 0.105 * smooth(air / 70))
            )
            bank = -radians(15) * smooth((air - 14) / 65)
            yaw = -0.116 * smooth((air - 16) / 70)
            px = centre + 0.00073 * max(0, air - 16) ** 2
        pos.append([px, py, pz])
        rot.append(attitude(yaw, pitch, bank))
        gear.append([1, max(0.015, 1 - smooth((t - 8.07) / 0.68)), 1])
    return list(times), pos, rot, gear


def refit(raw, key):
    n = struct.unpack_from("<I", raw, 12)[0]
    g = json.loads(raw[20 : 20 + n])
    data = bytearray(raw[28 + n :])
    lin = key == LINCOLN
    if g.get("extras", {}).get("deckEdition") == 1:
        return raw, metrics(g)
    legacy = key in {"reef", "abyss"}
    if legacy:
        g["animations"] = [
            dict(name=name, channels=[], samplers=[])
            for name in ("Underway", "Propellers")
        ]
        for obj in g["nodes"]:
            unit, offset = (12, -10) if key == "reef" else (9.4, -16.05)
            obj.update(
                scale=[unit] * 3,
                translation=[0, offset, 0],
                rotation=[0, sqrt(0.5), 0, sqrt(0.5)],
            )
            if key == "abyss":
                # Remove the baked-in stationary screw before mounting the animated one.
                for prim in g["meshes"][obj["mesh"]]["primitives"]:

                    def array(i, dtype, width):
                        a = g["accessors"][i]
                        v = g["bufferViews"][a["bufferView"]]
                        return np.frombuffer(
                            data,
                            dtype=dtype,
                            count=a["count"] * width,
                            offset=v.get("byteOffset", 0) + a.get("byteOffset", 0),
                        )

                    pos = array(prim["attributes"]["POSITION"], "f", 3).reshape(-1, 3)
                    ac = g["accessors"][prim["indices"]]
                    tri = array(
                        prim["indices"], {5123: "H", 5125: "I"}[ac["componentType"]], 1
                    ).reshape(-1, 3)
                    keep = tri[pos[tri, 0].mean(1) > -9.85]
                    tri[: len(keep)] = keep
                    ac["count"] = keep.size
                    if "min" in ac:
                        ac.update(min=[int(keep.min())], max=[int(keep.max())])
                    del tri, pos
    # The old Lincoln export stores its last clip after all geometry and other clips.
    if g["animations"][-1]["name"] == "Jet":
        old = g["animations"].pop()
        idx = old["samplers"][0]["input"]
        view = g["accessors"][idx]["bufferView"]
        del data[g["bufferViews"][view]["byteOffset"] :]
        del g["bufferViews"][view:]
        del g["accessors"][idx:]
    g.setdefault("extras", {})["deckEdition"] = 1
    parts = Model(2)
    nodes = g["nodes"]
    ids = {p["name"]: i for i, p in enumerate(nodes)}
    if lin:
        # Move the blade plane aft of the original shaft ends in both poses.
        clip = next(c for c in g["animations"] if c["name"] == "Underway")
        for ch in clip["channels"]:
            node = nodes[ch["target"]["node"]]
            if (
                node["name"].startswith("Screw")
                and ch["target"]["path"] == "translation"
            ):
                node["translation"][2] += 1.05
                ac = g["accessors"][clip["samplers"][ch["sampler"]]["output"]]
                off = g["bufferViews"][ac["bufferView"]].get("byteOffset", 0) + ac.get(
                    "byteOffset", 0
                )
                np.frombuffer(data, dtype="<f4", count=ac["count"] * 3, offset=off)[
                    2::3
                ] += 1.05
                for bound in ("min", "max"):
                    if bound in ac:
                        ac[bound][2] += 1.05
    if lin:
        lincoln_trim(parts, nodes)
    else:
        drive(parts, key)
    if key in CARRIERS:
        plane = nodes[ids["Kestrel_9_Radome" if lin else "Exhibit"]]
        lights(parts, key)
        # Landing gear is a separate moving assembly, oriented with the aircraft.
        parts.part("FlightGear")
        scale = 1.61 if lin else 1
        for dx, dz in [(0, -1.64), (-0.65, 0.62), (0.65, 0.62)]:
            x, z = dx * scale, dz * scale
            parts.rod(
                "Alloy",
                (x, -0.17 * scale, z),
                (x, -0.59 * scale, z),
                0.052 * scale,
                n=8,
            )
            parts.rod(
                "Seal",
                (x - 0.09 * scale, -0.595 * scale, z),
                (x + 0.09 * scale, -0.595 * scale, z),
                0.17 * scale,
                n=12,
            )

    def add(arr, kind, target=None):
        v = np.asarray(arr, dtype="<u4" if kind == "INDEX" else "<f4")
        view = dict(buffer=0, byteOffset=len(data), byteLength=v.nbytes)
        if target:
            view["target"] = target
        ac = dict(
            bufferView=len(g["bufferViews"]),
            count=len(v),
            type="SCALAR" if kind == "INDEX" else kind,
            componentType=5125 if kind == "INDEX" else 5126,
        )
        if kind in ("VEC3", "SCALAR"):
            ac.update(
                min=np.atleast_1d(v.min(axis=0)).tolist(),
                max=np.atleast_1d(v.max(axis=0)).tolist(),
            )
        data.extend(v.tobytes())
        g["bufferViews"].append(view)
        g["accessors"].append(ac)
        return len(g["accessors"]) - 1

    mats = {}

    def material(code):
        if code in mats:
            return mats[code]
        if code in PAINT:
            hexcolor, metal, rough = PAINT[code]
            color = [(int(hexcolor[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
            m = dict(
                pbrMetallicRoughness=dict(
                    baseColorFactor=color + [1],
                    metallicFactor=metal,
                    roughnessFactor=rough,
                )
            )
        else:
            base = code.replace("Inner", "").replace("Outer", "")
            alpha = 1 if code == base else 0.19 if code.endswith("Inner") else 0.067
            m = dict(
                emissiveFactor=list(LAMPS[base]),
                pbrMetallicRoughness=dict(
                    baseColorFactor=[0, 0, 0, alpha],
                    metallicFactor=0,
                    roughnessFactor=1,
                ),
            )
            if alpha != 1:
                m["alphaMode"] = "BLEND"
            m["extensions"] = {
                "KHR_materials_emissive_strength": {
                    "emissiveStrength": 3.4 if alpha == 1 else 1.6
                }
            }
        m.update(name=code, doubleSided=True)
        mats[code] = len(g["materials"])
        g["materials"].append(m)
        return mats[code]

    if key in CARRIERS:
        g.setdefault("extensionsUsed", []).append("KHR_materials_emissive_strength")
    clips = {c["name"]: c for c in g["animations"]}

    def channel(clip, node, path, times, values):
        c = clips[clip]
        samplers = c["samplers"]
        c["channels"].append(
            dict(sampler=len(samplers), target=dict(node=node, path=path))
        )
        samplers.append(dict(input=times, output=values))

    if legacy:
        time = add([0, 2, 4, 6, 8], "SCALAR")
        route = add(
            [
                [0, offset + b, c]
                for b, c in [(0, 0), (0.7, -9), (0, -14), (-0.5, -9), (0, 0)]
            ],
            "VEC3",
        )
        for idx in range(len(nodes)):
            channel("Underway", idx, "translation", time, route)
    for name, groups in parts.parts.items():
        if name in ids:
            mesh = g["meshes"][nodes[ids[name]]["mesh"]]
        else:
            mesh = dict(name=name, primitives=[])
            idx = ids[name] = len(nodes)
            item = dict(
                name=name, mesh=len(g["meshes"]), translation=list(parts.origins[name])
            )
            if name == "FlightGear":
                item.update(
                    translation=plane["translation"], rotation=plane["rotation"]
                )
            nodes.append(item)
            g["scenes"][0]["nodes"].append(idx)
            g["meshes"].append(mesh)
            x, y, z = item["translation"]
            motion = 24 if lin else 14
            channel(
                "Underway",
                idx,
                "translation",
                add([0, 2, 4, 6, 8], "SCALAR"),
                add(
                    (
                        [
                            [x, y + b, z + c]
                            for b, c in [(0, 0), (1, -14), (0, -24), (-1, -14), (0, 0)]
                        ]
                        if lin
                        else [
                            [x, y + b, z + c]
                            for b, c in [
                                (0, 0),
                                (0.7, -9),
                                (0, -motion),
                                (-0.5, -9),
                                (0, 0),
                            ]
                        ]
                    ),
                    "VEC3",
                ),
            )
            if name.startswith("Screw"):
                for title, turns in [("Underway", 8), ("Propellers", 1)]:
                    steps = turns * 8
                    channel(
                        title,
                        idx,
                        "rotation",
                        add(np.linspace(0, turns, steps + 1), "SCALAR"),
                        add(
                            [
                                [0, 0, sin(t) * (-1 if x < 0 else 1), cos(t)]
                                for t in np.linspace(0, pi * turns, steps + 1)
                            ],
                            "VEC4",
                        ),
                    )
        for code, faces in groups.items():
            a = np.asarray(faces) - parts.origins[name]
            normals = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
            lens = np.linalg.norm(normals, axis=1)
            keep = lens > 1e-7
            normals = np.repeat(normals[keep] / lens[keep, None], 3, axis=0)
            packed = np.hstack((a[keep].reshape(-1, 3), normals)).astype("f")
            packed, indices = np.unique(packed, axis=0, return_inverse=True)
            mesh["primitives"].append(
                dict(
                    attributes=dict(
                        POSITION=add(packed[:, :3], "VEC3", 34962),
                        NORMAL=add(packed[:, 3:], "VEC3", 34962),
                    ),
                    indices=add(indices.flatten(), "INDEX", 34963),
                    material=material(code),
                )
            )
    if key in CARRIERS:
        times, pos, rot, gear = flight(key, plane)
        clips["Jet"] = dict(name="Jet", channels=[], samplers=[])
        g["animations"].append(clips["Jet"])
        time = add(times, "SCALAR")
        translation = add(pos, "VEC3")
        rotation = add(rot, "VEC4")
        for name, idx in ids.items():
            if name in ("Exhibit", "FlightGear") or name.startswith("Kestrel_9_"):
                channel("Jet", idx, "translation", time, translation)
                channel("Jet", idx, "rotation", time, rotation)
        channel("Jet", ids["FlightGear"], "scale", time, add(gear, "VEC3"))
    g["buffers"][0]["byteLength"] = len(data)
    j = json.dumps(g, separators=(",", ":"), allow_nan=False).encode()
    j += b" " * (-len(j) % 4)
    raw = (
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(j) + len(data), len(j), b"JSON")
        + j
        + struct.pack("<I4s", len(data), b"BIN\0")
        + data
    )
    return raw, metrics(g)


def metrics(g):
    tri = sum(
        g["accessors"][p["indices"]]["count"] // 3
        for n in g["nodes"]
        for p in g["meshes"][n["mesh"]]["primitives"]
    )
    return dict(
        triangles=tri, meshCount=len(g["meshes"]), materialCount=len(g["materials"])
    )


def camera_tracks(root, catalog):
    """Sample each actual jet clip for the optional follow view in model-viewer."""
    routes = {}
    for m in catalog["models"]:
        if m["category"] != "naval":
            continue
        raw = (root / m["file"]).read_bytes()
        n = struct.unpack_from("<I", raw, 12)[0]
        g = json.loads(raw[20 : 20 + n])
        jet = next(clip for clip in g["animations"] if clip["name"] == "Jet")
        a = g["accessors"][jet["samplers"][0]["output"]]
        v = g["bufferViews"][a["bufferView"]]
        path = np.frombuffer(
            raw, dtype="<f4", count=3 * a["count"], offset=28 + n + v["byteOffset"]
        ).reshape((-1, 3))
        routes[m["id"]] = path[::3].astype(float).round(3).tolist()
    (root / "assets" / "flight-paths.json").write_text(
        json.dumps(routes, separators=(",", ":")) + "\n"
    )
