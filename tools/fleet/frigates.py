"""Frigate artwork and catalog entries for the fleet build."""

import hashlib
from math import sin, cos, pi

# Visual references are photographs on the linked encyclopedia pages.
studies = [
    ("alvand", "Alvand · الوند", 10.5, "71", "Iranian_frigate_Alvand"),
    ("richmond", "HMS Richmond", 11.8, "F239", "HMS_Richmond_(F239)"),
    ("aquitaine", "Aquitaine", 13.2, "D650", "French_frigate_Aquitaine"),
    ("sachsen", "Sachsen", 12.1, "F219", "German_frigate_Sachsen"),
    (
        "bergamini",
        "Carlo Bergamini",
        13.4,
        "F590",
        "Italian_frigate_Carlo_Bergamini_(F_590)",
    ),
    ("huanggang", "Huanggang · Type 054A", 11.25, "577", "Type_054A_frigate"),
]


def outfit(a, key, w, t, mast, bridge, funnel, ring):
    b = a.box
    r = a.rod

    def pedestal(z, y, diam, height, top=0.8, color="steel"):
        r(color, (0, y, z), (0, y + height, z), diam / 2, top * diam / 2, n=20)

    def scanner(z, y, width=8):
        pedestal(z, y, 1.4, 2)
        a.part("Scanner", 0, y + 2, z)
        b("black", 0, y + 2, z, width, 2.5, 1)
        for j in range(-6, 7):
            b("slate", j * width / 14, y + 2, z, 0.09, 2.56, 1.1)
        b("steel", 0, y + 0.75, z, width + 0.4, 0.17, 1.25)
        a.part()

    def house(z, l, height, width, top=0.87):
        b("steel", 0, 8 + height * 0.5, z, width, height, l, top)
        for s in [-1, 1]:
            t.bulkhead(s * width * 0.482, 8.48, z, l * 0.87, height * 0.56, s)
            t.grille(
                s * width * (0.5 - 0.38 * (1 - top)),
                8 + 0.78 * height,
                z + 2,
                l * 0.32,
                1.45,
            )
            t.ladder(s * (width * 0.48 + 0.41), 8.5, z - l * 0.3, height - 0.55)
            t.rail(
                (s * width * 0.49, 8.12, z + l * 0.46),
                (s * width * 0.49, 8.12, z - l * 0.46),
                0.92,
            )

    def hangar(z, l, h):
        house(z, l, h, 1.67 * w, 0.91)
        b("carbon", 0, 8 + h * 0.44, z + l * 0.478, 12, h * 0.86, l * 0.06)
        for j in range(12):
            b("slate", 0, 8.4 + j * h * 0.066, z + l * 0.512, 11, 0.38, 0.21)
        for s in [-1, 1]:
            t.rail(
                (s * w * 0.74, h + 8, z - 0.41 * l), (s * w * 0.74, h + 8, z + 0.41 * l)
            )
            t.dome(s * w * 0.56, 8 + h, z + 7, 1.2)
            t.pipe((s * 7, 8 + h, z - 6), (s * 7, 17 + h, z - 6), 0.08, "carbon")
            t.rafts(s * w * 0.842, 9, z + 5, s)

    def deckhouse(z, h):
        b("fog", 0, 8 + h / 2, z, 1.87 * w, h, 38, 0.68, 2)
        b("glass", 0, h + 8.74, z - 5, 1.31 * w, 1.48, 15, 1.05)
        b("steel", 0, h + 9.63, z - 5, 1.42 * w, 0.4, 16)
        for s in [-1, 1]:
            for k in range(9):
                b("fog", s * w * 0.668, h + 8.7, z - 11.8 + k * 1.72, 0.84, 1.65, 0.19)
            for k in range(5):
                b("glass", s * w * 0.769, 8 + h * 0.55, z - 7 + k * 3, 0.66, 0.68, 1.4)
            t.grille(s * w * 0.83, 8 + h * 0.36, z + 7, 6, 2)
            t.rail((s * w * 0.68, 9.8 + h, z - 12), (s * w * 0.68, 9.8 + h, z + 2))
        for j in range(-6, 7):
            b("edge", j * w * 0.103, h + 8.7, z - 12.72, 0.17, 1.61, 0.73)

    def tower(z, y, h, radome=False):
        b("steel", 0, y + h * 0.5, z, 11, h, 13, 0.44, 1)
        for s in [-1, 1]:
            b("slate", s * 3.73, y + h * 0.61, z + 0.65, 0.58, h * 0.3, 6)
            b("fog", s * 3.99, y + h * 0.61, z + 0.65, 0.14, h * 0.265, 5.5)
            t.pipe((s * 2, y + h, z), (s * 2, y + h + 5, z), 0.086, "slate")
        if radome:
            t.dome(0, y + h, z + 1, 3.3)
        else:
            scanner(z + 1, y + h)

    def boat(z):
        for s in [-1, 1]:
            x = s * w * 0.78
            b("carbon", x, 9.69, z, 3.41, 1.5, 11, 0.71)
            b("orange", x, 10.51, z, 2.87, 0.25, 8.6)
            b("glass", x, 11, z - 1, 1.73, 1.33, 2.6, 0.68)
            for k in [-4, 4]:
                t.pipe((x - s * 2, 8, z + k), (x - s * 2, 14, z + k), 0.31, "fog")
                t.pipe((x - s * 2, 14, z + k), (x, 14, z + k), 0.21, "steel")
                t.pipe((x, 14, z + k), (x, 10, z + k), 0.061, "black")

    for s in [-1, 1]:
        t.rail((s * w * 0.98, 8.18, -42), (s * w * 0.815, 8.18, -72))
        t.rail((s * w * 0.815, 8.18, -72), (s * 3.4, 8.18, -93))
        t.rail((s * w * 0.936, 8.18, 65), (s * w * 0.83, 8.18, 96))
        for j in range(6):
            b(
                "chalk",
                s * w * 0.939,
                1.28 + j * 0.37,
                -26,
                0.33,
                0.085,
                0.76 if j % 2 else 1.38,
            )
        for z in [-79, 89]:
            for u in [-1, 1]:
                x = s * 4 + u * 0.67
                r("black", (x, 8, z), (x, 9, z), 0.33)
                r("steel", (x, 9, z), (x, 9.2, z), 0.46)
        t.rafts(s * w * 0.81, 8.38, -9, s)
        for j in range(8):
            b("slate", s * w * 0.97, 4.7, -18 + j * 8, 0.13, 0.24, 5.9)
    t.pipe((0, 8, 96), (0, 15, 96), 0.11, "slate")
    t.pipe((0, 8, -97), (0, 12, -97), 0.1, "steel")
    if key == "alvand":
        house(-18, 43, 6, 16)
        bridge(0, 14, -29, 13, 16, 7)
        mast(0, 14, -15, 25)
        funnel(0, 8, 12, 9, 12)
        boat(24)
        house(43, 21, 6, 14)
        pedestal(45, 14, 5, 2)
        t.dome(0, 16, 45, 2.34)
        for s in [-1, 1]:
            t.pipe((s * 5, 14, -37), (0, 35, -15), 0.052, "carbon")
            t.pipe((s * 4, 14, 43), (0, 35, -15), 0.052, "carbon")
            t.rafts(s * 7.8, 9, 40, s)
        for z in (66, 78):
            pedestal(z, 8, 4, 2)
    elif key == "richmond":
        house(-23, 34, 8, 18)
        bridge(0, 16, -30, 14, 15, 8)
        tower(-14, 16, 18)
        funnel(0, 8, 3, 12, 14)
        boat(16)
        hangar(41, 34, 9)
        mast(0, 17, 34, 10, False)
        t.dome(0, 17, 45, 2.45)
        a.airframes["osprey"] = {"Rescue": (0, 8.32, 78)}
    elif key == "aquitaine":
        deckhouse(-23, 13)
        tower(-18, 21, 12, True)
        mast(0, 21, -9, 20)
        boat(7)
        funnel(0, 8, 17, 11, 16)
        hangar(43, 33, 10)
        mast(0, 18, 38, 13, False)
    elif key == "sachsen":
        house(-24, 40, 9, 20)
        bridge(0, 17, -33, 16, 15, 7)
        tower(-17, 17, 21)
        funnel(0, 8, 3, 10, 13)
        boat(16)
        hangar(42, 37, 10)
        b("steel", 0, 22, 35, 11, 8, 13, 0.67)
        b("carbon", 0, 28, 35, 15, 4.4, 3)
        for j in range(-7, 8):
            b("slate", j, 28, 35, 0.1, 4.42, 3.1)
    elif key == "bergamini":
        deckhouse(-22, 12)
        tower(-18, 20, 14, True)
        boat(5)
        for s in (-1, 1):
            t.dome(s * 6, 20, -11, 1.7)
        funnel(0, 8, 16, 12, 14)
        hangar(43, 34, 11)
        mast(0, 19, 36, 14)
        pedestal(52, 19, 4.8, 2)
    else:
        house(-21, 36, 7, 19)
        bridge(0, 15, -29, 15, 17, 7)
        mast(0, 15, -14, 23)
        boat(3)
        funnel(0, 8, 17, 12, 14)
        t.dome(0, 23, 17, 2.43)
        hangar(43, 34, 8)
        mast(0, 16, 36, 9, False)
        for s in (-1, 1):
            t.dome(s * 6, 15, -12, 1.67)
    if key != "alvand":
        ring(0, 8.24, 78, 8)
        for s in [-1, 1]:
            b("chalk", s * 2, 8.22, 78, 0.42, 0.06, 6)
            for j in range(13):
                b("chalk", s * 8.5, 8.22, 62 + j * 2.56, 0.21, 0.07, 1.23)
        b("chalk", 0, 8.22, 78, 4, 0.06, 0.5)
    pedestal(-68, 8, 7, 1)
    if key == "alvand":
        for j in range(6):
            pedestal(-68, 9 + j * 0.78, 8 * cos(j * 0.246), 0.79, 0.94, "fog")
    else:
        b("fog", 0, 11, -68, 7.8, 4.6, 9, 0.62)
    r("slate", (0, 12, -68), (0, 14, -78), 0.51, 0.26)
    for k in range(-3, 4):
        for j in range(5):
            b("slate", k * 1.24, 8.17, -56 + j * 1.38, 1.12, 0.12, 1.21)
    a.part("Exhibit", 0, 8.25, -53)
    r("chalk", (0, 1.6, -53), (0, 8, -53), 0.67)
    r("orange", (0, 8, -53), (0, 8.75, -53), 0.58, 0.05)
    r("flare", (0, 1.6, -53), (0, -3, -53), 0.58, 0.03)


def register(out, catalog, index):
    from ships import build

    keys = {entry[0] for entry in studies}
    catalog["models"] = [m for m in catalog["models"] if m["id"] not in keys]
    catalog["categories"] = [c for c in catalog["categories"] if c["id"] != "frigates"]
    catalog["categories"].insert(
        2,
        dict(
            id="frigates", name="Frigates", description="Six frigate exterior studies."
        ),
    )
    for key, name, width, num, wiki in studies:
        m = dict(
            id=key,
            name=name,
            version="0.2.0",
            category="frigates",
            fleet=True,
            description=f"{name} · {num} · stylized frigate. Visual animation only.",
            license="CC BY 4.0",
            licenseUrl="https://creativecommons.org/licenses/by/4.0/",
            attribution="Artwork by AtlasForge 3D. Credit AtlasForge 3D and indicate changes. No official affiliation.",
        )
        index[key] = {}
        for mode, q in [("original", 2), ("lite", 1), ("detail", 4)]:
            raw, stats = build(
                1, q, frigate=(key, name, "frigates", width, num, "Missile")
            )
            from carrier import refit

            raw, details = refit(raw, key)
            stats.update(details)
            path = (
                f"models/{key}/{key}-0.2.0.glb"
                if mode == "original"
                else f"variants/{mode}/{key}.glb"
            )
            f = out / path
            f.parent.mkdir(exist_ok=True, parents=True)
            f.write_bytes(raw)
            stats.update(
                file=path, sizeBytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()
            )
            if mode == "original":
                m.update(stats)
                (f.parent / "README.txt").write_text(
                    f"{name}\n{m['attribution']}\n{m['licenseUrl']}\nVisual reference https://en.wikipedia.org/wiki/{wiki}\n"
                )
            else:
                index[key][mode] = stats
        catalog["models"].append(m)
        print(key, m["triangles"], flush=True)
