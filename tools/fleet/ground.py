"""Original miniature vehicle artwork. Motion curves are illustrative, in local art units."""

import defense, launcher_art
from mesh import Model, palette
from math import sin, cos, pi
from pathlib import Path
import numpy as np, json, hashlib

palette.update(
    fern="667457",
    sand="bca278",
    ice="70e3eb",
    olive="414937",
    rubber="1b2124",
    ocean="426678",
)
names = [
    "Ridge 8",
    "Ember 6",
    "Granite 10",
    "Aegis Field",
    "Citadel Sky",
    "Halo Array",
    "Beacon Arc",
    "Orion Panel",
]


# Creative pairings of existing display artwork, unrelated to real equipment.
displays = ("aim120", "asraam", "iris-t", "pl12", "derby")


def build(i, q, source=None):
    a = Model(q)
    B, R = a.box, a.rod
    paint = ["fern", "sand", "olive", "ocean", "fern", "sand", "ocean", "olive"][i]
    axes = [4, 3, 5, 4, 3, 3, 4, 4][i]
    styled = i < 5
    a.compact = i < 3
    B("carbon", 0, 1, 0, 2.48, 0.43, 9.8)
    B(paint, 0, 1.44, 0, 2.92, 0.5, 9.7)
    B("black", 0, 1, -5, 3, 0.46, 0.35)
    if not styled:
        B(paint, 0, 2.53, -3.77, 2.95, 2, 2.12, 0.94, 0.06)
        B("rubber", 0, 2.92, -4.8, 2.76, 0.98, 0.11)
        B("deck", 0, 3.58, -3.75, 2.96, 0.14, 2.22)
        B("black", 0, 1.88, -4.89, 1.55, 0.77, 0.16)
        for n in range(5):
            B("slate", 0, 1.61 + n * 0.137, -5, 1.46, 0.045, 0.1)
    wheels = (
        [-3.72, 2.2, 3.87]
        if axes == 3
        else [-3.8, -2.16, 2.13, 3.77] if axes == 4 else [-3.8, -2.16, 0.48, 2.13, 3.77]
    )
    for side in (-1, 1):
        s = side
        if not styled:
            B("glass", s * 0.68, 2.92, -4.88, 1.26, 0.83, 0.055)
            B("chalk", s * 1.1, 1.68, -4.92, 0.5, 0.26, 0.13)
            B("orange", s * 1.36, 1.68, -4.94, 0.11, 0.27, 0.15)
            B("glass", s * 1.431, 2.9, -3.84, 0.08, 0.84, 1.41)
            B("carbon", s * 1.5, 2.27, -3.33, 0.1, 0.07, 0.32)
            B("deck", s * 1.66, 3.03, -4.42, 0.44, 0.065, 0.07)
            B("rubber", s * 1.85, 2.84, -4.42, 0.13, 0.48, 0.27)
            B("ochre", s * 1.02, 3.73, -3.48, 0.21, 0.18, 0.3)
        B("slate", s * 1.28, 1.96, -2.38, 0.44, 1.56, 0.46)
        B("carbon", s * 1.24, 1.16, -0.61, 0.66, 0.79, 1.33)
        B("rust", s * 1.17, 1.26, 4.91, 0.44, 0.18, 0.15)
        if not styled:
            for k in range(3):
                B("edge", s * 1.33, 1.78 + k * 0.095, -4.07, 0.31, 0.046, 0.48)
            for k in range(5):
                B("steel", s * 1.48, 1.19, -1.05 + k * 0.225, 0.21, 0.42, 0.035)
            B("edge", s * 1.446, 2.19, -4.2, 0.06, 0.17, 0.34)
            B("ochre", s * 1.46, 2.19, -4.43, 0.06, 0.17, 0.09)
            R("black", (s * 0.91, 2.51, -4.934), (s * 0.4, 2.83, -4.934), 0.024, n=5)
            B("carbon", s * 1.456, 2.91, -3.48, 0.044, 0.88, 0.05)
            for j in range(4):
                B("slate", s * 1.41, 1.98 + j * 0.14, -2.88, 0.085, 0.055, 0.29)
        for j in range(12):
            B(
                "chalk" if j % 3 == 0 else "ochre",
                s * 1.47,
                1.49,
                -1.19 + j * 0.38,
                0.042,
                0.074,
                0.18,
            )
        for axle, z in enumerate(wheels):
            x = s * 1.38

            B("deck", x, 1.57, z, 0.9, 0.12, 1.59)
            a.part(f"Axle{axle}", 0, 0.78, z)

            def wheel(m, b, e, r):
                R(m, (s * b, 0.78, z), (s * e, 0.78, z), r, n=8 + 4 * q)

            wheel("rubber", 1.03, 1.71, 0.718)
            wheel("black", 1.68, 1.74, 0.52)
            wheel(paint, 1.72, 1.78, 0.425)
            wheel("carbon", 1.77, 1.82, 0.218)
            if q > 1:
                for j in range(8):
                    t = j * pi / 4
                    B(
                        "edge",
                        s * 1.79,
                        0.78 + 0.32 * sin(t),
                        z + 0.32 * cos(t),
                        0.045,
                        0.066,
                        0.066,
                    )
                for t in np.linspace(0, 2 * pi, 18, endpoint=False):
                    R(
                        "rubber",
                        (s * 1.08, 0.78 + 0.7 * sin(t), z + 0.7 * cos(t)),
                        (s * 1.67, 0.78 + 0.7 * sin(t), z + 0.7 * cos(t)),
                        0.06,
                        n=4,
                    )
            a.part()
    B(paint, 0, 2.16, -1.52, 2.71, 1.1, 1.08)
    for s in (-1, 1):
        for j in range(7):
            B("glass", s * 1.36, 1.9 + j * 0.095, -1.53, 0.04, 0.05, 0.84)
    R("slate", (0, 1.69, 1.75), (0, 2.02, 1.75), 1.24, n=24)
    if i < 5:
        pivot = (0, 4.19, 3.72)
        length = [6.89, 6.29, 7.08, 6.02, 6.51][i]
        rear = 4.48
        front = rear - length
        cols = [3, 2, 4, 2, 3][i]
        rows = [1, 2, 1, 2, 2][i]
        pitch = 3.08 / cols
        height = [1.03, 1.32, 0.91, 1.34, 1.03][i]
        for side in (-1, 1):
            x = side * 1.66
            B(paint, x, 2.98, 3.63, 0.3, 2.68, 2.05, 0.57)
            R("deck", (x, 4.19, 3.72), (side * 1.89, 4.19, 3.72), 0.46, n=18)
            R("edge", (side * 1.89, 4.19, 3.72), (side * 1.95, 4.19, 3.72), 0.24, n=16)
            for j in range(3):
                B("deck", x, 2.05 + 0.22 * j, 3.57, 0.32, 0.09, 1.08)
        a.part("Cradle", *pivot)
        B("deck", 0, 3.54, rear - length / 2, 3.15, 0.29, length)
        for side in (-1, 1):
            B("steel", side * 1.51, 3.33, rear - length / 2, 0.13, 0.22, length)
            for j in range(6):
                B(
                    "ochre" if j % 2 else "black",
                    side * 1.59,
                    3.53,
                    front + 0.28 + j * 0.2,
                    0.05,
                    0.18,
                    0.2,
                )
        for col in range(cols):
            for row in range(rows):
                x = (col - (cols - 1) / 2) * pitch
                y = 3.69 + height * (row + 0.5)
                z = rear - length / 2
                if i in (1, 3):
                    r = 0.465 * height
                    R(paint, (x, y, rear), (x, y, front), r, n=28)
                    for h in (0, 0.08, 0.35, 0.61, 0.88, 0.98):
                        zz = rear - h * length
                        R("deck", (x, y, zz), (x, y, zz - 0.125), r * 1.055, n=28)
                    R("black", (x, y, front), (x, y, front - 0.13), r * 0.94, n=28)
                    R("rubber", (x, y, rear), (x, y, rear + 0.04), r * 0.81, n=20)
                else:
                    B(paint, x, y, z, pitch * 0.93, height * 0.92, length)
                    B("black", x, y, front - 0.055, pitch * 0.86, height * 0.8, 0.14)
                    for h in (0.015, 0.22, 0.53, 0.79, 0.985):
                        B("slate", x, y, rear - length * h, pitch * 0.99, height, 0.12)
                    B("deck", x, y, rear + 0.02, pitch * 0.81, height * 0.72, 0.075)
                B("edge", x, y + height * 0.47, front + 0.66, 0.34, 0.05, 0.25)
        if i < 3:
            launcher_art.casing(a, i, front, rear, cols, height)
        else:
            defense.frame(a, i == 3, paint, front, rear)
        # Keep the imported mesh in its original local space for all three variants.
        size = [0.675, 0.65, 0.615, 0.64, 0.66][i]
        offset = (x, y - pivot[1], front + 4 * size + 0.22 - pivot[2])
        a.displays["Comet"] = (
            source,
            tuple(p + v for p, v in zip(pivot, offset)),
            size,
        )
        a.part()
        if i < 3:
            defense.skin(a, i == 0, paint, wheels, launcher=i)
            launcher_art.body(a, i, paint)
        else:
            B(paint, 0, 1.89, 5.94, 1.28, 0.48, 2.99)
            R("carbon", (0, 1.77, 7.18), (0, 5.5, 7.18), 0.105)
            R("steel", (0, 1.99, 7.18), (0, 3.33, 7.18), 0.165)
            defense.skin(a, i == 3, paint, wheels)
            defense.scanner(a, i == 3, paint)
    else:
        R("deck", (0, 2, 1.75), (0, 4.14, 1.75), 0.43)
        for s in (-1, 1):
            R(paint, (s * 1.22, 1.71, 2.12), (0, 3.75, 1.75), 0.14)
            B(paint, s * 1.14, 2.11, 4, 0.58, 0.89, 1.24)
        a.part("Scanner", 0, 4.14, 1.75)
        R("steel", (0, 4, 1.75), (0, 4.6, 1.75), 0.6, n=18)
        if i == 6:

            def ring(r):
                return [
                    (r * cos(t), 6.21 + r * sin(t), 2.19 - 0.24 * r * r)
                    for t in np.linspace(0, 2 * pi, 24, endpoint=False)
                ]

            for j in range(1, 7):
                u, v = ring((j - 1) * 0.33), ring(j * 0.33)
                for k in range(24):
                    a.face("fog" if k % 2 else "edge", u[k - 1], v[k - 1], v[k], u[k])
            for p in ring(1.98)[::3]:
                R("steel", p, (0, 6.21, -0.28), 0.027, n=5)
            B("ochre", 0, 6.21, -0.28, 0.26, 0.26, 0.35)
        else:
            w, h = (5, 2.12) if i == 5 else (3.68, 3.74)
            B(paint, 0, 4.45 + h / 2, 1.75, w, h, 0.48)
            for s in (-1, 1):
                for j in range(8):
                    for k in range(4):
                        B(
                            "glass" if s < 0 else "deck",
                            (j - 3.5) * w / 8,
                            4.45 + (k + 0.5) * h / 4,
                            1.75 + s * 0.265,
                            w / 8 - 0.049,
                            h / 4 - 0.04,
                            0.08,
                        )
                B("ice", 0, 4.56, 1.75 + s * 0.33, w - 0.28, 0.048, 0.055)
                B("orange", s * (w / 2 - 0.1), 4.53 + h, 1.75, 0.15, 0.19, 0.18)

    def animate(clip, spin, origins):
        for label in (["Drive", "Elevate", "Launch"] if i < 5 else ["Drive"]) + (
            ["Radar"] if i >= 3 else []
        ):
            track = clip(label)
            times = np.linspace(0, 5, 81)

            def ease(t):
                u = max(0, min(t, 1))
                return u * u * (3 - 2 * u)

            if label == "Drive":
                for name, (x, y, z) in origins.items():
                    track(
                        name,
                        "translation",
                        times,
                        [[x, y, z + 1.46 * sin(t * 2 * pi / 5)] for t in times],
                    )
                    if name.startswith("Axle"):
                        phases = [0.96 * sin(t * 2 * pi / 5) for t in times]
                        track(
                            name,
                            "rotation",
                            times,
                            [[sin(t), 0, 0, cos(t)] for t in phases],
                        )
            if label in ("Launch", "Elevate"):
                angles = [
                    (0.78 + i * 0.074) * ease(t / 1.58) * (1 - ease((t - 3.48) / 1.52))
                    for t in times
                ]
                for name in ("Cradle", "Comet"):
                    track(
                        name,
                        "rotation",
                        times,
                        [[sin(t / 2), 0, 0, cos(t / 2)] for t in angles],
                    )
                # Rotate the whole collectible about the same art pivot as the rack.
                positions = []
                for v, t in zip(times, angles):
                    dx, dy, dz = offset
                    if label == "Launch" and v < 4.5:
                        dz -= 10.8 * ease((v - 1.76) / 1.7)
                    positions.append(
                        [
                            dx,
                            pivot[1] + dy * cos(t) - dz * sin(t),
                            pivot[2] + dy * sin(t) + dz * cos(t),
                        ]
                    )
                track("Comet", "translation", times, positions)
                if label == "Launch":
                    track(
                        "Comet",
                        "scale",
                        [0, 3.18, 3.47, 4.52, 4.64],
                        [[size * w] * 3 for w in (1, 1, 0, 0, 1)],
                    )
            if i >= 3 and label in ("Radar", "Drive", "Launch"):
                spin(track, "Scanner", "y", 1, 5)

    return a.glb(None, animate)


def register():
    root = Path("dist")
    c = json.loads((root / "catalog.json").read_text())
    variants = json.loads((root / "variants/index.json").read_text())
    c["version"] = "0.3.0"
    for cat in c["categories"]:
        if cat["id"] == "launch-props":
            cat.update(
                name="Launchers & air defense",
                description="Mobile launchers and air defense artwork.",
            )
        if cat["id"] == "mobile-radar":
            cat.update(
                name="Radar systems", description="Mobile dishes and rotating arrays."
            )
    for i, name in enumerate(names):
        key = name.lower().replace(" ", "-")
        label = ["Launcher"] * 3 + ["Air defense"] * 2 + ["Radar"] * 3
        m = dict(
            id=key,
            name=name + " · " + label[i],
            description="Fictional animated "
            + label[i].lower()
            + " vehicle. Visual effects only.",
            category="mobile-radar" if i >= 5 else "launch-props",
            motion=True,
            version="0.1.0",
            license="CC BY 4.0",
            licenseUrl="https://creativecommons.org/licenses/by/4.0/",
            attribution=name
            + " by AtlasForge 3D. Credit the artist, link to CC BY 4.0 and indicate changes.",
        )
        if i < 5:
            art = next(item for item in c["models"] if item["id"] == displays[i])
            m["displayModel"] = art["id"]
            m["description"] += " Featuring the " + art["name"] + " display model."
            m["attribution"] += (
                " Includes a scaled, animated adaptation. " + art["attribution"]
            )
        variants[key] = {}
        for mode, q in [("original", 2), ("lite", 1), ("detail", 4)]:
            source = None
            if i < 5:
                source = (art if mode == "original" else variants[art["id"]][mode])[
                    "file"
                ]
            raw, stats = build(i, q, source)
            path = (
                f"models/{key}/{key}-0.1.0.glb"
                if mode == "original"
                else f"variants/{mode}/{key}.glb"
            )
            f = root / path
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(raw)
            stats.update(
                file=path, sizeBytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()
            )
            if mode == "original":
                m.update(stats)
            else:
                variants[key][mode] = stats
        c["models"] = [x for x in c["models"] if x["id"] != key] + [m]
        print(key, m["triangles"], m["sizeBytes"])

    def write(p, o):
        Path(p).write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n")

    for base in ("dist", "sdk"):
        write(base + "/catalog.json", c)
    write(root / "variants/index.json", variants)
    p = Path("sdk/index.js")
    p.write_text(
        "const catalog = "
        + json.dumps(c, ensure_ascii=False, separators=(",", ":"))
        + ";\n"
        + p.read_text().split("\n", 1)[1]
    )
    p = Path("sdk/package.json")
    pkg = json.loads(p.read_text())
    pkg["version"] = c["version"]
    p.write_text(json.dumps(pkg, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    register()
