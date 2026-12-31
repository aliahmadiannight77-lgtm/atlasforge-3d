"""Generate original visual miniatures. All proportions are stylized, without functional or internal designs."""

import bpy as B, bmesh, json, sys
from math import *
from mathutils import Vector as V
from pathlib import Path

src = Path(__file__).with_suffix(".json")


def mat(name, col, metal=0.22, rough=0.49):
    m = B.data.materials.new(name)
    m.use_nodes = True
    rgba = [(c / 255) ** 2.2 for c in bytes.fromhex(col)] + [1]
    m.diffuse_color = rgba
    b = m.node_tree.nodes.get("Principled BSDF")
    for k, v in [("Base Color", rgba), ("Metallic", metal), ("Roughness", rough)]:
        b.inputs[k].default_value = v
    return m


batch = {}


def mesh(n, vs, fs, m):
    a = B.data.meshes.new(n)
    a.from_pydata(vs, [], fs)
    a.update()
    a.materials.append(m)
    o = B.data.objects.new(n, a)
    scene.collection.objects.link(o)
    return o


def geom(m, vs, fs):
    a, b = batch.setdefault(m, ([], []))
    l = len(a)
    a.extend(vs)
    b.extend(tuple(l + j for j in f) for f in fs)


def flush():
    for m, (v, f) in batch.items():
        mesh(m.name, v, f, m)
    batch.clear()


def loft(m, rings, cap=True):
    n = len(rings[0])
    last = (len(rings) - 1) * n
    f = [
        (j + i, j + (i + 1) % n, j + n + (i + 1) % n, j + n + i)
        for j in range(0, last, n)
        for i in range(n)
    ]
    if cap:
        f.extend([tuple(reversed(range(n))), tuple(range(last, last + n))])
    geom(m, sum(rings, []), f)


def slab(m, p, z, h):
    loft(m, [[(x, y, k) for x, y in p] for k in (z - h / 2, z + h / 2)])


def box(m, x, y, z, w, l, h):
    slab(
        m,
        [
            (x + w * i * 0.5, y + l * j * 0.5)
            for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ],
        z,
        h,
    )


def rod(m, a, b, r, N=8, r2=None):
    a, b = V(a), V(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    loft(
        m,
        [
            [p + R * (u * cos(i * tau / N) + v * sin(i * tau / N)) for i in range(N)]
            for p, R in [(a, r), (b, r if r2 == None else r2)]
        ],
    )


def line(m, p, w, z):
    for (x, y), (X, Y) in zip(p, p[1:]):
        a, b = Y - y, x - X
        f = 0.5 * w / hypot(a, b)
        a *= f
        b *= f
        slab(
            m,
            [(x + a, y + b), (X + a, Y + b), (X - a, Y - b), (x - a, y - b)],
            z,
            0.001,
        )


def path(m, p, r):
    for a, b in zip(p, p[1:]):
        rod(m, a, b, r, 6)


def materials(hexcolor):
    global shell, trim, band, steel, dark, black, pale, glass, signal, nav, red
    shell = mat("Slate enamel", hexcolor)
    trim = mat("Slate edge", "83919f" if jet else "767e83")
    band = mat("Stripe", ["d8a340", "c44337", "4c778b", "c49352", "235b87"][idx % 5])
    steel = mat("Titanium", "6e686c", 0.75, 0.31)
    dark = mat("Graphite", "303844")
    black = mat("Recess", "0c1420")
    pale = mat("Stencil", "deded7")
    glass = mat("Smoked glass", ["493420", "1a354c", "273648"][idx % 3], 0.65, 0.133)
    signal = mat("Service label", "efb342")
    nav = mat("Green lamp", "23d49d")
    red = mat("Port lamp", "d9353a")


def exhibit():
    # Imaginary collectible display proportions. Horizontal presentation.
    r = (0.195 + 0.012 * (idx % 4)) if idx < 16 else (0.295 + 0.019 * (idx % 5))
    if idx >= 28:
        r = 0.27 + 0.017 * (idx % 6)
    if style == "cone":
        r = 0.44 + (0.026 * (idx % 3))
    if style == "box":
        r = 0.43
    n = [12, 32, 48][quality]

    def circle(y, R):
        def pt(v):
            return copysign(abs(v) ** (0.43 if style == "box" else 1), v)

        return [
            (
                R * pt(cos(a * tau / n)),
                y,
                R * pt(sin(a * tau / n)) * (0.74 if style == "box" else 1),
            )
            for a in range(n)
        ]

    def body(m, coords):
        loft(m, [circle(y, R * r) for y, R in coords])

    def strip(m, y, w, h=1.006):
        body(m, [(y, h), (y + w, h)])

    head = 2.92 - idx % 4 * 0.125
    if style == "cone":
        head = 1.86 + idx % 4 * 0.12
    if style == "booster":
        head = 3
    body(shell, [(-3.89, 0.94), (-3.65, 1), (head, 1)])
    if style == "inlet":
        body(trim, [(head, 1), (3.52, 0.98), (3.59, 0.88)])
        strip(black, 3.588, 0.015, 0.84)
        body(dark, [(3.602, 0.52), (3.84, 0.32), (4, 0.035)])
    else:
        rounded = idx in [0, 5, 7, 9, 10, 12, 14, 16, 20, 23, 25]
        mathead = (
            glass
            if rounded
            else (dark if idx % 3 == 0 else pale if idx % 3 == 1 else shell)
        )
        curve = 0.43 if rounded else 1.12 if style == "cone" else 0.79
        body(
            mathead,
            [
                (
                    head + (4 - head) * j / 10,
                    max(0.022, (1 - (j / 10) ** 1.35) ** curve),
                )
                for j in range(11)
            ],
        )
        strip(steel, head - 0.054, 0.056)
        if rounded:
            strip(trim, head + 0.104, 0.034, 0.993)
    for y in [-3.61, -2.14, -0.94, 0.76, head - 0.34]:
        strip(trim, y, 0.024)
    for y in [head - 0.246, -1.97 - (idx % 4) * 0.12]:
        strip(band, y, 0.108)
    strip(dark, -3.93, 0.083, 0.948)
    strip(black, -3.946, 0.019, 0.814)
    if quality:
        for i in range(3):
            strip(dark, -3.49 + 0.063 * i, 0.016)
            for s in [-1, 1]:
                box(dark, s * r, 1.31 + i * 0.113, 0.018, 0.009, 0.067, r * 0.52)
                box(trim, s * r, 0.04 - i * 0.24, 0.004, 0.012, 0.196, r * 0.32)
        for s in [-1, 1]:
            box(signal, s * r, 0.947, 0, 0.016, 0.32, r * 0.45)
            box(dark, s * (r + 0.01), 0.936, 0, 0.009, 0.189, r * 0.11)
        if quality == 2:
            for a in range(12):
                for y in [-2.197, 0.828, head - 0.108]:
                    t = a * tau / 12
                    rod(
                        steel,
                        (r * 0.986 * cos(t), y, r * 0.986 * sin(t)),
                        (r * 1.024 * cos(t), y, r * 1.024 * sin(t)),
                        0.014,
                        6,
                    )

    def fins(y, l, w, sweep=0.55, tip=0.29, material=None, count=4, phase=0):
        for j in range(count):
            a = tau * j / count + phase
            v = V((cos(a), 0, sin(a)))
            u = V((-sin(a), 0, cos(a)))

            def point(x, t, d):
                return v * (r * 0.883 + w * x) + V((0, y + t * l, 0)) + u * d

            outline = [(0, 0), (1, sweep), (1, sweep + tip), (0, 1)]
            loft(
                material or shell,
                [[point(x, t, d) for x, t in outline] for d in [-0.025, 0.025]],
            )
            if quality:
                path(trim, [point(1, sweep, 0), point(1, sweep + tip, 0)], 0.029)
                if quality == 2:
                    path(
                        steel,
                        [point(0.05, 0.07, 0.029), point(0.91, sweep + 0.043, 0.029)],
                        0.008,
                    )

    if style in [
        "slim",
        "double",
        "tail",
        "bow",
        "dart",
        "diamond",
        "broad",
        "spine",
        "cone",
        "cruise",
        "inlet",
        "duct",
        "grid",
        "wing",
        "box",
    ]:
        fins(
            -3.76,
            1.08 + idx % 3 * 0.189,
            0.47 + idx % 5 * 0.055,
            0.09 if style != "slim" else -0.07,
            0.36,
            trim if idx % 4 == 0 else shell,
            4,
            pi / 4 if idx % 2 else 0,
        )
    if style in ["double", "slim"]:
        fins(head - 0.99, 0.73, 0.331, 0.17, 0.19, dark)
        if style == "double":
            fins(head - 0.196, 0.165, 0.127, 0.03, 0.3, trim)
    if style in ["bow", "broad", "diamond", "dart", "cruise", "inlet"]:
        fins(
            -1.6 + idx % 3 * 0.27,
            1.69 if style != "dart" else 1.21,
            0.91 if style in ["bow", "diamond", "broad"] else 0.61,
            0.31 if style != "bow" else -0.19,
            0.14 if style != "bow" else 1.18,
            phase=pi / 4 if idx % 2 else 0,
        )
    if style == "spine":
        fins(-2.39, 4.18, 0.285, 0.12, 0.43)
    if style in ["box", "wing"]:
        fins(-1.34, 1.21, 2.1 + idx % 4 * 0.23, -0.52, 0.36, count=2)
        box(trim, 0, -1.34, -r * 0.78, r * 1.12, 2.69, 0.13)
    if style in ["inlet", "duct", "cruise"]:
        for j in range(4 if idx == 24 else 2):
            a = (pi / 2 if idx == 24 else pi) * j + pi / 4
            x, z = r * 0.941 * cos(a), r * 0.941 * sin(a)
            rod(trim, (x, -2.12, z), (x, 1.23, z), 0.086, 10, 0.157)
            rod(black, (x, 1.23, z), (x, 1.245, z), 0.128, 10)
    if style == "grid":
        for j in range(4):
            a = pi / 2 * j + pi / 4
            for k in range(6):
                v = V((cos(a), 0, sin(a))) * (0.236 + k * 0.095)
                rod(dark, v + V((0, -3.61, 0)), v + V((0, -3.11, 0)), 0.014, 5)
        fins(-0.16, 1.05, 0.405, 0.22, 0.21)
    if style == "booster":
        body(trim, [(-3.99, 1.34), (-1.42, 1.34), (-1.06, 1)])
        fins(-3.91, 1.46, 1.04, 0.04, 0.32)
        fins(-0.97, 1.81, 0.69, 0.07, 0.31)
    if style == "cone":
        strip(trim, 0.64, 0.063)
        for s in [-1, 1]:
            box(trim, s * r, -1.57, 0, 0.043, 3.88, 0.085)


def livery():
    # Top-projected enamel, irregular camouflage, small panel lines and wear.
    import numpy as np

    res = [128, 512, 768][quality]
    rnd = np.random.default_rng(42 + idx)
    y, x = np.ogrid[-5 : 5 : res * 1j, -5 : 5 : res * 1j]
    field = (
        np.sin(x * 3 + y * 1.9)
        + 0.65 * np.sin(x * 1.21 - y * 3.7)
        + 0.33 * np.cos(y * 7 + x * 3.85)
        + 0.17 * np.sin(x * 10.1 - y * 11)
    )
    palettes = [
        ("8a959d", "929da6"),
        ("838e99", "58687b"),
        ("5a6776", "505968"),
        ("8c999d", "909aa1"),
        ("595f68", "393f49"),
        ("b6beba", "4b6175"),
        ("849ea5", "566e77"),
        ("747c82", "82868b"),
        ("939da4", "899498"),
    ]
    a, b = [np.array(list(bytes.fromhex(c))) for c in palettes[idx]]
    mix = np.clip(
        0.5
        + (field - 0.36) * [0.31, 1.43, 0.247, 0.26, 1.14, 4.6, 2.1, 0.37, 0.31][idx],
        0,
        1,
    )
    pixels = a + (b - a) * mix[:, :, None]
    if idx == 2:
        pixels[y.repeat(res, axis=1) > 1.24] = [137, 147, 155]
    if idx == 4:
        pixels[np.abs(x).repeat(res, axis=0) < 0.62] += 21
    if idx == 5:
        pixels[field < -0.746] = [130, 149, 164]
    noise = rnd.normal(0, 2.15, (res, res))
    noise += np.sin(73 * x) * 1.3 + np.cos(8 * y) * 1.58
    noise -= np.where(
        ((y + 4.4) % 0.657 < 0.015) | ((abs(x) + 0.11) % 0.84 < 0.012), 15, 0
    )
    pixels += noise[:, :, None]
    rgba = np.ones((res, res, 4), "f")
    rgba[:, :, :3] = np.clip(pixels / 255, 0, 1)
    im = B.data.images.new(name + " enamel", width=res, height=res, alpha=False)
    im.pixels.foreach_set(rgba.ravel())
    im.update()
    im.pack()
    nodes = paint.node_tree.nodes
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = im
    paint.node_tree.links.new(
        tex.outputs[0], nodes.get("Principled BSDF").inputs["Base Color"]
    )


def fighter():
    global paint
    n = [14, 32, 48][quality]
    single = style in ["falcon", "delta", "canard"]
    canard = style in ["canard", "delta"]
    wide = style in ["flanker", "swept", "eagle", "fulcrum", "raptor"]
    # Art direction per airframe. Coordinates are arbitrary visual units.
    tandem = style == "swept"
    w = [0.67, 0.62, 0.48, 0.56, 0.87, 0.61, 0.613, 0.485, 0.53][idx]
    paint = mat("Slate skin", "ffffff", 0.19, 0.47)
    edge = mat(
        "Panel edges",
        [
            "68777f",
            "646e7b",
            "677784",
            "7e8a93",
            "a9b0b4",
            "647687",
            "6e8185",
            "727577",
            "818797",
        ][idx],
    )
    radome = mat(
        "Radome",
        [
            "c7c7bd",
            "515c67",
            "464e56",
            "b1b1a7",
            "929c9f",
            "394350",
            "c5cecb",
            "545861",
            "a6aaaa",
        ][idx],
    )

    def oval(x, y, z, a, h, f=1):
        def sign(v):
            return copysign(abs(v) ** f, v)

        return [
            (x + sign(cos(j * tau / n)) * a, y, z + sign(sin(j * tau / n)) * h)
            for j in range(n)
        ]

    def form(m, rows):
        loft(m, [oval(*v) for v in rows])

    # Nose, shoulder and turtledeck silhouettes.
    tip, lead, nw, nh, slump, base, front, end, span, arch, spine = [
        (4.72, 3.54, 0.315, 0.302, -0.223, 0.344, 3.48, 1.12, 0.286, 0.376, 0.186),
        (4.8, 3.36, 0.414, 0.376, -0.185, 0.409, 3.06, 1.48, 0.309, 0.371, 0.244),
        (4.41, 3.16, 0.366, 0.319, -0.233, 0.372, 3.05, 1.27, 0.356, 0.512, 0.167),
        (4.67, 3.42, 0.335, 0.326, -0.19, 0.354, 3.05, 1.38, 0.321, 0.439, 0.28),
        (4.46, 3.41, 0.481, 0.282, -0.135, 0.425, 3.08, 1.49, 0.332, 0.411, 0.27),
        (5.0, 3.23, 0.347, 0.355, -0.077, 0.392, 3.2, 1.612, 0.282, 0.312, 0.192),
        (4.52, 3.31, 0.397, 0.351, -0.215, 0.39, 3.24, 1.524, 0.316, 0.382, 0.24),
        (4.5, 3.56, 0.331, 0.321, -0.162, 0.343, 3.38, 1.65, 0.325, 0.431, 0.223),
        (4.61, 3.58, 0.351, 0.317, -0.111, 0.368, 3.45, 1.65, 0.337, 0.447, 0.177),
    ][idx]
    facet = 0.61 if style == "raptor" else 1
    nose = [
        (0, tip - (tip - lead) * t, slump * (1 - t), nw * r, nh * r, facet)
        for t, r in [(0, 0.036), (0.19, 0.317), (0.46, 0.632), (0.77, 0.886), (1, 1)]
    ]
    form(radome, nose)
    form(
        dark,
        [
            (0, lead + 0.008, 0, nw, nh, facet),
            (0, lead - 0.022, 0, nw + 0.003, nh + 0.004, facet),
        ],
    )
    form(
        paint,
        [
            (0, lead, 0, nw, nh, facet),
            (0, front - 0.05, 0, nw * 1.065, base + 0.008, facet),
            (0, 2.4, 0, span * 1.36, base + 0.027, facet),
            (0, 1.71, 0, 0.49, base + 0.045, facet),
            (0, 1.15, 0, w, 0.432, facet),
            (0, 0.3, 0, w * 1.24, 0.434, 0.8),
            (0, -1.01, 0, w * 1.34, 0.4, 0.73),
            (0, -2.14, 0.005, w * 1.16, 0.367, 0.713),
            (0, -3.36, 0.006, w * 0.864, 0.274),
            (0, -3.62, 0.02, w * 0.55, 0.18),
        ],
    )
    if style in ["flanker", "fulcrum", "falcon", "swept"]:
        rod(
            steel,
            (0, tip - 0.018, slump),
            (0, tip + 0.276, slump - 0.034),
            0.013,
            8,
            0.004,
        )
    canopy = [
        (0, front - (front - end) * t, base + 0.031, span * a, arch * h)
        for t, a, h in [
            (0, 0.1, 0.041),
            (0.093, 0.572, 0.359),
            (0.211, 0.83, 0.727),
            (0.379, 0.984, 0.96),
            (0.51, 1, 1),
            (0.72, 0.93, 0.913),
            (0.91, 0.814, 0.68),
            (1, 0.698, 0.53),
        ]
    ]
    form(glass, canopy)
    form(
        paint,
        [
            canopy[-1],
            (0, end - 0.35, 0.368, spine * 1.22, spine),
            (0, -0.96, 0.29, spine, 0.164),
            (0, -1.64, 0.282, spine * 0.87, 0.106),
        ],
    )
    for t in [canopy[-1]] + (
        [canopy[2], canopy[4]]
        if tandem
        else [] if style in ["raptor", "falcon"] else [canopy[2]]
    ):
        arc = oval(*t)
        path(dark, arc[: n // 2 + 1], 0.017)
    for s in [-1, 1]:
        path(dark, [(s * a, y, z + 0.031) for x, y, z, a, h in canopy], 0.025)
        path(edge, [(s * (a + 0.012), y, z) for x, y, z, a, h in canopy], 0.018)
        if quality:
            for j in range(3):
                rod(
                    signal,
                    (s * 0.422, 2.32 + 0.076 * j, 0.15),
                    (s * 0.427, 2.32 + 0.076 * j, 0.15),
                    0.026,
                    6,
                )
            for t in [0.36, 0.71]:
                ring = oval(
                    0,
                    front - 0.05 + (2.4 - front + 0.05) * t,
                    0,
                    nw * 1.065 * (1 - t) + span * 1.36 * t + 0.004,
                    base + 0.008 + 0.019 * t,
                    facet,
                )
                path(edge, ring[n // 2 :], 0.007)
    if style == "canard":
        path(
            dark,
            [(-0.29, 3.19, 0.23), (-0.425, 3.26, 0.381), (-0.45, 3.94, 0.665)],
            0.043,
        )
        rod(steel, (-0.45, 3.94, 0.665), (-0.45, 4.047, 0.704), 0.068, 10, 0.041)
    if style == "swept":
        rod(dark, (0, 3.14, -0.262), (0, 3.53, -0.39), 0.104, 10, 0.076)
    if style == "delta":
        rod(edge, (0, 1.33, 0.368), (0, -1.63, 0.412), 0.182, 16, 0.129)
    # Hand-drawn outlines of the nine wings.
    wing = [
        [
            (0.55, 1.21),
            (1.4, 0.74),
            (4.59, -0.426),
            (4.57, -1.032),
            (1.46, -1.125),
            (0.47, -1.358),
        ],
        [
            (0.48, 1.03),
            (3.153, -1.067),
            (3.093, -1.876),
            (2.358, -2.199),
            (0.51, -1.841),
        ],
        [(0.38, 0.904), (2.859, -0.946), (2.859, -1.573), (0.379, -1.752)],
        [(0.365, 0.934), (1.118, 0.617), (3.06, -0.538), (3.06, -1.32), (0.487, -1.91)],
        [
            (0.415, 1.732),
            (3.365, -0.643),
            (3.305, -1.122),
            (1.889, -2.273),
            (0.474, -1.444),
        ],
        [
            (0.39, 1.69),
            (1.282, 0.296),
            (3.23, -1.552),
            (3.206, -2.202),
            (0.487, -1.913),
        ],
        [(0.43, 1.3), (1.261, 0.457), (3.019, -1.28), (3.002, -1.98), (0.454, -1.694)],
        [
            (0.38, 1.535),
            (3.083, -1.55),
            (3.035, -2.081),
            (2.332, -2.202),
            (0.405, -2.81),
        ],
        [(0.36, 1.13), (2.942, -1.96), (2.943, -2.516), (0.404, -2.717)],
    ][idx]

    def panel(poly, s, z, base):
        cx = sum(x for x, y in poly) / len(poly)
        cy = sum(y for x, y in poly) / len(poly)

        def row(f, h):
            return [
                (s * (cx + (x - cx) * f), cy + (y - cy) * f, z + h) for x, y in poly
            ]

        loft(base, [row(0.93, -0.117), row(1, -0.052), row(0.931, 0)])
        for i in range(len(poly) - 1):
            geom(
                edge,
                [
                    row(1, -0.05)[i],
                    row(1, -0.05)[i + 1],
                    row(0.935, 0.002)[i + 1],
                    row(0.935, 0.002)[i],
                ],
                [(0, 1, 2, 3)],
            )
        if quality:
            path(dark, row(0.857, 0.003), 0.008)
            p = row(0.76, 0.005)
            path(trim, [p[-1], p[-2]], 0.021)
            if quality == 2:
                path(trim, row(0.664, 0.003), 0.007)

    for s in [-1, 1]:
        panel(wing, s, 0.101, paint)
        if not canard:
            span = [2.09, 2.123, 1.83, 1.944, 2.05, 1.94, 1.765, 0, 0][idx]
            rear = [-3.98, -3.94, -4.07, -3.87, -4.04, -3.794, -3.719][idx]
            plan = [
                (0.32, -2.116),
                (span, -3.071),
                (span - 0.037, rear + 0.102),
                (0.42, rear),
            ]
            if style == "raptor":
                plan = [
                    (0.443, -2.457),
                    (1.242, -2.019),
                    (2.121, -2.831),
                    (1.388, -3.827),
                    (0.54, -3.512),
                ]
            if style == "swept":
                plan = [
                    (0.416, -2.102),
                    (2.212, -2.865),
                    (2.084, -3.47),
                    (1.121, -3.935),
                    (0.382, -3.866),
                ]
            panel(plan, s, -0.044, paint)
        elif style == "canard":
            panel(
                [(0.332, 1.991), (1.582, 1.035), (1.429, 0.887), (0.416, 1.208)],
                s,
                0.263,
                paint,
            )
        else:
            panel(
                [(0.324, 2.441), (1.541, 1.744), (1.51, 1.538), (0.34, 1.541)],
                s,
                0.014,
                paint,
            )
        if style in ["flanker", "fulcrum", "hornet", "falcon", "raptor", "swept"]:
            strake = [
                [
                    (0.281, 2.19),
                    (0.95, 1.18),
                    (1.511, 0.776),
                    (1.481, -1.35),
                    (0.36, -1.911),
                ],
                [],
                [(0.296, 2.333), (0.717, 1.539), (0.89, 0.71), (0.39, -1.24)],
                [
                    (0.23, 2.512),
                    (0.726, 1.915),
                    (0.898, 1.221),
                    (1.572, 0.285),
                    (0.31, -0.18),
                ],
                [(0.282, 3.012), (1.17, 1.53), (1.26, 0.975), (0.398, -1.219)],
                [(0.256, 2.449), (0.739, 1.91), (1.31, 0.142), (0.391, -1.629)],
                [(0.316, 2.531), (0.874, 1.54), (1.323, 0.126), (0.43, -1.393)],
            ][idx]
            panel(strake, s, 0.194, paint)
        if style == "swept":
            panel(
                [(0.412, 1.15), (1.27, 0.772), (1.149, -2.814), (0.36, -3.221)],
                s,
                0.036,
                paint,
            )
            rod(edge, (s * 1.204, 0.171, 0.194), (s * 1.204, 0.171, 0.205), 0.238, 24)
        if style == "raptor":
            panel(
                [(0.553, 0.92), (1.298, 0.229), (1.192, -2.461), (0.527, -3.224)],
                s,
                0.226,
                paint,
            )
        if style in ["fulcrum", "flanker"]:
            panel(
                [(0.211, 0.43), (1.197, 0.01), (1.123, -2.716), (0.47, -3.297)],
                s,
                0.047,
                paint,
            )
            for k in range(5):
                box(dark, s * 0.864, 0.43 + 0.086 * k, 0.2, 0.247, 0.018, 0.009)
        if style == "hornet":
            line(edge, [(s * 2.228, -0.071), (s * 2.228, -1.465)], 0.027, 0.109)
        x, y = (
            wing[2][:2]
            if style in ["swept", "flanker", "fulcrum", "hornet"]
            else wing[1][:2]
        )
        rod(
            red if s < 0 else nav,
            (s * (x - 0.036), y, -0.008),
            (s * (x - 0.036), y - 0.224, 0.003),
            0.043,
            8,
        )
        if style in ["falcon", "flanker", "fulcrum", "hornet", "canard", "delta"]:
            rod(trim, (s * x, y + 0.26, 0.035), (s * x, y - 0.804, 0.035), 0.041, 8)
        if quality:
            u, v = [
                (2.94, -0.46),
                (2.179, -1.136),
                (2.113, -1.104),
                (2.35, -0.84),
                (2.171, -0.91),
                (2.382, -1.45),
                (2.19, -1.343),
                (2.31, -1.632),
                (2.344, -1.99),
            ][idx]
            if idx in [5, 6]:
                pts = [
                    (
                        s * u + sin(j * pi / 5) * (0.239 if j % 2 == 0 else 0.094),
                        v + cos(j * pi / 5) * (0.239 if j % 2 == 0 else 0.094),
                    )
                    for j in range(10)
                ]
                slab(red, pts, 0.113, 0.005)
            elif canard:
                for k, m in enumerate(
                    [dark if idx == 8 else red, pale, red if idx == 8 else dark]
                ):
                    rod(
                        m,
                        (s * u, v, 0.11 + 0.005 * k),
                        (s * u, v, 0.114 + 0.005 * k),
                        0.152 - 0.042 * k,
                        24,
                    )
            elif s < 0:
                box(edge, s * u, v, 0.114, 0.588, 0.122, 0.004)
                rod(edge, (s * u, v, 0.116), (s * u, v, 0.119), 0.156, 24)
                slab(
                    pale,
                    [
                        (
                            s * u + sin(j * pi / 5) * (0.135 if j % 2 == 0 else 0.051),
                            v + cos(j * pi / 5) * (0.135 if j % 2 == 0 else 0.051),
                        )
                        for j in range(10)
                    ],
                    0.121,
                    0.003,
                )
            for k in range(5):
                box(
                    edge,
                    s * (x * 0.7),
                    y - 0.224 - 0.046 * k,
                    0.108,
                    0.073,
                    0.017,
                    0.007,
                )
    # External fairings
    sep = [0.796, 0.494, 0, 0.442, 0.505, 0.757, 0.68, 0.365, 0.36][idx]
    for s in ([1] if style == "falcon" else [-1, 1]):
        x = sep * s
        z = -0.21 if style in ["flanker", "fulcrum", "swept"] else -0.049
        if style == "falcon":
            z = -0.124
        rad = 0.51 if style == "falcon" else 0.381 if wide else 0.32
        y0 = [1.31, 1.73, 2.03, 1.538, 1.635, 0.738, 0.914, 1.655, 1.719][idx]
        lip = (
            0.076
            if style == "falcon"
            else 0.76 if style == "canard" else max(0.45, sep + 0.096)
        ) * s
        if style == "falcon":
            lip = 0
        dz = [-0.184, 0.029, -0.409, -0.116, -0.046, -0.293, -0.289, -0.139, -0.349][
            idx
        ]
        curve = 0.82 if style in ["falcon", "canard", "hornet"] else 0.273

        def inlet(scale, d):
            return [
                (u, y + d + (v - dz) * 0.357, v)
                for u, y, v in oval(
                    lip, y0, dz, rad * scale, rad * 0.824 * scale, curve
                )
            ]

        loft(
            paint,
            [
                inlet(1.11, 0),
                oval((x + lip) / 2, 0.23, z, rad * 1.23, 0.431, 0.643),
                oval(x, -1.81, z, rad * 1.118, rad * 1.16),
                oval(x, -3.289, z, rad, rad),
            ],
        )
        loft(black, [inlet(0.934, 0.022), inlet(0.928, 0.028)])
        path(trim, inlet(1.04, 0.03) + inlet(1.04, 0.03)[:1], 0.016)
        if style == "raptor":
            for y, f, m in [
                (-3.471, 0.44, steel),
                (-3.679, 0.364, dark),
                (-3.862, 0.291, black),
            ]:
                box(m, x, y, z, f * 2, 0.437, f * 1.142)
        else:
            for a, d, r, t, m in [
                (-3.229, -3.428, 1.02, 0.976, dark),
                (-3.43, -3.849, 0.979, 0.814, steel),
                (-3.849, -3.87, 0.751, 0.71, black),
            ]:
                rod(m, (x, a, z), (x, d, z), rad * r, n, rad * t)
            if quality:
                for j in range(18):
                    a = j * tau / 18
                    path(
                        dark,
                        [
                            (x + rad * k * cos(a), y, z + rad * k * sin(a))
                            for k, y in [(0.99, -3.439), (0.821, -3.857)]
                        ],
                        0.013,
                    )
    if style == "flanker":
        rod(shell, (0, -2.8, 0.081), (0, -4.35, 0.098), 0.217, 16, 0.077)
    for s in ([1] if single else [-1, 1]):
        root = 0 if single else [0.88, 0.801, 0, 0.794, 0.997, 0.923, 0.798, 0, 0][idx]
        tilt = [0.125, 0.034, 0.0, 0.364, 0.514, 0.04, 0.164, 0, 0][idx]
        h = [1.38, 1.67, 1.78, 1.27, 1.338, 1.49, 1.42, 1.76, 1.827][idx]

        def fin(a, y, d=0):
            return (s * (root + a * tilt + d), y, a)

        y1, y2, y3, y4 = [
            (-1.59, -2.493, -3.096, -3.173),
            (-1.52, -2.322, -3.188, -3.395),
            (-1.1, -2.72, -3.373, -3.416),
            (-1.267, -2.54, -3.194, -3.241),
            (-0.98, -2.239, -2.759, -2.481),
            (-1.334, -2.345, -2.847, -3.347),
            (-1.239, -2.139, -2.883, -3.124),
            (-1.58, -2.948, -3.412, -3.329),
            (-0.962, -2.401, -3.242, -3.291),
        ][idx]
        poly = [(0.034, y1), (h, y2), (h - 0.025, y3), (0.045, y4)]
        loft(
            dark if style == "swept" else paint,
            [[fin(a, y, d) for a, y in poly] for d in [-0.057, 0.057]],
        )
        for d in [0.06, -0.06]:
            path(
                signal if tandem else edge,
                [fin(h - 0.086, y2, d), fin(h - 0.086, y3 + 0.038, d)],
                0.049,
            )
            if quality:
                path(
                    dark,
                    [fin(0.23, y4 + 0.216, d), fin(h - 0.182, y3 + 0.217, d)],
                    0.011,
                )
                mid = (y2 + y3) * 0.5
                path(
                    pale,
                    [
                        fin(h * 0.6, mid + 0.144, d),
                        fin(h * 0.51, mid, d),
                        fin(h * 0.62, mid - 0.144, d),
                    ],
                    0.033,
                )
                for k in range(3):
                    path(
                        edge,
                        [
                            fin(h * 0.36 + 0.052 * k, mid + 0.22, d),
                            fin(h * 0.36 + 0.052 * k, mid - 0.052, d),
                        ],
                        0.013,
                    )
    # Decorative miniature display pieces for the aircraft gallery.
    for side in (-1, 1):
        for mount in range(2):
            x = side * (
                [1.51, 1.52, 1.23, 1.44, 1.53, 1.36, 1.415, 1.22, 1.18][idx]
                + mount * 0.63
            )
            y = [-0.12, -0.48, -0.58, -0.54, -0.58, -0.73, -0.731, -0.739, -1.052][
                idx
            ] - mount * 0.313
            z = -0.299 + mount * 0.041
            length = 1.99 - mount * 0.34
            r = 0.083 - 0.014 * mount
            loft(
                edge,
                [
                    [
                        (x + d, y + t, z + a)
                        for t, a in [
                            (-0.45, 0.013),
                            (0.4, 0.014),
                            (0.17, 0.335),
                            (-0.32, 0.314),
                        ]
                    ]
                    for d in (-0.033, 0.033)
                ],
            )

            def piece(m, a, b, ra, rb):
                rod(
                    m,
                    (x, y + a * length, z),
                    (x, y + b * length, z),
                    ra * r,
                    [8, 14, 22][quality],
                    rb * r,
                )

            piece(pale, -0.5, 0.345, 1, 1)
            piece(dark if mount else edge, 0.345, 0.444, 1, 0.65)
            piece(black, 0.444, 0.5, 0.65, 0.071)
            piece(dark, -0.51, -0.494, 0.88, 0.92)
            for a in [0.21, -0.22]:
                piece(signal if a > 0 else band, a, a + 0.036, 1.03, 1.03)
            for a in [0, pi / 2, pi, pi * 1.5]:
                for start, width in [(-0.485, 0.179), (0.177, 0.093)]:
                    loft(
                        edge,
                        [
                            [
                                (
                                    x + cos(a) * d - sin(a) * v,
                                    y + length * (start + t),
                                    z + sin(a) * d + cos(a) * v,
                                )
                                for d, t in [
                                    (r * 0.8, 0),
                                    (r + width, 0.012),
                                    (r + width, 0.051),
                                    (r * 0.8, 0.133),
                                ]
                            ]
                            for v in [-0.008, 0.008]
                        ],
                    )
    livery()


def make():
    global scene
    B.ops.wm.read_factory_settings(use_empty=True)
    scene = B.context.scene
    materials(color)
    if jet:
        fighter()
    else:
        exhibit()
    flush()
    for obj in scene.objects:
        m = obj.data
        bm = bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            e.smooth = e.calc_face_angle(2) < 0.68
        bm.to_mesh(m)
        bm.free()
        m.update()
        uv = m.uv_layers.new()
        for p in m.polygons:
            k = max(range(3), key=lambda i: abs(p.normal[i]))
            a, b = [j for j in range(3) if j != k]
            for l in p.loop_indices:
                v = m.vertices[m.loops[l].vertex_index].co
                uv.data[l].uv = (
                    (v.x * 0.1 + 0.5, v.y * 0.1 + 0.5)
                    if jet and obj.data.materials[0] == paint
                    else (v[a] * 0.49, v[b] * 0.49)
                )
        if quality == 2 and obj.data.materials[0] in [shell, trim]:
            bevel = obj.modifiers.new("Rim", "BEVEL")
            bevel.width = 0.009
            bevel.segments = 2
            bevel.limit_method = "ANGLE"
            bevel.angle_limit = 0.78
            obj.modifiers.new("Soft glints", "WEIGHTED_NORMAL")
    path = (
        Path("dist")
        / (["variants/lite", "models/" + name, "variants/detail"][quality])
        / (name + ".glb")
    )
    path.parent.mkdir(exist_ok=True, parents=True)
    B.ops.export_scene.gltf(
        filepath=str(path.resolve()),
        export_format="GLB",
        export_apply=True,
        export_animations=False,
    )


for category, rows in json.loads(src.read_text()).items():
    jet = category == "aircraft"
    for idx, (name, title, color, style) in enumerate(rows):
        if "--" in sys.argv and name not in sys.argv[sys.argv.index("--") + 1 :]:
            continue
        for quality in range(3):
            make()
        print("READY", name, flush=True)
