from outfit import Outfit
from mesh import Model, pi, sin, cos
from math import sqrt

# Display proportions only. Keep each silhouette and deck plan independent.
specs = [
    ("gerald-ford", "USS Gerald R. Ford", "naval", 12.5, "78", "Jet"),
    ("arleigh-burke", "USS Arleigh Burke", "destroyers", 12, "51", "Missile"),
    ("zumwalt", "USS Zumwalt", "destroyers", 13, "1000", "Missile"),
    ("ticonderoga", "USS Ticonderoga", "cruisers", 10, "47", "Missile"),
    ("lha-america", "USS America", "naval", 13, "6", "Jet"),
    ("queen-elizabeth", "HMS Queen Elizabeth", "naval", 14, "08", "Jet"),
    ("kuznetsov", "Admiral Kuznetsov", "naval", 12, "063", "Jet"),
    ("nanchang", "Nanchang · Type 055", "destroyers", 12, "101", "Missile"),
    ("ssn-virginia", "USS Virginia", "submarines", 9, "774", None),
    ("ssgn-ohio", "USS Ohio", "submarines", 8, "726", None),
    ("jamaran", "Jamaran · جماران", "destroyers", 11, "76", "Missile"),
    ("makran", "Makran · مکران", "support-ships", 17, "441", "Helicopter"),
    ("bagheri", "Shahid Bagheri · شهید باقری", "drone-carriers", 16, "C110", "Drone"),
]


def build(i, q, *, frigate=None):
    key, name, cat, w, num, action = frigate or specs[i]
    a = Model(q)
    trim = Outfit(a)
    B = a.box
    R = a.rod
    sub = i in (8, 9)
    flat = cat == "naval" or i >= 11
    stealth = i == 2

    def pole(x, y, z, h, r=0.18, m="edge"):
        R(m, (x, y, z), (x, y + h, z), r, r * 0.73)

    def ring(x, y, z, r, m="chalk"):
        pts = [
            (x + r * cos(t * pi / 16), y, z + r * sin(t * pi / 16)) for t in range(32)
        ]
        for j in range(32):
            R(m, pts[j - 1], pts[j], 0.095, n=4)

    def serial(text, x, y, z, size, side=0):
        for j, ch in enumerate(text):
            for k in {
                "0": "abcdef",
                "1": "bc",
                "2": "abged",
                "3": "abgcd",
                "4": "fgbc",
                "5": "afgcd",
                "6": "afgecd",
                "7": "abc",
                "8": "abcdefg",
                "9": "abfgcd",
                "C": "afed",
                "F": "afge",
                "D": "bcdeg",
            }[ch]:
                u, v, l, h = dict(
                    a=(0, -1, 1, 0.14),
                    b=(0.5, -0.5, 0.14, 1),
                    c=(0.5, 0.5, 0.14, 1),
                    d=(0, 1, 1, 0.14),
                    e=(-0.5, 0.5, 0.14, 1),
                    f=(-0.5, -0.5, 0.14, 1),
                    g=(0, 0, 1, 0.14),
                )[k]
                d = (j - (len(text) - 1) * 0.5) * 1.45 + u
                if side:
                    B(
                        "chalk",
                        x,
                        y - v * size,
                        z - side * d * size,
                        0.08,
                        h * size,
                        l * size,
                    )
                else:
                    B("chalk", x + d * size, y, z + v * size, l * size, 0.07, h * size)

    def mast(x, y, z, h, scan=True):
        trim.lattice(x, y, z, h)
        for s in [-1, 1]:
            for t in [-1, 1]:
                R(
                    "slate",
                    (x + s * h * 0.14, y, z + t * h * 0.1),
                    (x + s * 0.35, y + h, z + t * 0.35),
                    0.21,
                    0.12,
                )
        for k in range(1, 6):
            v = y + k * h / 6
            B("steel", x, v, z, h * (0.75 - 0.08 * k), 0.24, 1.3)
            if q > 1:
                for s in (-1, 1):
                    pole(x + s * h * (0.375 - 0.04 * k), v, z, 1.4, 0.07)
        pole(x, y + h, z, 3, 0.14, "black")
        if scan:
            a.part("Scanner", x, y + h + 1, z)
            B("carbon", x, y + h + 1, z, 6.8, 1.38, 0.54)
            B("steel", x, y + h + 0.24, z, 7, 0.18, 0.78)
            for k in range(-3, 4):
                B("slate", x + k, y + h + 1, z, 0.08, 1.42, 0.61)
            a.part()

    def bridge(x, y, z, width, length, h, paint="fog"):
        trim.bridge(x, y, z, width, length, h)
        B(paint, x, y + 0.38 * h, z, width, h * 0.76, length, 0.88)
        B("steel", x, y + 0.76 * h, z, width * 1.14, 0.47, length * 1.06)
        B("glass", x, y + 0.86 * h, z, width, h * 0.2, length, 1.08)
        B("edge", x, y + h * 0.97, z, width * 1.15, 0.44, length * 1.1)
        for s in [-1, 1]:
            for j in range(-4, 5):
                B(
                    paint,
                    x + j * width * 0.117,
                    y + 0.86 * h,
                    z + s * length * 0.52,
                    0.15,
                    h * 0.22,
                    length * 0.07,
                )
            for j in range(-3, 4):
                B(
                    paint,
                    x + s * width * 0.52,
                    y + 0.86 * h,
                    z + j * length * 0.14,
                    width * 0.07,
                    h * 0.22,
                    0.16,
                )
            for j in range(-2, 3):
                B(
                    "glass",
                    x + s * width * 0.475,
                    y + h * 0.51,
                    z + j * length * 0.16,
                    0.2,
                    0.66,
                    0.9,
                )

    def funnel(x, y, z, b, h):
        B("steel", x, y + h / 2, z, b, h, b * 1.23, 0.78, 1.4)
        for s in (-1, 1):
            trim.grille(x + s * b * 0.44, y + h * 0.56, z + 0.77, b * 0.82, 2.96)
            R(
                "black",
                (x + s * b * 0.21, y + h, z + 1.4),
                (x + s * b * 0.21, y + h + 1.23, z + 1.4),
                b * 0.187,
            )
            trim.ladder(x + s * b * 0.51, y + 0.24, z - b * 0.18, h - 0.7)
        B("carbon", x, y + h, z + 1.4, b * 0.83, 1, b)
        for s in (-1, 1):
            for j in range(5):
                B(
                    "black",
                    x + s * b * 0.46,
                    y + h * 0.55 + j * 0.4,
                    z + 1,
                    0.13,
                    0.18,
                    b * 0.79,
                )

    if sub:

        def section(z, r):
            return [
                (cos(t * pi / 24) * w * r, sin(t * pi / 24) * w * r - w * 0.42, z)
                for t in range(48)
            ]

        rings = [
            (-100, 0.025),
            (-99, 0.38),
            (-96, 0.7),
            (-90, 0.91),
            (-80, 0.985),
            (-68, 1),
            (30, 1),
            (54, 0.96),
            (68, 0.82),
            (79, 0.6),
            (90, 0.29),
            (96, 0.17),
        ]
        a.loft("black", [section(*p) for p in rings])
        y = w * 0.58
        z = -46 if i == 8 else -54
        trim.submarine(i, w, y, z)
        B("carbon", 0, y - 0.26, z, 5, 1.6, 23, 0.66)
        R("black", (0, y, z), (0, y + 8, z), 1.94, 1.66)
        B("carbon", 0, y + 4, z, 3.8, 8, 13, 0.86)
        for j in [-1, 1]:
            R(
                "carbon",
                (0, y, z + j * 6.35),
                (0, y + 7.98, z + j * 5.5),
                1.89,
                1.6,
                n=24,
            )
        B("slate", 0, y + 8, z, 3.3, 0.24, 11)
        for k in range(5):
            pole(0, y + 7, z - 4 + k * 2, [4, 7, 5, 3, 5][k], 0.22, "slate")
        if i == 9:
            B("carbon", 0, y + 4, z, 18, 0.63, 3, 0.72)
        for s in [-1, 1]:
            B("carbon", s * 6, -3, 84, 11, 0.65, 9, 0.7)
            B("carbon", 0, -3 + s * 6, 86, 1, 9, 11, 0.52, 2 * s)
            for k in range(20):
                B("slate", s * 3, y - 0.52, -68 + k * 6, 0.43, 0.14, 1.33)
        if i == 9:
            B("carbon", 0, y - 0.55, -2, 10.6, 1.8, 76, 0.94)
            for s in [-1, 1]:
                for j in range(12):
                    R(
                        "black",
                        (s * 2.4, y, -34 + j * 5.7),
                        (s * 2.4, y + 0.44, -34 + j * 5.7),
                        2.08,
                    )
        else:
            for j in (-66, -30, 26):
                R("slate", (0, y - 0.3, j), (0, y + 0.1, j), 1.24)
            for s in [-1, 1]:
                B("carbon", s * 8, -4, -66, 10, 0.56, 6, 0.7)
    else:
        sections = (
            [
                (-100, 0.012),
                (-90, 0.48),
                (-72, 0.83),
                (-52, 0.98),
                (-28, 1),
                (44, 1),
                (78, 0.96),
                (97, 0.86),
            ]
            if i < 11
            else [
                (-100, 0.04),
                (-98, 0.42),
                (-90, 0.8),
                (-75, 1),
                (75, 1),
                (92, 0.91),
                (98, 0.68),
            ]
        )

        def hull(z, b, h):
            x = w * b * (1.07 - 0.026 * h if stealth else 0.91 + 0.012 * h)
            if h < 0:
                x *= 1 + h * h * -0.013
            if z < -90:
                z += h * (0.48 if stealth else -0.44)
            if z > 75 and h < 0:
                z += h * 1.2
            return x, z

        for low, high, col in [
            (-7, -5, "rust"),
            (-5, -0.65, "rust"),
            (-0.65, 0.22, "black"),
            (0.22, 5, "slate" if stealth else "steel"),
            (5, 8, "steel"),
        ]:

            def layer(h):
                row = [hull(z, b, h) for z, b in sections]
                return [(x, h, z) for x, z in row] + [(-x, h, z) for x, z in row[::-1]]

            # Open sides without caps across the bow.
            a.loft(col, [layer(low), layer(high)])
        a.loft(
            "deck",
            [
                [(x, 8.035, z) for x, _, z in layer(8)],
                [(x, 8.12, z) for x, _, z in layer(8)],
            ],
        )
        for s in (-1, 1):
            serial(num, s * w * 1.01, 4.6, -32, 1.42, s)
            if not stealth:
                for k in range(-10, 17):
                    x = s * w * (0.993 if k < 12 else 0.96)
                    if q > 1:
                        B("glass", x, 6.6, k * 4, 0.38, 0.46, 0.88)
                    if not flat and q > 1:
                        pole(x, 8, k * 4, 1.1, 0.065)
                        B("edge", x, 9.09, k * 4, 0.09, 0.09, 4.04)
            for k in range(6):
                B("slate", s * w * 0.72, 8.42, -42 + k * 22, 2, 0.68, 3)
                if q > 1:
                    for j in (-0.8, 0.8):
                        pole(s * w * 0.72, 8.72, -42 + k * 22 + j, 0.52, 0.23, "carbon")
    # Gold screws, shafts and rudders
    n = 1 if sub or i >= 11 else 4 if i in (0, 6) else 2
    for k in range(n):
        x = (k - (n - 1) / 2) * (4 if n == 4 else 8)
        y = -3.8
        z = 97 if sub else 92 - abs(x) * 0.52
        R("slate", (x, y, 74), (x, y, z), 0.6)
        if not sub:
            B("steel", x, y + 1, z + 4, 1, 7, 4, 0.64)
        a.part("Screw" + str(k), x, y, z)
        R("brass", (x, y, z - 1), (x, y, z + 1), 1, 0.38)
        for j in range(7):
            t = 2 * pi * j / 7

            def blade(r, u, d):
                return (x + r * cos(t + u), y + r * sin(t + u), z + d)

            a.face(
                "brass",
                blade(0.38, 0, -0.32),
                blade(2.45, 0.11, -0.3),
                blade(2.9, 0.48, 0),
                blade(2.34, 0.77, 0.43),
                blade(0.45, 0.47, 0.24),
            )
        a.part()
    if frigate:
        from frigates import outfit

        outfit(a, key, w, trim, mast, bridge, funnel, ring)
        return a.glb(action)
    trim.details(i, w)
    if sub:
        return a.glb(action)
    if flat:
        deck(a, i, w, num, action, bridge, mast, funnel, serial, ring)
    else:
        trim.escort(i, w, {1: 32, 2: 0, 3: 37, 7: 38, 10: 24}[i])
        # Low ships with aft landing spot
        ring(0, 8.22, 78, w * 0.72)
        for s in [-1, 1]:
            B("chalk", s * 2, 8.22, 78, 0.42, 0.06, 6)
        B("chalk", 0, 8.22, 78, 4, 0.06, 0.5)
        if stealth:
            B("steel", 0, 17, 1, 22, 18, 60, 0.57)
            B("slate", 0, 25, 2, 14, 1, 36)
            B("fog", 0, 26, 2, 14, 0.9, 36, 0.9)
            B("glass", 0, 23, -19, 14, 1, 2)
            R("steel", (0, 26, -8), (0, 28, -8), 0.28)
            a.part("Scanner", 0, 28, -8)
            B("slate", 0, 28, -8, 3.2, 0.6, 0.45)
            a.part()
            B("steel", 0, 12, 44, 21, 8, 27, 0.73)
            for s in (-1, 1):
                for j in range(6):
                    B("carbon", s * 8.84, 16 + j * 0.6, 14, 0.38, 0.31, 9)
        else:
            length = [0, 32, 0, 37, 0, 0, 0, 38, 0, 0, 24][i]
            h = 13 if i == 3 else 10 if i == 7 else 9
            B("steel", 0, 12, -23, w * 1.68, 8, length, 0.87)
            bridge(0, 15, -31, w * 1.25, length * 0.5, h)
            if i == 7:
                B("fog", 0, 25, -18, 10, 17, 13, 0.32)
                R("slate", (0, 33, -18), (0, 36, -18), 0.42)
                a.part("Scanner", 0, 35, -18)
                B("black", 0, 35, -18, 4, 0.8, 0.5)
                a.part()
            else:
                mast(0, 15 + h, -27, 18 if i == 1 else 15)
            for j in ([3, 32] if i in (1, 3) else [8]):
                funnel(0, 8, j, 10, 13 if i != 10 else 10)
            if i == 3:
                mast(0, 20, 31, 15, False)
            B("steel", 0, 12, 45, 16, 8, 26, 0.88)
            B("carbon", 0, 11.7, 58, 12, 6, 0.4)
            for j in range(7):
                B("slate", 0, 9 + j * 0.84, 58.3, 11, 0.58, 0.14)
            for s in (-1, 1):
                R("edge", (s * 5, 23, -29), (s * 5, 25, -29), 1.6, 1)
                B("fog", s * 8, 10, 18, 3, 2, 12, 0.7)
        for z in ([-68, -48] if stealth else [-70]):
            B("fog", 0, 10, z, 8, 4, 10, 0.66)
            R("steel", (0, 10, z), (0, 12, z - 11), 0.56, 0.28)
        for z in (-56, 21) if not stealth else (31,):
            for j in range(-3, 4):
                for k in range(5):
                    B("slate", j * 1.32, 8.29, z + k * 1.45, 1.21, 0.29, 1.31)
        z = -54 if not stealth else -60
        a.part("Exhibit", 0, 8.25, z)
        pole(0, 1.6, z, 7, 0.75, "chalk")
        R("orange", (0, 8, z), (0, 8.8, z), 0.58, 0.04)
        R("flare", (0, 1.6, z), (0, -3, z), 0.58, 0.03)
    return a.glb(action)


def deck(a, i, w, num, action, bridge, mast, funnel, serial, ring):
    B = a.box
    R = a.rod
    ramp = i in (5, 6, 12)
    # z, port edge, starboard edge, deck rise
    shape = {
        0: [
            (-100, -11, 12, 0),
            (-77, -12, 13, 0),
            (-54, -19, 17, 0),
            (-25, -25, 17, 0),
            (25, -23, 20, 0),
            (56, -17, 19, 0),
            (91, -13, 14, 0),
        ],
        4: [(-99, -10, 10, 0), (-79, -13, 13, 0), (92, -13, 13, 0)],
        5: [
            (-95, -14, -1, 5),
            (-83, -14, -1, 2),
            (-65, -14, -1, 0),
            (-64, -17, 14, 0),
            (68, -17, 14, 0),
            (92, -14, 13, 0),
        ],
        6: [
            (-98, -10, 11, 5),
            (-85, -11, 12, 2),
            (-65, -12, 13, 0),
            (-31, -22, 17, 0),
            (36, -20, 18, 0),
            (91, -12, 14, 0),
        ],
        11: [(-79, -14, 14, 0), (-61, -16, 16, 0), (44, -16, 16, 0)],
        12: [
            (-99, -11, 4, 5),
            (-83, -13, 5, 1.5),
            (-62, -15, 7, 0),
            (-34, -18, 12, 0),
            (64, -22, 15, 0),
        ],
    }[i]
    Outfit(a).carrier(i, w, shape)
    for (z, l, r, h), (v, u, t, g) in zip(shape, shape[1:]):

        def segment(z, l, r, h):
            return [
                (l, 10 + h, z),
                (r, 10 + h, z),
                (r, 9 + h, z),
                (r * 0.65, 7, z),
                (l * 0.65, 7, z),
                (l, 9 + h, z),
            ]

        a.loft("steel", [segment(z, l, r, h), segment(v, u, t, g)])
        a.face(
            "deck",
            (l, 10.04 + h, z),
            (u, 10.04 + g, v),
            (t, 10.04 + g, v),
            (r, 10.04 + h, z),
        )
        for x, p in [(l, u), (r, t)]:
            R("edge", (x, 10.12 + h, z), (p, 10.12 + g, v), 0.108, n=5)
        for x in [-10, -5, 0] if i != 11 else []:
            if x >= min(r, t):
                continue
            R(
                "ochre" if x == -5 else "edge",
                (x, 10.12 + h, z),
                (x, 10.12 + g, v),
                0.13 if x == -5 else 0.084,
                n=5,
            )
        if a.q > 1:
            for j in range(int((v - z) / 3)):
                p = j * 3 / (v - z)
                for x, s in [(l + (u - l) * p, -1), (r + (t - r) * p, 1)]:
                    B("carbon", x, 8.84 + h + (g - h) * p, z + j * 3, 0.6, 0.6, 2.46)
                    B(
                        "ochre",
                        x + s * 0.25,
                        9 + h + (g - h) * p,
                        z + j * 3,
                        0.3,
                        0.21,
                        0.39,
                    )
    if i in (0, 6):
        for x in (-19, -7):
            R("chalk", (x, 10.19, -42), (x + 11, 10.19, 86), 0.16, n=6)
        for j in range(25):
            B("chalk", -13 + j * 0.44, 10.2, -40 + j * 5, 0.35, 0.09, 2.8)
        for k in range(4):
            B("black", -4, 10.17, 52 + k * 5, 18, 0.13, 0.2)
    if i == 11:
        for z in [-53, 0, 28]:
            ring(0, 10.2, z, 10)
        for s in (-1, 1):
            for z in (-38, -18, 6, 31):
                B("ochre", s * 15, 10.44, z, 1, 0.76, 5)
    if i >= 11:
        z = 68 if i == 11 else 77
        bridge(0, 8, z, 26, 23, 16, "fog" if i == 11 else "slate")
        mast(0, 24, z, 8)
        funnel(0, 8, z + 15, 8, 18)
        for s in [-1, 1]:
            B("orange", s * 14, 12, z, 3, 3, 6, 0.67)
        if i == 11:
            R("ochre", (10, 8, 52), (10, 19, 52), 0.81)
            R("ochre", (10, 19, 52), (10, 18, 34), 0.62)
    else:
        serial(num, -4, 10.27, -48 if ramp else -74, 3)
        for j, z in enumerate({0: [30], 4: [-9], 5: [-28, 16], 6: [4]}[i]):
            x = {0: 14, 4: 9, 5: 12, 6: 12}[i]
            length = {0: 17, 4: 37, 5: 15, 6: 41}[i]
            B("steel", x, 14, z, 8, 8, length, 0.86)
            trim = Outfit(a)
            for s in (-1, 1):
                trim.bulkhead(x + s * 3.88, 10.21, z, length * 0.92, 4.25, s)
                trim.grille(x + s * 3.7, 15.54, z + length * 0.2, length * 0.38, 2.23)
                trim.ladder(x + s * 4.78, 10.54, z - 3, 7.5)
                B("steel", x + s * 4.09, 16.94, z, 2.18, 0.38, length * 0.98)
                trim.rail(
                    (x + s * 5, 17.1, z - length * 0.49),
                    (x + s * 5, 17.1, z + length * 0.49),
                )
                serial(num, x + s * 3.9, 15.44, z - length * 0.26, 1.07, s)
            bridge(x, 18, z - 2, 8, length * 0.76, 8)
            if i == 5 and not j:
                B("carbon", x, 29, z, 10, 2.6, 6)
            else:
                mast(x, 26, z, 10)
            for k in range(3):
                R(
                    "chalk",
                    (x - 3 + k * 3, 26, z - 5),
                    (x - 3 + k * 3, 28, z - 5),
                    1.23,
                    0.7,
                )
            if i in (4, 6):
                funnel(x, 18, z + 12, 6, 10)
        for s in [-1, 1]:
            for z in [-39, -12, 31, 58]:
                B("slate", s * w * 0.96, 5, z, 2.6, 2, 15)
                for k in range(5):
                    R(
                        "edge",
                        (s * w, 5, z - 6 + k * 3),
                        (s * w, 6.5, z - 6 + k * 3),
                        0.85,
                        0.72,
                    )

    if i == 11:
        a.airframes["osprey"] = {
            "Parked0": (0, 10.22, -53),
            "Parked1": (0, 10.22, 28),
            "Exhibit": (0, 10.22, 0),
        }
        return
    if i == 12:
        a.airframes["swift"] = {
            "Parked" + str(j): (3.25 if z < 0 else 10, 10.16, z)
            for j, z in enumerate(range(-51, 60, 14))
        }
        a.airframes["swift"]["Exhibit"] = (-5, 10.16, 29)
        return
    # Lincoln's two starboard groups and staggered port parking. Adapt to
    # shorter decks, the twin islands and the two ski jumps.
    rows = {
        0: [77, 71, 65, 59, 53, 47, 16, 10, 4, -2, -8, -14, -20, -26, -32, -38],
        4: [67, 61, 55, 49, 43, 37, 31, 25, -36, -42, -48, -54, -60, -66, -72, -78],
        5: [79, 73, 67, 61, 55, 49, 43, 37, 31, 1, -5, -11, -41, -47, -53, -59],
        6: [
            78,
            72,
            66,
            60,
            54,
            48,
            42,
            36,
            -23,
            -28.4,
            -33.8,
            -39.2,
            -44.6,
            -50,
            -55.4,
            -60.8,
        ],
    }[i]
    port = [76, 70, 43, 27, 21, 15, 9, 3]
    types = {
        0: ("f35-visual", "fa18"),
        4: ("f35-visual", "fa18"),
        5: ("f35-visual", "rafale"),
        6: ("mig29", "su27"),
    }[i]
    a.airframes = {k: {} for k in types}
    a.runway = -4.4 if i in (5, 6) else 0
    for j, z in enumerate(rows + port):
        stbd = j < 16
        angle = (
            ([66] * 8 + [79] * 5 + [65, 65, 60] + [-87, -87, -84] + [-70] * 5)[j]
            * pi
            / 180
        )
        left = next(
            k for k in range(len(shape) - 1) if shape[k][0] <= z < shape[k + 1][0]
        )
        first, last = shape[left : left + 2]
        axis = 2 if stbd else 1
        edge = first[axis] + (last[axis] - first[axis]) * (z - first[0]) / (
            last[0] - first[0]
        )
        x = edge + (-3.95 if stbd else 3.95)
        kind = types[(j // 4) % 2]
        ident = "Exhibit" if j == 0 else f"Parked{j:02}"
        a.airframes[kind][ident] = (x, 10.89, z)
        a.headings[ident] = angle
        if j == 0:
            continue
        for dx, dz in [(0, -1.66), (-0.64, 0.6), (0.64, 0.6)]:
            u = x + dx * cos(angle) + dz * sin(angle)
            v = z + dz * cos(angle) - dx * sin(angle)
            R("black", (u, 10.09, v), (u, 10.65, v), 0.095)
            B(
                "ochre",
                u - 0.17 * sin(angle),
                10.18,
                v - 0.17 * cos(angle),
                0.24,
                0.14,
                0.25,
            )
    if i == 4:
        a.airframes["osprey"] = {"Rescue": (0, 10.22, 82)}
