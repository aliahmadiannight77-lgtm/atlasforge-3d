"""Exterior dressings for the maritime studies, batched per paint finish."""

from math import pi, sin, cos, ceil, dist


class Outfit:
    def __init__(self, a):
        self.a = a
        self.b = a.box
        self.r = a.rod
        self.q = a.q

    def pipe(self, p, t, d=0.055, m="edge"):
        self.r(m, p, t, d, n=5)

    def rail(self, p, t, h=0.85):
        x, y, z = p
        u, v, w = t
        for f in ([1, 0.52] if self.q > 1 else [1]):
            self.pipe((x, y + h * f, z), (u, v + h * f, w), 0.045, "edge")
        n = ceil(dist(p, t) / 1.55)
        for j in range(n + 1):
            X = x + (u - x) * j / n
            Z = z + (w - z) * j / n
            Y = y + (v - y) * j / n
            self.b("steel", X, Y + h * 0.5, Z, 0.085, h, 0.085)

    def dome(self, x, y, z, r):
        self.r("slate", (x, y, z), (x, y + 0.38 * r, z), 0.91 * r, n=12)
        self.a.loft(
            "chalk",
            [
                [
                    (
                        x + r * cos(j * pi / 8) * cos(t),
                        y + r * (0.54 + sin(t)),
                        z + r * sin(j * pi / 8) * cos(t),
                    )
                    for j in range(16)
                ]
                for t in [-0.21, 0.08, 0.52, 0.93, 1.29, 1.52]
            ],
        )

    def ladder(self, x, y, z, h):
        for t in (-0.32, 0.32):
            self.b("edge", x, y + h * 0.5, z + t, 0.073, h, 0.061)
        for j in range(int(h / 0.39)):
            self.b("slate", x, y + 0.21 + j * 0.39, z, 0.09, 0.07, 0.66)

    def grille(self, x, y, z, w, h):
        self.b("slate", x, y, z, 0.2, h + 0.22, w + 0.18)
        self.b("black", x, y, z, 0.24, h, w)
        for k in range(int(h / 0.21)):
            self.b("steel", x, y - h * 0.47 + k * 0.21, z, 0.3, 0.073, w)

    def bulkhead(self, x, y, z, l, h, s):
        b = self.b
        for k in range(1, int(l / 3)):
            u = z - l / 2 + k * 3
            b("slate", x, y + h / 2, u, 0.23, h, 0.064)
            if k % 3 == 0:
                self.grille(x, y + h * 0.65, u + 1.47, 2.21, 1.14)
            else:
                b("slate", x, y + 1.25, u + 1.3, 0.21, 2.42, 1.28)
                b("fog", x + s * 0.11, y + 1.25, u + 1.3, 0.16, 2.21, 1.1)
                b("carbon", x + s * 0.22, y + 1.83, u + 1.3, 0.08, 0.49, 0.62)
                b("ochre", x + s * 0.23, y + 1.11, u + 1.02, 0.065, 0.08, 0.24)
                if self.q > 1:
                    for j in range(3):
                        b(
                            "slate",
                            x + s * 0.2,
                            y + 0.6 + j * 0.6,
                            u + 1.85,
                            0.1,
                            0.15,
                            0.14,
                        )
        b("steel", x + s * 0.43, y, z, 1.25, 0.18, l + 0.22)
        self.rail((x + s, y, z - l * 0.5), (x + s, y, z + l * 0.5))
        b("edge", x + s * 0.11, y + h - 0.16, z, 0.3, 0.14, l)

    def bridge(self, x, y, z, w, l, h):
        b = self.b
        for s in [-1, 1]:
            # bridge wing, lookout shelter and catwalk
            xx = x + s * w * 0.48
            self.bulkhead(xx, y + 0.42, z, l * 0.92, h * 0.39, s)
            u = x + s * (w * 0.56 + 1.07)
            b("slate", u, y + h * 0.726, z, 2.6, 0.39, l * 0.82)
            self.rail(
                (u + 1.23 * s, y + 0.75 * h, z - 0.4 * l),
                (u + 1.23 * s, y + 0.75 * h, z + 0.4 * l),
            )
            for t in [-1, 1]:
                k = z + l * 0.4 * t
                self.rail(
                    (u + 1.23 * s, y + 0.75 * h, k), (u - 1.23 * s, y + 0.75 * h, k)
                )
                self.pipe(
                    (u + s, y + h * 0.701, k), (xx, y + h * 0.45, k), 0.14, "steel"
                )
                self.pipe(
                    (u, y + h * 0.76, k - 0.74 * t),
                    (u, y + h * 0.94, k - 0.74 * t),
                    0.1,
                    "carbon",
                )
                b(
                    "rust" if s == -1 else "ochre",
                    u,
                    y + h * 0.96,
                    k - 0.74 * t,
                    0.36,
                    0.25,
                    0.36,
                )
            self.ladder(x + s * (w * 0.51 + 0.15), y + 0.6, z - l * 0.29, h * 0.67)
            b("steel", x, y + 0.44 * h, z + s * l * 0.487, w * 0.94, 0.3, 0.85)
            for j in range(5):
                b(
                    "glass",
                    x + (j - 2) * w * 0.164,
                    y + 0.55 * h,
                    z + s * l * 0.464,
                    w * 0.125,
                    0.62,
                    0.67,
                )
            for j in [-1, 1]:
                self.dome(
                    x + s * w * 0.39,
                    y + h + 0.08,
                    z + j * l * 0.38,
                    0.69 if j < 0 else 1.02,
                )
                self.pipe(
                    (x + s * w * 0.54, y + h, z + j * l * 0.49),
                    (x + s * w * 0.54, y + h + 3 + j, z + j * l * 0.49),
                    0.056,
                    "slate",
                )
            self.rail(
                (x - w * 0.53, y + h + 0.1, z + s * l * 0.52),
                (x + w * 0.53, y + h + 0.1, z + s * l * 0.52),
                0.63,
            )
            self.rail(
                (x + s * w * 0.53, y + h + 0.1, z - l * 0.52),
                (x + s * w * 0.53, y + h + 0.1, z + l * 0.52),
                0.63,
            )
        for j in range(3):
            b("slate", x, y + 0.69 * h, z - l * 0.51 + j * 0.06, w * 1.01, 0.083, 0.19)

    def lattice(self, x, y, z, h):
        for j in range(6):
            k = y + h * j / 6
            u = k + h / 6
            for s in (-1, 1):
                for t in (-1, 1):
                    p = (
                        x + s * (h * 0.14 * (1 - j / 6) + j * 0.35 / 6),
                        k,
                        z + t * (h * 0.1 * (1 - j / 6) + j * 0.35 / 6),
                    )
                    w = h * 0.14 * (1 - (j + 1) / 6) + (j + 1) * 0.35 / 6
                    d = h * 0.1 * (1 - (j + 1) / 6) + (j + 1) * 0.35 / 6
                    self.pipe(p, (x - s * w, u, z + t * d), 0.075, "steel")
                    self.pipe(p, (x + s * w, u, z - t * d), 0.064, "slate")
        for k in (0.26, 0.61):
            yy = y + k * h
            self.b("slate", x, yy, z, h * 0.78, 0.24, h * 0.32)
            self.rail(
                (x - h * 0.39, yy, z - h * 0.16), (x + h * 0.39, yy, z - h * 0.16), 0.62
            )
            for s in [-1, 1]:
                self.dome(x + s * h * 0.3, yy, z, 0.76)
                self.pipe(
                    (x + s * h * 0.36, yy, z + 1),
                    (x + s * h * 0.36, yy + 4, z + 1),
                    0.065,
                    "black",
                )
                self.pipe(
                    (x + s * h * 0.36, yy, z),
                    (x + s * h * 0.09, yy - h * 0.17, z),
                    0.09,
                    "steel",
                )
                self.pipe((x + s * h * 0.36, yy, z), (x, y + h, z), 0.031, "carbon")

    def rafts(self, x, y, z, s):
        self.b("slate", x, y, z, 1.6, 0.24, 7.8)
        for j in range(4):
            u = z - 2.8 + j * 1.86
            self.r("edge", (x - 0.94, y + 0.68, u), (x + 0.94, y + 0.68, u), 0.61, n=8)
            for k in (-0.52, 0.52):
                self.r(
                    "slate", (x + k, y + 0.68, u), (x + k + 0.1, y + 0.68, u), 0.63, n=8
                )
            self.b("orange", x + s * 0.96, y + 0.68, u, 0.08, 0.26, 0.44)

    def carrier(self, i, w, shape):
        b = self.b
        # Recessed gallery level, cantilevered platforms and elevator outlines
        for (z, l, r, h), (v, u, t, g) in zip(shape, shape[1:]):
            if v - z < 6:
                continue
            for s, x, p in [(-1, l, u), (1, r, t)]:
                if abs(p - x) > 1.8 or h > 0:
                    continue
                xx = (p + x) / 2
                L = v - z
                b("steel", xx - s * 0.96, 8.02, z + L / 2, 3.42, 0.59, L - 0.15)
                self.rail((xx + 0.68 * s, 8.29, z), (xx + 0.68 * s, 8.29, v), 0.68)
                for j in range(int(L / 4)):
                    zz = z + 2 + j * 4
                    self.pipe(
                        (xx + s * 0.5, 7.86, zz),
                        (s * w * 0.81, 4.16, zz),
                        0.23,
                        "slate",
                    )
                    b("steel", xx - s * 0.67, 8.8, zz, 1.7, 0.8, 0.12)
                    if j % 3 == 0:
                        self.pipe(
                            (xx + s * 0.62, 8.2, zz),
                            (xx + s * 1.22, 13.5, zz),
                            0.073,
                            "carbon",
                        )
                        b("orange", xx + s * 1.22, 13.5, zz, 0.22, 0.31, 0.23)
                for j in range(int(L / 14)):
                    self.rafts(xx - s * 0.28, 6.8, z + 6 + j * 14, s)
                if L > 28 and i != 11:
                    zz = z + L * 0.55
                    for k in [-1, 1]:
                        b("slate", xx - 4.42 * s, 10.12, zz + k * 6.2, 8, 0.058, 0.14)
                        b("ochre", xx - 4.42 * s, 10.12, zz + k * 6, 7.83, 0.064, 0.099)
                    b("carbon", xx - 8.4 * s, 10.12, zz, 0.16, 0.061, 12.55)
        for s in [-1, 1]:
            for j in (-35, -11, 14, 35):
                # hangar recesses, shutters and hanging side platforms
                x = s * w * 0.985
                b("carbon", x, 4.75, j, 0.6, 4.3, 12)
                b("slate", x + s * 0.23, 4.92, j, 0.42, 3.97, 10.65)
                for k in range(8):
                    b("steel", x + s * 0.5, 3.32 + k * 0.44, j, 0.09, 0.13, 10.32)
                b("steel", x + s * 0.84, 2.51, j, 2.7, 0.18, 13)
                self.rail((x + 2.1 * s, 2.61, j - 6.4), (x + 2.1 * s, 2.61, j + 6.4))
                for k in [-5, 5]:
                    self.pipe(
                        (x + 1.86 * s, 2.45, j + k),
                        (x - 0.62 * s, 0.5, j + k),
                        0.16,
                        "slate",
                    )
            for k in range(-12, 13):
                b("edge", s * 9, 10.16, k * 4, 0.24, 0.058, 1.52)
            if i in (0, 6):
                for k in range(2):
                    x = 2 + s * 3.72 + k
                    b("black", x, 10.16, -48, 0.29, 0.057, 84)
                    b("edge", x + 0.12, 10.18, -48, 0.062, 0.04, 84)

    def escort(self, i, w, length):
        b = self.b
        # Stern, boat bay and foredeck fittings
        for s in [-1, 1]:
            if i != 2:
                self.bulkhead(s * w * 0.811, 9, -23, length * 0.9, 4.55, s)
                self.ladder(s * (w * 0.81 + 1.31), 8, -20, 7.84)
                self.bulkhead(s * 7.8, 9, 45, 23, 4.83, s)
                self.rafts(s * 8.21, 13.8, 48, s)
                self.grille(s * 7.8, 14, 37, 5, 2.4)
                self.dome(s * 5, 16, 50, 1.9)
                self.pipe((s * 6, 16, 44), (s * 6, 23, 44), 0.092, "carbon")
                self.rail((s * 7.1, 16, 34), (s * 7.1, 16, 56))
                for z in (-3, 27):
                    self.rafts(s * 8.1, 8.6, z, s)
                    b("steel", s * 6.8, 10, z, 0.49, 4, 7)
                for z in (8, 19):
                    self.pipe((s * 6.8, 8, z), (s * 7.1, 13, z), 0.39, "fog")
                    self.pipe((s * 7.1, 13, z), (s * 10, 13.4, z), 0.26, "fog")
                    self.pipe((s * 9.5, 13.4, z), (s * 9.5, 10, z), 0.055, "black")
                b("carbon", s * 9, 9.47, 13.5, 2.92, 1.69, 10, 0.74)
                b("orange", s * 9, 10.27, 13.5, 2.59, 0.28, 9, 0.83)
                b("glass", s * 9, 10.89, 12, 1.8, 1.13, 3, 0.7)
                self.rail((s * 9.65, 8.08, -53), (s * 3.7, 8.11, -91))
            else:
                # Flat arrays and flush access panels on the faceted deckhouse.
                for u in [-16, 6, 18]:
                    for k in range(4):
                        b("slate", s * (9.2 - 0.165 * k), 16 + k * 0.7, u, 0.4, 0.57, 4)
                for u in [-28, 0, 24, 40]:
                    b("slate", s * 10.58, 10, u, 0.35, 2.65, 3.2)
                    b("fog", s * 10.78, 10, u, 0.12, 2.36, 2.94)
            for z in (-80, 87):
                for t in (-1, 1):
                    x = s * (4.5 + t * 0.72)
                    self.r("carbon", (x, 8.2, z), (x, 9, z), 0.39, n=8)
                    self.r("steel", (x, 9, z), (x, 9.24, z), 0.56, n=8)
            for j in range(11):
                b("chalk", s * 7.65, 8.18, 63 + j * 2.8, 0.19, 0.08, 1.58)
        self.pipe((0, 8, 96), (0, 15.5, 96), 0.104, "slate")
        self.pipe((0, 8, -97), (0, 12, -97), 0.102, "steel")

    def submarine(self, i, w, y, z):
        b = self.b
        for s in [-1, 1]:
            for j in range(6):
                b("black", s * 1.79, y + 6.77, z - 4 + j * 1.44, 0.24, 0.58, 1.02)
                b("slate", s * 1.83, y + 6.39, z - 4 + j * 1.44, 0.28, 0.075, 1.1)
            self.ladder(s * 1.93, y + 0.49, z + 3, 5.15)
            for j in range(38):
                Z = -70 + j * 3.4
                b("black", s * w * 0.885, y - 0.575 * w, Z, 0.34, 0.55, 2.45)
                b("carbon", s * w * 0.895, y - 0.597 * w, Z, 0.18, 0.13, 2.43)
            for j in range(9):
                b(
                    "edge",
                    s * 1.82,
                    y + 1.41 + j * 0.41,
                    z - 4.9,
                    0.32,
                    0.094,
                    0.37 if j % 2 else 0.87,
                )
            for j in range(11):
                Z = -26 + j * 5.7
                b(
                    "black",
                    s * 4.45,
                    y + (0.28 if i == 9 else -1.25),
                    Z,
                    0.29,
                    0.16,
                    1.9,
                )
        for j in range(5):
            top = y + 7 + [4, 7, 5, 3, 5][j]
            zz = z - 4 + j * 2
            self.r("black", (0, top - 1, zz), (0, top, zz), 0.35)
            self.r("edge", (0, top - 0.64, zz), (0, top - 0.44, zz), 0.36)
        for u in [-68, 41]:
            self.r("carbon", (0, y - 0.63, u), (0, y + 0.09, u), 1.92)
            self.r("black", (0, y + 0.09, u), (0, y + 0.2, u), 1.53)
            for k in range(10):
                b(
                    "slate",
                    1.73 * sin(k * 0.628),
                    y + 0.18,
                    u + 1.73 * cos(k * 0.628),
                    0.14,
                    0.09,
                    0.14,
                )
        if i == 9:
            for s in [-1, 1]:
                for j in range(12):
                    zz = -34 + 5.7 * j
                    self.r(
                        "carbon",
                        (s * 2.4, y + 0.44, zz),
                        (s * 2.4, y + 0.51, zz),
                        1.89,
                        n=24,
                    )
                    b("slate", s * 4.34, y + 0.56, zz, 0.29, 0.19, 1.84)
                    for k in range(8):
                        b(
                            "slate",
                            s * 2.4 + 1.72 * cos(k * 0.7854),
                            y + 0.56,
                            zz + 1.72 * sin(k * 0.7854),
                            0.16,
                            0.13,
                            0.16,
                        )

    def panels(self, i, w):
        b = self.b
        # Follow the raked walls, keeping hatch surrounds flush with the plating.
        for s in (-1, 1):

            def patch(z, y, L, H, m, offset=0.04):
                def p(u, v):
                    return (s * (11 - 4.73 * (v - 8) / 18 + offset), v, u)

                self.a.face(
                    m,
                    p(z - L / 2, y - H / 2),
                    p(z + L / 2, y - H / 2),
                    p(z + L / 2, y + H / 2),
                    p(z - L / 2, y + H / 2),
                )

            for z in (-19, -11, -3, 5, 13, 21):
                for y in [10.1, 14.2, 18.3, 22.4]:
                    if abs(z - 1) > 30 - (y - 6) * 0.73:
                        continue
                    patch(z, y, 7.93, 4.05, "slate")
                    patch(z, y, 7.76, 3.94, "steel", 0.066)
            for z in [-12, 9]:
                patch(z, 20.5, 6, 5, "slate", 0.1)
                patch(z, 20.5, 5.68, 4.7, "fog", 0.125)
                for j in range(5):
                    patch(z, 18.8 + j * 0.84, 5.42, 0.076, "steel", 0.14)
            for z in [-6, 17]:
                patch(z, 15.4, 4, 2.85, "carbon", 0.14)
                for j in range(8):
                    patch(z, 14.2 + j * 0.34, 3.84, 0.14, "steel", 0.16)
            for j in range(6):
                patch(-15.1 + j * 2.15, 23.3, 1.95, 0.94, "glass", 0.12)
            for z in [-17, -4, 11, 22]:
                patch(z, 10, 1.62, 2.72, "carbon", 0.1)
                patch(z, 10, 1.46, 2.6, "fog", 0.14)
                patch(z, 10.42, 0.78, 0.43, "black", 0.18)
            for j in range(30):
                z = -46 + j * 3.55
                b("slate", s * 11.37, 8.24, z, 0.32, 0.25, 3.25)
                for t in [-1, 1]:
                    b("carbon", s * 11.58, 7.8, z + t, 0.27, 0.26, 0.93)
            for z in [-62, 65]:
                for dx in range(3):
                    for dz in range(8):
                        b("slate", s * (5.8 + 0.89 * dx), 8.18, z + dz, 0.81, 0.12, 0.9)
            self.grille(7.47 * s, 15.4, 43, 6.7, 1.55)
            for j in range(3):
                x = s * (5.75 - 1.25 * j)
                self.pipe((x, 26, 9), (x, 28 + j, 9), 0.088, "carbon")
        for x in (-4, 4):
            b("slate", x, 26.63, 1, 3, 0.31, 8)
            for j in range(15):
                b("black", x, 26.82, -2.67 + 0.51 * j, 2.68, 0.14, 0.31)
        for j in range(-5, 6):
            b("steel", j * 1.21, 23, -20, 0.16, 1.12, 0.23)
        for j in [-1, 1]:
            b("carbon", j * 4, 11.4, 56.8, 7, 6, 0.48)
            for k in range(14):
                b("steel", j * 4, 8.72 + k * 0.4, 57.07, 6.6, 0.22, 0.14)

    def details(self, i, w):
        b = self.b
        if i == 2:
            return self.panels(i, w)
        if i in (8, 9):
            # Curved tile bands, drainage slots and markings on both sides.
            for j in range(15):
                z = -65 + 8 * j
                radius = w * (1 - max(0, z - 30) * 0.04 / 24)
                for k in range(36):

                    def pt(a, d):
                        return (
                            radius * 1.003 * cos(a * pi / 18),
                            radius * 1.003 * sin(a * pi / 18) - 0.42 * w,
                            z + d,
                        )

                    self.a.face(
                        "carbon", pt(k, 0), pt(k + 1, 0), pt(k + 1, 0.097), pt(k, 0.097)
                    )
            for s in [-1, 1]:
                for z in [-62, -41, 28]:
                    for j in range(7):
                        angle = 0.91 + j * 0.047
                        b(
                            "fog",
                            s * w * cos(angle),
                            w * (sin(angle) - 0.42),
                            z,
                            0.15,
                            0.09,
                            0.68 if j % 2 else 1.12,
                        )
            return
        for s in [-1, 1]:
            for j in range(34):
                z = -50 + 3.1 * j
                b("slate", s * w * 0.968, 4.31, z, 0.15, 0.098, 3.02)
                b("edge", s * w * 0.988, 6.98, z, 0.18, 0.062, 2.9)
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
            if i in [1, 3, 7, 10]:
                for z in [-17, 37]:
                    x = s * (6.75 if z < 0 else 5.68)
                    b("steel", x, 16.49, z, 3.92, 0.37, 6)
                    self.rail(
                        (x + s * 1.86, 16.62, z - 3), (x + s * 1.86, 16.62, z + 3)
                    )
                    self.dome(x, 16.7, z, 1.28)
                    self.pipe((x, 16.8, z + 2), (x, 21, z + 2), 0.078, "carbon")
                for j in range(3):
                    self.pipe(
                        (s * 5.2, 16, -13 + j), (s * 4, 22 + j, -13 + j), 0.18, "slate"
                    )
                if i == 10:
                    self.pipe((s * 2, 28, -27), (s * 7, 8, -53), 0.049, "slate")
                    self.pipe((s * 2, 28, -27), (s * 4, 16, 5), 0.049, "slate")
                if i in (1, 3, 7):
                    b("slate", s * 7.11, 19, -32, 0.39, 4.32, 5.3)
                    b("fog", s * 7.36, 19, -32, 0.26, 4, 4.95)
                    for j in range(4):
                        b("steel", s * 7.53, 17.65 + j * 0.91, -32, 0.11, 0.08, 4.69)
            if i >= 11:
                for z in (54, 67, 80):
                    self.rafts(s * 15.32, 8.35, z, s)
                    self.rail((s * 15.94, 8.2, z - 5), (s * 15.94, 8.2, z + 5))
                for k in range(2):
                    b("slate", s * 12.3, 12 + k * 2.73, 72, 3.65, 0.32, 19)
                    self.rail(
                        (s * 14.1, 12.13 + k * 2.73, 62.5),
                        (s * 14.1, 12.13 + k * 2.73, 81.5),
                    )
            if i in (0, 4, 5, 6, 12):
                for j in range(31):
                    z = -60 + j * 4
                    for t in range(3):
                        b("edge", s * (1.52 + 2.5 * t), 10.08, z, 0.14, 0.047, 0.19)
