"""Distinct exterior trim for the three fictional launcher miniatures."""

from math import pi, sin, cos
from mesh import palette

palette.update(
    dune="d3b787", umber="826748", ash="374441", moss="657562", stripe="db9232"
)


def body(a, i, paint):
    B, R = a.box, a.rod
    trim = ["mica", "umber", "ash"][i]
    # Bevelled rear bumper, reflectors and storage hatches.
    B(trim, 0, 1.72, 5.03, 3.14, 0.48, 0.99, 0.91)
    B("rubber", 0, 1.06, 5.51, 3.32, 0.28, 0.36)
    B(paint, 0, 2.04, 5.03, 2.78, 0.34, 0.89, 0.9)
    B("obsidian", 0, 1.6, 5.53, 0.89, 0.36, 0.08)
    for side in (-1, 1):
        x = side * 1.23
        for j in range(3):
            B(
                ["orange", "rust", "lamp"][j],
                x + side * (j - 1) * 0.17,
                1.34,
                5.75,
                0.146,
                0.15,
                0.04,
            )
        B("carbon", x, 1.15, 5.72, 0.66, 0.07, 0.09)
        B("slate", side * 0.84, 1.82, 5.54, 0.65, 0.42, 0.09)
        for k in range(3):
            B(trim, side * 0.84, 1.69 + k * 0.12, 5.6, 0.52, 0.055, 0.06)
        # Contrast door flashes and side lockers.
        B(trim, side * 1.62, 1.92, -3.84, 0.05, 0.21, 1.27)
        for j in range(i + 1):
            B("trim", side * 1.657, 1.92, -4.29 + j * 0.16, 0.04, 0.14, 0.08)
        B(trim, side * 1.56, 2.88, -0.08, 0.085, 0.19, 2.85)
        B("carbon", side * 1.54, 2.65, -1.66, 0.22, 1.06, 0.26)
        for h in (2.43, 2.94):
            B("edge", side * 1.54, h, -1.66, 0.255, 0.058, 0.28)
        if i == 0:
            # Ridge: tubular roof basket and paired running lamps.
            for y in (3.8, 3.95):
                R("deep", (side * 1.09, y, -4.28), (side * 1.09, y, -3.07), 0.038, n=6)
            for z in (-4.28, -3.07):
                R("deep", (side * 1.09, 3.56, z), (side * 1.09, 3.97, z), 0.044, n=6)
                R("deep", (0, 3.95, z), (side * 1.09, 3.95, z), 0.038, n=6)
            for j in range(2):
                X = side * (0.48 + j * 0.29)
                B("deep", X, 3.78, -4.3, 0.27, 0.21, 0.27)
                B("lamp", X, 3.78, -4.45, 0.18, 0.11, 0.047)
        elif i == 1:
            # Ember: sun visor, rolled packs and saddle boxes.
            B("umber", side * 0.74, 3.51, -4.72, 1.47, 0.12, 0.48)
            for z in (-1.02, -0.35, 0.32, 0.99):
                B("dune", side * 1.48, 2.92, z, 0.39, 0.38, 0.56, 0.84)
                B("umber", side * 1.49, 2.93, z, 0.41, 0.39, 0.081)
            R(
                "umber",
                (side * 0.48, 3.94, -3.8),
                (side * 0.48, 3.94, -3.11),
                0.22,
                n=12,
            )
            for z in (-3.67, -3.27):
                R(
                    "deep",
                    (side * 0.48, 3.94, z),
                    (side * 0.48, 3.94, z + 0.07),
                    0.232,
                    n=12,
                )
        else:
            # Granite: broad faceted brow, segmented wheel skirts.
            B("ash", side * 0.72, 3.66, -4.46, 1.44, 0.32, 0.51, 0.75, 0.06)
            for k in range(4):
                B("lamp", side * (0.23 + k * 0.28), 3.61, -4.72, 0.19, 0.07, 0.04)
            for j in range(5):
                z = -3.8 + 1.64 * j + (1 if j >= 2 else 0)
                B("ash", side * 1.75, 1.78, z, 0.29, 0.41, 1.48, 0.88)
                B("moss", side * 1.902, 1.78, z, 0.038, 0.22, 1.09)
                B("orange", side * 1.927, 1.78, z - 0.38, 0.025, 0.11, 0.18)
    if i == 2:
        B("ash", 0, 1.13, -5.48, 3.5, 0.5, 0.44, 0.89)
        for x in (-1.34, -0.99, 0.99, 1.34):
            B("stripe", x, 1.16, -5.71, 0.17, 0.2, 0.03)


def casing(a, i, front, rear, cols, height):
    B, R = a.box, a.rod
    shade = ["mica", "umber", "ash"][i]
    trim = ["sage", "dune", "moss"][i]
    mid = (front + rear) / 2
    depth = rear - front
    top = 3.69 + height * (2 if i == 1 else 1)
    for side in (-1, 1):
        for y in (3.72, top - 0.08):
            B(shade, side * 1.56, y, mid, 0.125, 0.13, depth)
        for k, f in enumerate((0.08, 0.32, 0.66, 0.92)):
            z = front + depth * f
            B(trim, side * 1.565, (3.59 + top) / 2, z, 0.16, top - 3.59, 0.18)
            B("carbon", side * 1.665, 3.81, z, 0.076, 0.26, 0.31)
            if a.q > 1:
                for y in (3.81, top - 0.16):
                    B("edge", side * 1.71, y, z, 0.054, 0.076, 0.076)
            B(shade, side * 0.78, top + 0.01, z, 1.57, 0.09, 0.14)
        if i == 1:
            B(shade, side * 1.55, 5.01, mid, 0.13, 0.12, depth)
        else:
            for k in range(3):
                z = front + depth * (0.2 + 0.3 * k)
                B(shade, side * 1.553, 4.14, z, 0.11, 0.55, depth * 0.181)
                B(trim, side * 1.621, 4.14, z, 0.03, 0.42, depth * 0.164)
                for j in range(4):
                    B(
                        "deep",
                        side * 1.65,
                        4.14,
                        z - 0.38 + j * 0.14,
                        0.035,
                        0.29,
                        0.062,
                    )
        B("stripe", side * 1.632, 3.72, mid, 0.03, 0.095, 0.54)
    # Recessed-looking end panels. Keep the catalog display mesh untouched.
    for col in range(cols):
        x = (col - (cols - 1) / 2) * 3.08 / cols
        for z, s in ((front, -1), (rear, 1)):
            if i == 1:
                for y in (4.35, 5.67):
                    for m, d, r in [
                        ("umber", 0.13, 0.64),
                        ("steel", 0.17, 0.567),
                        ("obsidian", 0.181, 0.51),
                        ("rubber", 0.19, 0.4),
                    ]:
                        R(
                            m,
                            (x, y, z + s * (d - 0.05)),
                            (x, y, z + s * d),
                            r,
                            n=12 if a.q == 1 else 24,
                        )
                    if a.q > 1:
                        for j in range(8):
                            t = j * pi / 4
                            B(
                                "edge",
                                x + 0.596 * cos(t),
                                y + 0.596 * sin(t),
                                z + s * 0.156,
                                0.048,
                                0.048,
                                0.06,
                            )
            else:
                w = 3.08 / cols
                for d, m, k in [
                    (0.13, shade, 0.938),
                    (0.17, "deep", 0.8),
                    (0.2, "rubber", 0.68),
                ]:
                    B(m, x, 3.69 + height / 2, z + s * d, w * k, height * k, 0.06)
                B("edge", x, 3.69 + height * 0.83, z + s * 0.215, 0.26, 0.047, 0.028)
