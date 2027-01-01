"""Exterior styling for fictional animated vehicles, in arbitrary scene units."""

from math import sin, cos, pi
from mesh import palette

palette.update(
    deep="21313b",
    marine="455e69",
    sage="7b8162",
    trim="b9c4bd",
    tint="123340",
    obsidian="151f25",
    mica="55604a",
    lamp="fff3cc",
)


def skin(a, blue, paint, wheels, launcher=None):
    B, R = a.box, a.rod
    light = "marine" if blue else "sage"
    shade = "deep" if blue else "mica"

    if launcher == 1:
        light, shade = "dune", "umber"
    if launcher == 2:
        light, shade = "moss", "ash"

    def panel(m, x, y, z, w, h, d, b):
        pts = [
            (-w + b, -d),
            (w - b, -d),
            (w, -d + b),
            (w, d - b),
            (w - b, d),
            (-w + b, d),
            (-w, d - b),
            (-w, -d + b),
        ]
        a.loft(m, [[(x + i, y + j, z + k) for i, k in pts] for j in (-h, h)])

    def pipe(m, p, q, r):
        R(m, p, q, r, n=8)

    # Angular cab, visor, divided glass and door returns
    panel(paint, 0, 2.01, -3.91, 1.56, 0.48, 1.23, 0.24)
    rake = 0.26 if blue else 0.46

    def ring(h, x, z, b):
        return [
            (-x + b, h, z),
            (x - b, h, z),
            (x, h, z + b),
            (x, h, -2.84),
            (-x, h, -2.84),
            (-x, h, z + b),
        ]

    a.loft(shade, [ring(2.42, 1.53, -5.06, 0.25), ring(3.46, 1.42, -5.06 + rake, 0.24)])
    panel(light, 0, 3.53, -3.83 + rake * 0.45, 1.5, 0.099, 1.11 - rake * 0.42, 0.18)
    panel("carbon", 0, 3.655, -3.57, 0.84, 0.04, 0.51, 0.14)
    panel(paint, 0, 3.72, -3.57, 0.74, 0.04, 0.45, 0.11)
    B("black", 0, 1.23, -5.21, 3.36, 0.45, 0.45)
    B("deep", 0, 1.98, -5.17, 1.7, 0.87, 0.12)
    for j in range(7):
        B("slate", 0, 1.65 + j * 0.112, -5.25, 1.59, 0.045, 0.07)
    B("trim", 0, 2.13, -5.31, 0.28, 0.095, 0.048)
    for s in [-1, 1]:
        a.face(
            "tint",
            (s * 0.07, 2.54, -5.07 + rake * 0.1),
            (s * 1.23, 2.54, -5.07 + rake * 0.1),
            (s * 1.135, 3.37, -5.07 + rake * 0.9),
            (s * 0.07, 3.37, -5.07 + rake * 0.9),
        )
        for t in (0.08, 1.18):
            pipe(paint, (s * t, 2.45, -5.09), (s * t, 3.47, -5.09 + rake), 0.048)
        pipe(
            "rubber",
            (s * 0.98, 2.53, -5.12 + rake * 0.1),
            (s * 0.28, 2.77, -5.12 + rake * 0.33),
            0.023,
        )
        a.face(
            "glass",
            (s * 1.535, 2.49, -4.62),
            (s * 1.535, 2.49, -3.1),
            (s * 1.445, 3.35, -3.1),
            (s * 1.445, 3.35, -4.64 + rake),
        )
        pipe("black", (s * 1.54, 2.44, -3.42), (s * 1.45, 3.42, -3.42), 0.034)
        B(shade, s * 1.56, 2, -3.88, 0.047, 0.77, 1.56)
        B(paint, s * 1.59, 2, -3.88, 0.048, 0.69, 1.47)
        B("black", s * 1.635, 2.24, -3.38, 0.066, 0.077, 0.31)
        B("trim", s * 1.62, 2.15, -4.22, 0.03, 0.1, 0.37)
        for h in [2.57, 3.16]:
            pipe("black", (s * 1.49, h, -4.42), (s * 1.87, h, -4.62), 0.036)
        B("obsidian", s * 1.88, 2.86, -4.63, 0.19, 0.72, 0.24)
        B("steel", s * 1.88, 2.86, -4.49, 0.15, 0.58, 0.04)
        B("deep", s * 1.135, 1.91, -5.14, 0.51, 0.48, 0.17)
        for k in [-1, 1]:
            x = s * 1.135 + k * 0.115
            R("lamp", (x, 1.93, -5.238), (x, 1.93, -5.28), 0.089, n=10)
        B("orange", s * 1.135, 1.76, -5.245, 0.38, 0.055, 0.03)
        B("ochre", s * 1.27, 1.24, -5.45, 0.22, 0.13, 0.08)
        B("black", s * 0.93, 3.68, -4.12, 0.3, 0.1, 0.26)
        R("orange", (s * 0.93, 3.73, -4.12), (s * 0.93, 3.87, -4.12), 0.107, n=10)
        pipe("carbon", (s * 1.27, 3.54, -3.07), (s * 1.29, 4.43, -3), 0.023)
        if blue:
            pipe("steel", (s * 1.43, 1.27, -5.41), (s * 1.43, 2.39, -5.36), 0.054)
            pipe("steel", (s * 1.43, 2.39, -5.36), (s * 0.75, 2.39, -5.36), 0.054)
        # Wheel housings and underbody
        for z in wheels:
            for sign in [-1, 1]:
                B(shade, s * 1.46, 1.54, z + sign * 0.57, 0.88, 0.13, 0.48)
            if a.q > 1:
                for j in range(6):
                    t = j * pi / 6
                    pipe(
                        "carbon",
                        (s * 1.836, 0.77 + 0.866 * sin(t), z + 0.866 * cos(t)),
                        (
                            s * 1.836,
                            0.77 + 0.866 * sin(t + pi / 6),
                            z + 0.866 * cos(t + pi / 6),
                        ),
                        0.059,
                    )
        B("rubber", s * 1.39, 0.81, 4.63, 0.77, 1.13, 0.084)
        B(shade, s * 1.14, 1.74, 0.31, 0.84, 0.21, 4.42)
        B(light, s * 1.29, 2.24, -0.08, 0.59, 0.97, 2.67)
        for j in range(3):
            z = -0.94 + j * 0.86
            B(shade, s * 1.6, 2.26, z, 0.06, 0.89, 0.82)
            B(paint, s * 1.64, 2.26, z, 0.042, 0.81, 0.73)
            B("edge", s * 1.67, 2.52, z, 0.045, 0.064, 0.22)
            for k in range(4):
                B("deep", s * 1.67, 2.02 + 0.086 * k, z, 0.04, 0.037, 0.53)
        B(shade, s * 1.27, 2.09, 1.87, 0.61, 0.67, 0.98)
        for j in range(4):
            B("black", s * 1.6, 1.89 + j * 0.119, 1.87, 0.04, 0.061, 0.78)
        pipe("steel", (s * 1.47, 2.6, 1.42), (s * 1.47, 2.6, 2.33), 0.045)
        for z in [1.42, 2.33]:
            pipe("steel", (s * 1.47, 2.34, z), (s * 1.47, 2.6, z), 0.04)
        B(shade, s * 1.21, 1.25, 5.16, 0.58, 0.63, 0.97)
        B("rust", s * 1.21, 1.26, 5.68, 0.4, 0.135, 0.09)
        B("orange", s * 1.21, 1.44, 5.68, 0.4, 0.076, 0.09)
        R("deep", (s * 1.85, 4.19, 3.72), (s * 1.98, 4.19, 3.72), 0.35, n=18)
        R(light, (s * 1.98, 4.19, 3.72), (s * 2.03, 4.19, 3.72), 0.245, n=16)
        if a.q > 1:
            for j in range(8):
                t = j * pi / 4
                B(
                    "edge",
                    s * 1.993,
                    4.19 + 0.3 * sin(t),
                    3.72 + 0.3 * cos(t),
                    0.05,
                    0.052,
                    0.052,
                )
    # Bridge the empty space under the rotating display
    panel(shade, 0, 2.05, 2.54, 1.31, 0.36, 1.28, 0.22)
    panel(paint, 0, 2.61, 2.99, 1.23, 0.21, 1.38, 0.28)
    B("deep", 0, 2.37, -0.35, 2.05, 1.14, 2.07)
    B(light, 0, 2.99, -0.35, 2.31, 0.12, 2.19)
    if launcher is not None:
        return
    panel(shade, 0, 1.75, 6.03, 1.53, 0.25, 1.39, 0.19)
    panel(paint, 0, 2.31, 6.59, 1.29, 0.44, 0.79, 0.14)
    for s in (-1, 1):
        B("carbon", 0.64 * s, 2.3, 7.4, 1.14, 0.69, 0.06)
        for j in range(5):
            B(light, 0.64 * s, 2.08 + j * 0.11, 7.45, 1.05, 0.047, 0.07)
        B("ochre", 1.39 * s, 1.77, 7.4, 0.14, 0.17, 0.05)
        pipe("steel", (s * 0.91, 2.69, 6.89), (s * 0.16, 3.95, 7.18), 0.063)
    for y, r, m in [
        (2.8, 0.4, shade),
        (3.15, 0.31, light),
        (4.1, 0.165, "steel"),
        (4.7, 0.19, shade),
        (5.05, 0.28, "carbon"),
    ]:
        R(m, (0, y - 0.11, 7.18), (0, y + 0.2, 7.18), r, n=14)


def scanner(a, blue, paint):
    B, R = a.box, a.rod
    a.part("Scanner", 0, 5.5, 7.18)
    R("steel", (0, 5.2, 7.18), (0, 5.65, 7.18), 0.22, n=16)
    if blue:
        # Curved collector and decorative segmented rim.
        def rim(r):
            return [
                (r * cos(t), 6.25 + r * sin(t), 7.33 - 0.33 * r * r)
                for t in (j * pi / 12 for j in range(24))
            ]

        for j in range(1, 5):
            u, v = rim((j - 1) * 0.26), rim(j * 0.26)
            for k in range(24):
                a.face("slate" if k % 2 else "steel", u[k - 1], v[k - 1], v[k], u[k])
        outer = rim(1.04)
        for k in range(24):
            R("deep", outer[k - 1], outer[k], 0.04, n=5)
        for p in outer[::6]:
            R("edge", p, (0, 6.25, 6.35), 0.025, n=5)
        B("ochre", 0, 6.25, 6.35, 0.17, 0.17, 0.2)
        B(paint, 0, 6.25, 7.45, 0.41, 0.42, 0.33)
    else:
        B(paint, 0, 6.02, 7.18, 2.35, 1.23, 0.35)
        for s in (-1, 1):
            for j in range(8):
                for k in range(4):
                    B(
                        "tint" if s < 0 else "deep",
                        -0.966 + j * 0.276,
                        5.62 + 0.27 * k,
                        7.18 + s * 0.19,
                        0.253,
                        0.244,
                        0.068,
                    )
            B("orange", s * 1.06, 6.69, 7.18, 0.11, 0.12, 0.12)
        B("ice", 0, 5.48, 6.946, 2.14, 0.035, 0.034)


def frame(a, blue, paint, front, rear):
    B, R = a.box, a.rod
    for side in (-1, 1):
        for h in (0.15, 0.48, 0.84):
            z = front + (rear - front) * h
            B(
                "deep",
                side * 1.57,
                4.79 if blue else 4.7,
                z,
                0.097,
                2.35 if blue else 2.2,
                0.13,
            )
            B("steel", side * 1.627, 3.62, z, 0.09, 0.24, 0.37)
            if a.q > 1:
                for y in (4, 4.8, 5.52):
                    B("edge", side * 1.63, y, z, 0.048, 0.07, 0.07)
        for y in [3.79, 5.95 if blue else 5.73]:
            B(
                "marine" if blue else "mica",
                side * 1.55,
                y,
                (front + rear) / 2,
                0.124,
                0.12,
                rear - front,
            )
        B("trim", side * 1.623, 3.81, front + 0.64, 0.044, 0.11, 0.63)
    if blue:
        for h in (0.15, 0.48, 0.84):
            z = front + (rear - front) * h
            B("deep", 0, 5.03, z, 3.18, 0.075, 0.13)
            for side in (-1, 1):
                R("marine", (side * 1.57, 5.91, z), (side * 1.12, 6.28, z), 0.068, n=6)
        for x in (-0.77, 0.77):
            for y in (4.36, 5.7):
                for z, s in [(front, -1), (rear, 1)]:
                    R("steel", (x, y, z + s * 0.105), (x, y, z + s * 0.167), 0.63, n=24)
                    R(
                        "obsidian",
                        (x, y, z + s * 0.167),
                        (x, y, z + s * 0.183),
                        0.534,
                        n=24,
                    )
                    R(
                        "rubber",
                        (x, y, z + s * 0.183),
                        (x, y, z + s * 0.195),
                        0.416,
                        n=24,
                    )
    else:
        for x in (-3.08 / 3, 0, 3.08 / 3):
            for y in (4.205, 5.235):
                for z, s in [(front, -1), (rear, 1)]:
                    B("slate", x, y, z + s * 0.138, 0.95, 0.96, 0.09)
                    B("deep", x, y, z + s * 0.192, 0.824, 0.822, 0.032)
                    B("mica", x, y, z + s * 0.217, 0.692, 0.696, 0.035)
                    B("edge", x, y + 0.258, z + s * 0.245, 0.36, 0.06, 0.02)
