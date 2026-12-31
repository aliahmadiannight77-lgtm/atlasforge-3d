"""Kestrel 07 R3. Fictional exterior artwork. Run with Blender 4.3 from repo root."""

import bpy as B, bmesh, numpy as np
from math import *
from mathutils import Vector as V
from pathlib import Path
from sys import argv

B.ops.wm.read_factory_settings(use_empty=True)
scene = B.context.scene
out = Path(argv[argv.index("--") + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)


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


def num(m, transform, r):
    for arr in [
        [
            (-0.09, 0),
            (-0.46, 0),
            (-0.54, 0.09),
            (-0.54, 0.9),
            (-0.46, 1),
            (-0.09, 1),
            (-0.04, 0.93),
            (-0.04, 0.08),
            (-0.09, 0),
        ],
        [(0.07, 1), (0.56, 1), (0.16, 0)],
    ]:
        path(m, [transform(x, y) for x, y in arr], r)


paint = mat("Slate finish", "596572", 0.26, 0.52)
body = mat("Fuselage", "616d7b", 0.28, 0.51)
nose = mat("Radome", "747c87", 0.15, 0.62)
edge = mat("Light edge tape", "8b959e", 0.24, 0.52)
dark = mat("Deep graphite", "242c37", 0.25, 0.49)
seam = mat("Panel lines", "3b4451", 0.21, 0.59)
coal = mat("Shadow", "080d14", 0.04, 0.75)
glass = mat("Canopy", "926024", 0.63, 0.115)
shader = glass.node_tree.nodes.get("Principled BSDF")
shader.inputs["Alpha"].default_value = 0.69
glass.surface_render_method = "BLENDED"
glass.use_backface_culling = True
seat = mat("Seat", "494a3e", 0.02, 0.84)
steel = mat("Nozzle titanium", "6b6361", 0.74, 0.36)
metal = mat("Burnished lips", "919298", 0.71, 0.27)
heat = mat("Heat tint", "4b4653", 0.65, 0.39)
pale = mat("Stencils", "c3c7c8", 0.18, 0.5)
amber = mat("Service labels", "d7a345")
red = mat("Port", "ee3939")
green = mat("Starboard", "18cbac")
visor = mat("Optical glass", "244b60", 0.58, 0.16)


def stroke(m, ps, w, normal=(0, 0, 1)):
    for a, b in zip(ps, ps[1:]):
        a, b = V(a), V(b)
        u = (b - a).cross(V(normal)).normalized() * w / 2
        geom(m, [a - u, a + u, b + u, b - u], [(0, 1, 2, 3)])


def join(m, rings):
    n = len(rings[0])
    geom(
        m,
        sum(rings, []),
        [
            (j + i, j + i + 1, j + n + i + 1, j + n + i)
            for j in range(0, n * (len(rings) - 1), n)
            for i in range(n - 1)
        ],
    )


# Longitudinal styling curves, nose to tail. The raised shoulders merge into the wing roots.
stations = [
    (4.72, 0.01, -0.11, -0.102, -0.12),
    (4.54, 0.175, -0.083, 0.037, -0.207),
    (4.13, 0.445, -0.035, 0.266, -0.354),
    (3.66, 0.627, 0.005, 0.449, -0.454),
    (3.39, 0.688, 0.02, 0.507, -0.488),
    (2.96, 0.749, 0.045, 0.559, -0.524),
    (2.48, 0.796, 0.072, 0.585, -0.548),
    (1.98, 0.817, 0.09, 0.619, -0.584),
    (1.58, 0.894, 0.1, 0.691, -0.603),
    (1.1, 1.176, 0.108, 0.741, -0.62),
    (0.52, 1.45, 0.113, 0.728, -0.635),
    (-0.32, 1.51, 0.106, 0.679, -0.643),
    (-1.1, 1.486, 0.094, 0.625, -0.616),
    (-1.84, 1.36, 0.085, 0.541, -0.553),
    (-2.35, 1.186, 0.074, 0.487, -0.487),
    (-2.9, 0.962, 0.05, 0.439, -0.44),
    (-3.37, 0.653, 0.02, 0.416, -0.416),
    (-3.63, 0.44, 0, 0.391, -0.391),
]


def profile(y):
    for a, b in zip(stations, stations[1:]):
        if y >= b[0]:
            u = (a[0] - y) / (a[0] - b[0])
            return [p + (q - p) * u for p, q in zip(a[1:], b[1:])]
    return stations[-1][1:]


def surface(y, t):
    w, h, top, bot = profile(y)
    k = min(1, max(0, (w - 0.8) / 0.45))
    r = abs(t)
    f = (1 - r**1.76) ** 0.72
    z = h + (top - h) * (
        f * (1 - k) + k * (0.63 * exp(-3.6 * r * r) + 0.37 * (1 - r**3)) * (1 - r**10)
    )
    return (t * w, y, z)


def skin(x, y, d=0.004):
    w = profile(y)[0]
    return (x, y, surface(y, min(1, abs(x) / w))[2] + d)


def ring(y):
    w, h, top, bot = profile(y)
    return [surface(y, sin(pi * j / 48)) for j in range(-24, 25)] + [
        (w * cos(a * pi / 40), y, h + (bot - h) * sin(a * pi / 40) ** 0.84)
        for a in range(1, 40)
    ]


for a, b in zip(stations, stations[1:]):
    loft(
        nose if a[0] > 3.39 else body,
        [ring(y) for y in np.linspace(a[0], b[0], 6)],
        False,
    )
geom(nose, ring(4.72), [tuple(range(88))])
for y in [3.39, 3.364, -3.398]:
    loft(
        seam,
        [[(x * 1.002, t, z * 1.004) for x, t, z in ring(v)] for v in (y, y + 0.011)],
        False,
    )
# Faceted chin and a recessed, smoke-tinted cockpit with exposed internal artwork.
loft(
    dark,
    [
        [(s * w, y, z) for s, y in [(-1, 3.54), (1, 3.54), (1, 3.19), (-1, 3.19)]]
        for w, z in [(0.141, -0.414), (0.092, -0.569)]
    ],
)
slab(visor, [(-0.093, 3.55), (0.093, 3.55), (0.1, 3.25), (-0.1, 3.25)], -0.568, 0.018)
cab = [
    (3.415, 0.02, 0.503, 0.515),
    (3.26, 0.17, 0.492, 0.636),
    (3.04, 0.278, 0.493, 0.819),
    (2.78, 0.355, 0.494, 0.986),
    (2.56, 0.392, 0.502, 1.074),
    (2.26, 0.398, 0.527, 1.099),
    (1.94, 0.36, 0.576, 1.03),
    (1.58, 0.316, 0.649, 0.922),
    (1.22, 0.249, 0.66, 0.817),
    (0.94, 0.157, 0.699, 0.749),
]


def hoop(row, d=0):
    y, w, z, h = row
    return [
        ((w + d) * cos(pi * j / 32), y, z + (h - z + d) * sin(pi * j / 32) ** 0.78)
        for j in range(33)
    ]


# Reverse strip order to keep outward-facing glass.
def smooth(seq):
    rows = []
    for i in range(len(seq) - 1):
        a, b, c, d = [
            np.array(seq[max(0, min(len(seq) - 1, j))])
            for j in [i - 1, i, i + 1, i + 2]
        ]
        for t in [0, 0.25, 0.5, 0.75]:
            rows.append(
                0.5
                * (
                    2 * b
                    + (-a + c) * t
                    + (2 * a - 5 * b + 4 * c - d) * t * t
                    + (-a + 3 * b - 3 * c + d) * t**3
                )
            )
    return rows + [seq[-1]]


join(glass, [hoop(row)[::-1] for row in smooth(cab[:8])])
for s in (-1, 1):
    join(
        dark,
        [
            [(s * (w + 0.008), y, z + 0.008), (s * w * 0.85, y, z - 0.082)]
            for y, w, z, h in smooth(cab)
        ],
    )
    path(
        dark,
        [
            (s * 0.068, 2.082, 0.977),
            (s * 0.068, 2.097, 0.914),
            (s * 0.159, 2.078, 0.901),
            (s * 0.127, 2.124, 0.789),
        ],
        0.015,
    )
    box(seat, s * 0.095, 2.117, 0.74, 0.127, 0.086, 0.202)
    box(seam, s * 0.138, 2.744, 0.748, 0.102, 0.17, 0.117)
    for i in range(4):
        box(edge, s * (0.065 + 0.031 * i), 2.593, 0.719, 0.021, 0.033, 0.021)
    rod(dark, (s * 0.039, 2.387, 0.618), (s * 0.065, 2.413, 0.734), 0.019)
path(dark, hoop(cab[7], 0.002), 0.034)
join(body, [hoop(row) for row in cab[7:]])
for n in (0, 7):
    path(dark, hoop(cab[n], 0.004), 0.018)
    path(edge, hoop(cab[n], 0.017), 0.006)
box(dark, 0, 2.17, 0.591, 0.543, 1.47, 0.084)
for s in [-1, 1]:
    path(dark, [(s * w, y, z + 0.013) for y, w, z, h in cab], 0.025)
    path(edge, [(s * (w + 0.018), y, z + 0.009) for y, w, z, h in cab], 0.009)
    box(dark, s * 0.232, 2.31, 0.651, 0.076, 0.624, 0.09)
    for j in range(8):
        box(edge, s * 0.237, 2.42 - 0.042 * j, 0.702, 0.027, 0.018, 0.013)
box(dark, 0, 1.99, 0.757, 0.385, 0.191, 0.356)
box(seat, 0, 2.075, 0.752, 0.317, 0.118, 0.298)
box(coal, 0, 2.038, 0.929, 0.194, 0.131, 0.127)
box(dark, 0, 2.74, 0.681, 0.431, 0.24, 0.142)
box(visor, 0, 2.653, 0.802, 0.23, 0.023, 0.127)
for k in [-1, 1]:
    rod(dark, (k * 0.083, 2.652, 0.744), (k * 0.117, 2.652, 0.878), 0.013)
path(edge, [(0, 2.158, 0.738), (0, 2.146, 0.778)], 0.017)
for s in [-1, 1]:
    path(
        edge,
        [
            (s * 0.084, 2.04, 0.904),
            (s * 0.127, 2.145, 0.858),
            (s * 0.085, 2.151, 0.652),
        ],
        0.015,
    )
    path(amber, [(s * 0.11, 2.069, 0.841), (s * 0.135, 2.093, 0.81)], 0.01)
# Angular shoulder fairings with an inset lip, inner wall and recessed cavity.
for s in [-1, 1]:
    mouth = [
        (0.699, 0.145),
        (0.92, 0.247),
        (1.272, 0.257),
        (1.38, 0.149),
        (1.282, -0.342),
        (1.09, -0.466),
        (0.832, -0.423),
        (0.717, -0.241),
    ]

    def lip(f, dy=0):
        return [
            (
                s * (1.038 + (x - 1.038) * f),
                2.046 - (x - 0.72) * 0.67 + z * 0.59 + dy,
                -0.082 + (z + 0.082) * f,
            )
            for x, z in mouth
        ]

    def contour(y, w, h, k):
        return [
            (s * (w + (x - 1.038) * h), y, (z + 0.082) * k - 0.082) for x, z in mouth
        ]

    loft(
        paint,
        [
            lip(1),
            contour(1.16, 1.07, 1.193, 1.224),
            contour(0.46, 1.067, 1.38, 1.235),
            contour(-0.96, 0.974, 1.55, 1.23),
            contour(-2.16, 0.866, 1.12, 1.04),
            contour(-3.18, 0.757, 0.516, 0.65),
            contour(-3.56, 0.75, 0.251, 0.284),
        ],
        False,
    )
    loft(edge, [lip(1.012, 0.004), lip(0.949, 0.015)], False)
    loft(dark, [lip(0.949, 0.015), lip(0.891, -0.073)], False)
    loft(coal, [lip(0.891, -0.073), lip(0.762, -0.367)], False)
    geom(coal, lip(0.762, -0.36), [tuple(range(8))])
    path(
        edge,
        [
            (s * 0.47, 3.83, -0.008),
            (s * 0.681, 3.38, 0.024),
            (s * 0.746, 2.96, 0.052),
            (s * 0.793, 2.45, 0.079),
            (s * 0.819, 1.987, 0.105),
        ],
        0.009,
    )

    # Surface details projected on the intake surrounds.
    def side(y, t):
        A, B, C, D = (
            lip(1),
            contour(1.16, 1.07, 1.193, 1.224),
            contour(0.46, 1.067, 1.38, 1.235),
            contour(-0.96, 0.974, 1.55, 1.23),
        )

        def lerp(a, b, t):
            return V(a) * (1 - t) + V(b) * t

        for l, r in [(A, B), (B, C), (C, D)]:
            if y >= r[3][1]:
                a, b = lerp(l[3], l[4], t), lerp(r[3], r[4], t)
                return lerp(a, b, (y - a.y) / (b.y - a.y)) + V((s * 0.006, 0, 0))

    def S(m, pts, w=0.01):
        stroke(m, [side(y, t) for y, t in pts], w, (s, 0, 0))

    for y in [1.16, 0.46]:
        S(seam, [(y, 0.02), (y, 0.98)], 0.009)
    S(edge, [(1.66, 0.06), (1.145, 0.06), (0.46, 0.06), (-0.91, 0.06)], 0.021)
    S(
        seam,
        [
            (1.488, 0.199),
            (1.232, 0.199),
            (1.232, 0.664),
            (1.419, 0.664),
            (1.488, 0.199),
        ],
        0.008,
    )
    S(
        edge,
        [(1.505, 0.16), (1.453, 0.347), (1.457, 0.395), (1.4, 0.701), (1.235, 0.701)],
        0.012,
    )
    S(edge, [(1.264, 0.453), (1.361, 0.246), (1.407, 0.454), (1.264, 0.453)], 0.011)
    for j in range(3):
        S(pale, [(0.992, 0.5 + j * 0.049), (0.872, 0.5 + j * 0.049)], 0.009)
    for j in range(5):
        S(dark, [(0.75 - 0.046 * j, 0.43), (0.78 - 0.046 * j, 0.622)], 0.019)
    S(seam, [(1.1, 0.763), (0.832, 0.763), (0.737, 0.854), (0.524, 0.854)])
    # Thin leading and trailing edges over a broad, shallow wing.
    wing = [
        (1.022, 1.57),
        (3.256, -0.39),
        (3.41, -0.68),
        (3.41, -1.039),
        (3.279, -1.178),
        (1.097, -1.964),
    ]
    stab = [
        (0.627, -2.265),
        (1.169, -2.07),
        (2.143, -3.201),
        (2.049, -3.863),
        (1.874, -3.891),
        (0.687, -3.327),
    ]

    def wingpanel(poly, z):
        def row(k, h):
            cx = sum(x for x, y in poly) / len(poly)
            cy = sum(y for x, y in poly) / len(poly)
            return [
                (s * (cx + (x - cx) * k), cy + (y - cy) * k, z + h) for x, y in poly
            ]

        loft(paint, [row(0.899, -0.094), row(1, -0.046), row(1, -0.031), row(0.925, 0)])
        for j in range(len(poly)):
            k = (j + 1) % len(poly)
            geom(
                edge if j in (0, 2) else body,
                [
                    row(1, -0.03)[j],
                    row(1, -0.03)[k],
                    row(0.928, 0.002)[k],
                    row(0.928, 0.002)[j],
                ],
                [(0, 1, 2, 3)],
            )

    wingpanel(wing, 0.132)
    wingpanel(stab, 0.065)

    def W(m, ps, w=0.009, z=0.138):
        stroke(m, [(s * x, y, z) for x, y in ps], w)

    W(
        seam,
        [
            (1.425, 0.997),
            (3.175, -0.562),
            (3.252, -0.713),
            (3.25, -1.066),
            (1.545, -1.686),
        ],
        0.012,
    )
    W(seam, [(1.482, -1.1), (3.246, -0.838)])
    W(
        edge,
        [
            (1.507, -1.13),
            (2.183, -1.026),
            (2.207, -1.065),
            (2.339, -1.045),
            (2.369, -1.001),
            (3.269, -0.868),
        ],
        0.032,
    )
    W(seam, [(2.466, -1.382), (2.387, -0.982), (2.228, 0.267)])
    W(seam, [(1.574, 0.705), (1.621, -0.63), (1.495, -0.729), (1.498, -1.566)])
    W(
        edge,
        [
            (1.532, 0.695),
            (1.536, 0.247),
            (1.594, 0.203),
            (1.59, -0.342),
            (1.565, -0.391),
            (1.565, -0.637),
        ],
        0.028,
    )
    W(
        edge,
        [
            (1.658, -0.713),
            (1.705, -0.617),
            (2.088, -0.655),
            (2.14, -0.718),
            (2.29, -0.726),
        ],
        0.018,
    )
    W(
        seam,
        [
            (1.65, -0.73),
            (1.71, -0.641),
            (2.081, -0.68),
            (2.131, -0.746),
            (2.299, -0.746),
        ],
        0.007,
    )
    for j in range(18):
        x = 1.695 + j * 0.071
        W(
            edge,
            [
                (x, -1.108 + 0.156 * (x - 1.52)),
                (x + 0.009, -1.108 + 0.156 * (x - 1.52)),
            ],
            0.012,
        )
    W(
        seam,
        [(1.68, 0.459), (2.085, 0.09), (2.132, -0.146), (1.767, -0.108), (1.68, 0.459)],
        0.007,
    )
    W(seam, [(2.668, -0.239), (3.108, -0.63), (3.136, -0.812)], 0.008)
    W(pale, [(2.848, -0.646), (2.986, -0.524), (3.122, -0.646)], 0.03)
    W(edge, [(2.848, -0.727), (2.986, -0.605), (3.122, -0.727)], 0.026)
    W(dark, [(3.305, -0.656), (3.31, -0.954)], 0.066, 0.129)
    W(green if s > 0 else red, [(3.316, -0.719), (3.32, -0.846)], 0.027, 0.135)
    W(
        seam,
        [(1.116, -2.26), (1.909, -3.211), (1.853, -3.667), (0.934, -3.269)],
        0.009,
        0.071,
    )
    W(edge, [(0.934, -3.168), (1.866, -3.554)], 0.029, 0.073)
    for j in range(11):
        x = 1.765 + j * 0.055
        W(seam, [(x, -0.581), (x + 0.035, -0.513)], 0.008)

    # Dorsal panel lines follow the skin instead of floating on flat planes.
    def P(m, p, w=0.012):
        points = []
        for (a, b), (x, y) in zip(p, p[1:]):
            steps = max(1, int(hypot(a - x, b - y) * 14))
            points.extend(
                skin(s * (a + (x - a) * f), b + (y - b) * f)
                for f in np.arange(steps) / steps
            )
        points.append(skin(s * p[-1][0], p[-1][1]))
        stroke(m, points, w)

    P(
        seam,
        [
            (0.033, 0.764),
            (0.309, 0.701),
            (0.541, 0.445),
            (0.541, -0.021),
            (0.426, -0.143),
            (0.426, -0.668),
            (0.271, -0.866),
            (0, -0.866),
        ],
        0.009,
    )
    P(
        edge,
        [
            (0.033, 0.727),
            (0.29, 0.664),
            (0.504, 0.422),
            (0.504, 0.085),
            (0.473, 0.048),
            (0.473, -0.017),
            (0.391, -0.122),
            (0.391, -0.57),
        ],
        0.023,
    )
    P(
        seam,
        [
            (0.027, -0.917),
            (0.276, -0.917),
            (0.535, -1.154),
            (0.555, -1.83),
            (0.329, -2.156),
            (0.328, -2.86),
            (0.223, -3.19),
            (0, -3.19),
        ],
        0.011,
    )
    P(
        edge,
        [
            (0.106, -0.945),
            (0.264, -0.945),
            (0.5, -1.161),
            (0.512, -1.828),
            (0.359, -1.993),
        ],
        0.021,
    )
    P(
        seam,
        [
            (0.637, 1.944),
            (0.66, 1.485),
            (0.915, 1.14),
            (0.927, 0.559),
            (1.312, 0.17),
            (1.328, -0.413),
            (1.236, -0.485),
            (1.236, -1.352),
        ],
    )
    P(
        edge,
        [(0.686, 1.799), (0.705, 1.497), (0.968, 1.138), (0.977, 0.556), (1.316, 0.23)],
        0.034,
    )
    P(
        seam,
        [
            (0.436, 2.956),
            (0.532, 2.767),
            (0.532, 2.127),
            (0.436, 2.046),
            (0.46, 1.392),
            (0.622, 1.123),
        ],
    )
    P(amber, [(0.519, 2.588), (0.519, 2.377)], 0.041)
    P(dark, [(0.522, 2.562), (0.522, 2.454)], 0.014)
    for k in range(8):
        P(dark, [(0.621, -0.18 - 0.047 * k), (0.78, -0.225 - 0.047 * k)], 0.024)
    for k in range(5):
        P(seam, [(0.085, -2.487 - 0.078 * k), (0.237, -2.55 - 0.078 * k)], 0.018)
    # Double row of small fasteners and low-visibility service marks.
    for i in range(14):
        y = 1.626 + i * 0.089
        P(edge, [(0.463, y), (0.463, y + 0.011)], 0.012)
    for i in range(3):
        P(edge, [(0.6 + i * 0.018, 2.38), (0.6 + i * 0.018, 2.58)], 0.008)
    for i in range(3):
        P(edge, [(0.391 + i * 0.026, 1.864), (0.391 + i * 0.026, 1.59)], 0.011)
    P(
        seam,
        [(0.489, 1.038), (0.536, 0.719), (0.739, 0.553), (0.778, 0.337), (0.65, 0.25)],
    )
    P(edge, [(0.602, 1.223), (0.643, 0.766), (0.835, 0.586)])
    P(
        seam,
        [
            (0.571, -1.28),
            (0.722, -1.336),
            (0.701, -1.536),
            (0.567, -1.466),
            (0.571, -1.28),
        ],
    )
    P(
        seam,
        [(0, -2.331), (0.234, -2.331), (0.236, -2.922), (0.08, -3.034), (0, -3.034)],
    )
    P(
        seam,
        [(0.4, -1.91), (0.31, -1.657), (0.31, -1.392), (0.057, -1.122), (0, -1.122)],
    )
    for y in [-1.31, -1.505]:
        P(edge, [(0, y), (0.148, y - 0.124), (0.222, y - 0.068)], 0.015)
    # Rear shoulders, swept fins and artwork.
    rod(paint, (s * 0.809, -3.466, 0.108), (s * 0.848, -1.713, 0.227), 0.097, 16, 0.186)
    rod(paint, (s * 0.848, -1.713, 0.227), (s * 0.961, -0.85, 0.247), 0.186, 16, 0.016)

    def fin(u, y, off=0):
        return (s * (0.792 + 0.535 * u + off), y, 0.132 + u)

    shape = [
        (0, -1.512),
        (1.411, -2.836),
        (1.416, -3.534),
        (0.262, -3.346),
        (0.014, -3.063),
    ]
    loft(paint, [[fin(u, y, d) for u, y in shape] for d in (-0.038, 0.038)])

    def F(m, points, w=0.015, d=0.041):
        stroke(m, [fin(u, y, d) for u, y in points], w, (s, 0, -0.535))

    for d in [-0.042, 0.042]:
        F(dark, [(1.303, -2.778), (1.303, -3.48)], 0.147, d)
        F(edge, [(1.403, -2.838), (1.403, -3.534)], 0.025, d * 1.035)
        F(seam, [(0.243, -3.004), (1.332, -3.281)], 0.014, d)
        F(edge, [(0.212, -1.82), (1.199, -2.733)], 0.034, d)
        F(
            edge,
            [(0.319, -2.036), (0.323, -2.601), (0.264, -2.664), (0.264, -3.057)],
            0.024,
            d,
        )
    F(amber, [(1.248, -2.834), (1.248, -3.457)], 0.02, 0.046)
    num(pale, lambda x, y: fin(0.748 + y * 0.304, -2.817 + s * x * 0.299, 0.046), 0.014)
    for j in range(4):
        F(edge, [(0.671 - j * 0.035, -2.72), (0.671 - j * 0.035, -2.976)], 0.012)
    for j in range(2):
        F(edge, [(0.446 - j * 0.051, -2.39), (0.446 - j * 0.051, -2.578)], 0.019)

    # angular underside hatches
    def belly(x, y):
        w, h, top, bot = profile(y)
        return (s * x, y, h + (bot - h) * max(0, 1 - (x / w) ** 2) ** 0.42 - 0.004)

    for shift in [0, 0.43]:
        pts = [
            (0.047 + shift, 1.51),
            (0.29 + shift, 1.29),
            (0.31 + shift, -1.533),
            (0.209 + shift, -1.72),
            (0.053 + shift, -1.522),
            (0.047 + shift, 1.51),
        ]
        for a, b in zip(pts, pts[1:]):
            stroke(
                seam,
                [
                    belly(a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))
                    for f in np.linspace(0, 1, 41)
                ],
                0.014,
            )


# Segmented exhaust petals with dark recess and layered inner ceramic liner.
def rear(a, y, r):
    return (r * cos(a), y, r * sin(a))


def band(m, y, r, Y, R):
    loft(
        m,
        [[rear(j * tau / 72, t, v) for j in range(72)] for t, v in [(y, r), (Y, R)]],
        False,
    )


band(dark, -3.39, 0.528, -3.691, 0.516)
band(steel, -3.464, 0.531, -3.609, 0.525)
band(metal, -3.575, 0.53, -3.602, 0.528)
band(heat, -3.626, 0.536, -3.694, 0.53)
band(coal, -3.57, 0.39, -4.181, 0.379)
rod(coal, (0, -3.572, 0), (0, -3.589, 0), 0.406, 48)
for j in range(18):
    a = tau * j / 18
    d = pi / 18

    def petal(m, r, y, R, Y, h, w):
        geom(
            m,
            [
                rear(a - d * w, y, r),
                rear(a + d * w, y, r),
                rear(a + d * w, Y, R),
                rear(a, Y - h, R),
                rear(a - d * w, Y, R),
            ],
            [(0, 1, 2, 3, 4)],
        )

    petal(heat, 0.524, -3.667, 0.406, -4.203, 0.115, 1)
    petal(steel if j % 3 else heat, 0.536, -3.681, 0.413, -4.191, 0.115, 0.934)
    petal(metal, 0.42, -4.151, 0.417, -4.197, 0.112, 0.923)
    petal(seam, 0.405, -4.178, 0.392, -3.876, 0, 0.872)
    path(heat, [rear(a, -3.692, 0.54), rear(a, -4.08, 0.443)], 0.005)
    path(heat, [rear(a, -4.09, 0.382), rear(a, -3.636, 0.372)], 0.014)
for y in [-3.71, -3.77, -3.83, -3.89]:
    band(dark, y, 0.375, y - 0.025, 0.369)
flush()
for o in scene.objects:
    mesh = o.data
    m = mesh.materials[0]
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.00001)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if m == glass and max(bm.faces, key=lambda f: f.calc_area()).normal.z < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    if m in [body, nose, glass]:
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            e.smooth = e.calc_face_angle(2) < 0.56
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    uv = mesh.uv_layers.new()
    for p in mesh.polygons:
        k = max(range(3), key=lambda k: abs(p.normal[k]))
        a, c = [i for i in range(3) if i != k]
        for l in p.loop_indices:
            v = mesh.vertices[mesh.loops[l].vertex_index].co
            uv.data[l].uv = (v[a] * 0.375 + 0.1, v[c] * 0.375 + 0.4)
    if m != glass:
        m.use_backface_culling = False
# Embedded satin paint plate.
rng = np.random.default_rng(282)
j, i = np.indices((512, 512))
v = 245 + rng.normal(0, 4, (512, 512)) + 1.6 * np.cos(i * 0.043) * np.sin(j * 0.05)
for k in range(250):
    x, y = rng.integers(0, 512, 2)
    v[x : x + 1, y : y + rng.integers(1, 10)] -= rng.uniform(8, 31)
px = np.ones((512, 512, 4), "f")
px[:, :, :3] = np.clip(v[:, :, None] / 255, 0, 1)
img = B.data.images.new("Satin finish", width=512, height=512)
img.pixels.foreach_set(px.ravel())
img.update()
img.pack()
for m in [paint, body, nose]:
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = nodes.get("Principled BSDF")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1
    mix.inputs[6].default_value = bs.inputs["Base Color"].default_value[:]
    link(tex.outputs[0], mix.inputs[7])
    link(mix.outputs[2], bs.inputs["Base Color"])
scene["Attribution"] = (
    "Kestrel 07 R3. Adapted from AtlasForge 3D CC BY 4.0 exterior artwork. Artistic proportions only."
)
B.context.preferences.filepaths.save_version = 0
B.ops.wm.save_as_mainfile(filepath=str(out / "Kestrel-R3.blend"))
B.ops.export_scene.gltf(
    filepath=str(out / "Kestrel-R3.glb"), export_format="GLB", export_animations=False
)
