"""Rebuild the Lincoln artwork with shared, unmodified Kestrel R3 meshes."""

import bpy as B, bmesh, math, sys, os, random
from math import *
from mathutils import Vector as V, Matrix as M, Euler
from collections import defaultdict

B.ops.wm.read_factory_settings(use_empty=True)
scene = B.context.scene
random.seed(42)


def mat(n, col, metal=0.22, rough=0.52):
    m = B.data.materials.new(n)
    m.use_nodes = True
    rgba = [(c / 255) ** 2.2 for c in bytes.fromhex(col)] + [1]
    m.diffuse_color = rgba
    b = m.node_tree.nodes.get("Principled BSDF")
    for k, v in [("Base Color", rgba), ("Metallic", metal), ("Roughness", rough)]:
        b.inputs[k].default_value = v
    return m


dark = mat("Underframe", "303641", 0.45)
rubber = mat("Vulcanized", "24252a", 0, 0.86)
tread = mat("Tread", "363639", 0.05, 0.82)
steel = mat("Gunmetal", "555d65", 0.57)
silver = mat("Galvanized", "abb5bc", 0.69, 0.34)
bone = mat("Porcelain", "e7e7dc")
white = mat("Lettering", "faf9ec", 0.04)
amber = mat("Safety", "ffaf12")
red = mat("Vermilion", "d23825")
orange = mat("Rescue", "f55e14")
cool = mat("Sapphire", "254665", 0.45, 0.29)
glass = mat("Tinted glazing", "163647", 0.53, 0.145)
black = mat("Recess", "0d131b", 0.06)
sand = mat("Dune", "c3ac81")
khaki = mat("Mud", "897957")
buff = mat("Dust", "d3c09d")
olive = mat("Lichen", "666d50")
sage = mat("Moss", "83886c")
forest = mat("Forest", "474d37")
batch = defaultdict(lambda: ([], []))
T = M.Identity(4)
stack = []


def push(loc, rot=(0, 0, 0)):
    global T
    stack.append(T)
    T = T @ M.Translation(loc) @ Euler(rot).to_matrix().to_4x4()


def pop():
    global T
    T = stack.pop()


def geom(m, vs, fs):
    a, b = batch[m]
    l = len(a)
    a.extend(T @ V(v) for v in vs)
    b.extend(tuple(l + j for j in f) for f in fs)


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


def ring(x, y, z, w, d, c=0):
    a, b = w / 2, d / 2
    if not c:
        return [
            (x + a * i, y + b * j, z) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]
    c = min(c, a * 0.95, b * 0.95)
    return [
        (x + u, y + v, z)
        for u, v in [
            (-a + c, -b),
            (a - c, -b),
            (a, -b + c),
            (a, b - c),
            (a - c, b),
            (-a + c, b),
            (-a, b - c),
            (-a, -b + c),
        ]
    ]


def box(m, x, y, z, w, d, h, c=0):
    loft(m, [ring(x, y, z + q * h / 2, w, d, c) for q in (-1, 1)])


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


def cyl(m, x, y, z, r, h, n=24, r2=None):
    rod(m, (x, y, z - h / 2), (x, y, z + h / 2), r, n, r2)


def pipe(m, pts, r=0.022, n=6):
    for a, b in zip(pts, pts[1:]):
        rod(m, a, b, r, n)


def disc(m, x, y, z, r, l, n=24):
    rod(m, (x, y - l / 2, z), (x, y + l / 2, z), r, n)


def plate(m, pts, y, d):
    loft(m, [[(x, v, z) for x, z in pts] for v in [y + d / 2, y - d / 2]])


def bolt(x, y, z, r=0.03):
    disc(silver, x, y, z, r, r, 6)


def rbox(m, p, size, rot):
    push(p, rot)
    box(m, 0, 0, 0, *size)
    pop()


font = B.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")


def text(txt, m, p, h, rot=(pi / 2, 0, 0)):
    dat = B.data.curves.new(txt, "FONT")
    dat.body = txt
    dat.font = font
    dat.size = h * 1.98
    dat.align_x = "CENTER"
    dat.align_y = "CENTER"
    dat.resolution_u = 3
    o = B.data.objects.new(txt, dat)
    scene.collection.objects.link(o)
    B.context.view_layer.update()
    a = B.data.meshes.new_from_object(
        o.evaluated_get(B.context.evaluated_depsgraph_get())
    )
    push(p, rot)
    geom(m, [v.co for v in a.vertices], [list(f.vertices) for f in a.polygons])
    pop()
    B.data.objects.remove(o, do_unlink=True)


def rail(m, a, b, z, h, step):
    n = ceil(math.dist(a, b) / step)
    for k in (0.49, 1):
        rod(m, (*a, z + h * k), (*b, z + h * k), 0.024)
    for j in range(n + 1):
        cyl(m, *V(a).lerp(V(b), j / n), z + h / 2, 0.028, h, 6)


def flush():
    for m, (v, f) in batch.items():
        a = B.data.meshes.new(m.name)
        a.from_pydata(v, [], f)
        a.update()
        a.materials.append(m)
        bm = bmesh.new()
        bm.from_mesh(a)
        bmesh.ops.recalc_face_normals(
            bm,
            faces=[
                face for face in bm.faces if not all(e.is_boundary for e in face.edges)
            ],
        )
        bm.to_mesh(a)
        bm.free()
        o = B.data.objects.new(m.name, a)
        scene.collection.objects.link(o)
    batch.clear()


def mast(x, y, z, h, w, colors):
    for k in range(6):
        m = colors[k % 2]
        Z = z + k * h / 6
        l = h / 6
        a = w * (1 - 0.117 * k)
        b = w * (1 - 0.117 * (k + 1))
        for s in (-1, 1):
            for j in (-1, 1):
                rod(
                    m,
                    (x + s * a, y + j * a, Z),
                    (x + s * b, y + j * b, Z + l),
                    w * 0.089,
                )
                rod(
                    m,
                    (x + s * a, y + j * a, Z),
                    (x + s * b, y - j * b, Z + l),
                    w * 0.056,
                )
                rod(
                    m,
                    (x + s * a, y + j * a, Z),
                    (x - s * b, y + j * b, Z + l),
                    w * 0.056,
                )
            box(m, x, y + s * a, Z, a * 2, 0.065, 0.09)
            box(m, x + s * a, y, Z, 0.065, a * 2, 0.09)
    box(steel, x, y, z + h, w * 1.1, w * 1.1, 0.138)


from pathlib import Path

nav = mat("Haze grey", "86909a", 0.21, 0.63)
light = mat("Weathered steel", "adb4bb", 0.16, 0.6)
deep = mat("Shadow grey", "565e66")
deck = mat("Worn nonskid", "4b5056", 0, 0.92)
yellow = mat("Weathered yellow", "d3a543")
line = mat("Chalk", "cbc9bd")
window = mat("Glass", "183844", 0.28, 0.32)

sides = [-1, 1]


def beam(m, a, b, w, z):
    d = V(b) - V(a)
    n = V((-d.y, d.x)).normalized() * w * 0.5
    slab(m, [V(a) - n, V(b) - n, V(b) + n, V(a) + n], z, 0.008)


def ball(m, x, y, z, r):
    loft(
        m,
        [
            [
                (
                    x + r * sin(t) * cos(a * tau / 12),
                    y + r * sin(t) * sin(a * tau / 12),
                    z + r * cos(t),
                )
                for a in range(12)
            ]
            for t in [pi - 0.03, 2.56, 2.11, 1.57, 1.04, 0.56, 0.03]
        ],
    )


stations = [
    (-84, 11, 7),
    (-77, 13, 9),
    (-58, 14, 10),
    (-28, 14.25, 10.7),
    (20, 14.25, 10.6),
    (38, 13.8, 9.4),
    (53, 12.67, 7.1),
    (67, 11.12, 4.1),
    (79, 9.74, 1.09),
    (85, 8.8, 0.16),
]
loft(
    nav,
    [
        [
            (-w, y, 9.02),
            (-w, y, 6.45),
            (-b, y, 0.4),
            (b, y, 0.4),
            (w, y, 6.45),
            (w, y, 9.02),
        ]
        for y, w, b in stations
    ],
)
loft(
    rubber,
    [
        [(-b, y, 0.41), (-b * 0.991, y, -0.44), (b * 0.991, y, -0.44), (b, y, 0.41)]
        for y, w, b in stations
    ],
)


def keel(y, w, b):
    depth = {-84: 1.72, -77: 2.55}.get(y, 4.45)
    return [
        (x, y, z)
        for x, z in [
            (-b * 0.991, -0.43),
            (-b * 0.94, -depth * 0.7),
            (-b * 0.68, -depth),
            (b * 0.68, -depth),
            (b * 0.94, -depth * 0.7),
            (b * 0.991, -0.43),
        ]
    ]


loft(mat("Hull primer", "782e26"), [keel(*s) for s in stations])
P = [
    (-14, -86),
    (9, -86),
    (16, -78),
    (16, -65),
    (19, -63),
    (19, -42),
    (17, -41),
    (17, -27),
    (19.6, -25),
    (19.6, 23),
    (17, 26),
    (17, 40),
    (13, 44),
    (10.58, 82),
    (9.4, 86),
    (-9.4, 86),
    (-11.49, 56),
    (-14, 39),
    (-24.99, 23),
    (-24.99, 13),
    (-22, -8),
    (-22, -30),
    (-18, -34),
    (-18, -50),
    (-16, -52),
    (-16, -83),
]
slab(nav, P, 9.031, 1.086)
slab(deck, P, 9.61, 0.119)
for a, b in zip(P, P[1:] + P[:1]):
    d = V(b) - V(a)
    n = V((d.y, -d.x)).normalized()
    beam(line, V(a) - n * 0.497, V(b) - n * 0.497, 0.113, 9.686)
    beam(deep, V(a) + n * 0.26, V(b) + n * 0.26, 0.864, 8.901)
    for k in [0.07, 0.53]:
        rod(
            light,
            (*(V(a) + n * 0.699), 8.94 + k),
            (*(V(b) + n * 0.699), 8.94 + k),
            0.035,
            4,
        )
    for i in range(ceil(d.length / 1.65)):
        p = V(a) + d * i / ceil(d.length / 1.65)
        rod(nav, (*p, 8.52), (*(p + n * 0.72), 9.49), 0.054, 4)
        if i % 2 == 0:
            box(bone if i % 4 else amber, *p, 9.702, 0.17, 0.21, 0.079)


def lane(x, y):
    return x - 0.157 * (y + 81), y


for s in sides:
    for k, w, m in [(6, 0.41, line), (6.58, 0.12, yellow)]:
        beam(m, lane(k * s, -85), lane(k * s, 23), w, 9.7)
    for y in range(-84, 22, 3):
        beam(line, lane(5.27 * s, y), lane(5.27 * s, y + 1.24), 0.19, 9.713)
    for y in [-82, -76, -70]:
        beam(line, lane(3.27 * s, y), lane(3.27 * s, y + 3.76), 1.21, 9.71)
    for x, y, u, v in [
        (s * 3.63, 13, s * 5.32, 81),
        (-12 + s * 3, -24, -17 + s * 3, 17),
    ]:
        beam(black, (x, y), (u, v), 0.374, 9.699)
        beam(silver, (x, y), (u, v), 0.124, 9.711)
        for j in range(12):
            a = V((x + 0.63 * s, y))
            d = V((u - x, v - y))
            beam(line, a + d * j / 12, a + d * (j + 0.46) / 12, 0.197, 9.73)
    for y in [-63, -60, -57, -54]:
        beam(dark, lane(-6.9, y), lane(6.9, y + 1.4), 0.092, 9.72)
for y in range(-84, 22, 3):
    beam(yellow, lane(0, y), lane(0, y + 1.932), 0.287, 9.726)
for y in [5, 12, 19, 26, 33, 40, 47, 54, 61]:
    beam(yellow, (0, y), (0, y + 3.46), 0.211, 9.707)
text("72", line, (0, 71, 9.743), 4.34, (0, 0, pi))
# supporting galleries and deck edge elevators
for x, y, l in [
    (17, -71, 10),
    (20, -52, 17),
    (20, -13, 20),
    (20, 9, 16),
    (17.8, 33, 12),
    (13.5, 54, 10),
    (-14, 49, 11),
    (-25.4, 18, 9),
    (-23, -17, 23),
    (-18.7, -42, 13),
    (-16.7, -69, 20),
]:
    s = copysign(1, x)
    w = abs(x) - 10
    box(nav, x - s * w / 2, y, 6.765, w, l, 3.579, 0.259)
    box(deep, x, y, 6.936, 0.14, l - 0.36, 1.758)
    box(nav, x - s * 0.846, y, 5.68, 3.975, l + 0.14, 0.27)
    rail(
        light, (x + s * 1.046, y - l / 2), (x + s * 1.046, y + l / 2), 5.81, 0.597, 1.46
    )
    for i in range(int(l / 1.48)):
        Y = y - l * 0.5 + 0.762 + i * 1.48
        box(nav, x + 0.065 * s, Y, 7.08, 0.367, 0.165, 2.857)
        for z in [6.58, 7.24]:
            box(steel, x + 0.088 * s, Y + 0.595, z, 0.122, 1.031, 0.124)
        rod(
            light,
            (x + s * 1.069, Y - 0.58, 5.36),
            (x + s * 1.069, Y + 0.58, 5.36),
            0.185,
            8,
        )
        for u in [-0.31, 0.31]:
            box(steel, x + s * 1.069, Y + u, 5.34, 0.393, 0.063, 0.392)
        if i % 2 == 0:
            rod(nav, (s * 12, Y, 2.69), (x, Y, 5.58), 0.24, 5)
    for u in [-0.36, 0.36]:
        rod(
            steel,
            (x + s * 0.9, y + u * l, 5.8),
            (x + s * 1.88, y + u * l, 12.98),
            0.059,
            5,
        )
for x, y in [(21, -34), (23, 1), (22, 25), (-21, -56)]:
    s = copysign(1, x)
    box(steel, x - s * 6.78, y, 6.664, 0.371, 10.134, 5.213)
    for i in range(12):
        box(deep, x - s * 6.562, y, 5.167 + i * 0.272, 0.158, 9.93, 0.113)
    for j in sides:
        box(nav, x - 3.56 * s, y + j * 5.36, 6.423, 6.978, 0.531, 5.07)
        rod(
            steel,
            (x - 0.11 * s, y + j * 5.136, 3.99),
            (x - 0.11 * s, y + j * 5.136, 9.586),
            0.164,
        )
    box(nav, x - 4.325 * s, y, 9.253, 8.65, 10.885, 0.818)
    box(deep, x - 4.325 * s, y, 9.674, 8.65, 10.885, 0.036)
    for j in sides:
        box(yellow, x - 4.374 * s, y + 5.17 * j, 9.724, 8.446, 0.092, 0.013)
    for j in range(21):
        box(line, x - 0.21 * s, y - 4.99 + j * 0.499, 9.724, 0.32, 0.212, 0.021)


# island and cantilevered decks
def block(x, y, z, w, l, h, m=nav, c=0.55):
    box(m, x, y, z, w, l, h, c)
    box(light, x, y, z + h * 0.5, w + 0.236, l + 0.296, 0.114, c)


def bridge(y, z, w, l):
    block(14.84, y, z - 0.696, w + 0.282, l + 0.26, 0.243, deep)
    loft(
        window,
        [
            ring(14.84, y, z - 0.573, w - 0.467, l - 0.487, 0.76),
            ring(14.84, y, z + 0.586, w, l, 0.88),
        ],
    )
    box(nav, 14.84, y, z + 0.706, w + 0.61, l + 0.688, 0.249, 0.89)
    for s in sides:
        for i in range(13):
            v = y + (l - 2) * (0.5 - i / 12)
            rod(
                nav,
                (14.84 + s * (w / 2 - 0.226), v, z - 0.6),
                (14.84 + s * w * 0.5, v, z + 0.6),
                0.066,
                4,
            )
        for i in range(8):
            x = 14.84 + (w - 2) * (0.5 - i / 7)
            rod(
                light,
                (x, y + s * (l / 2 - 0.231), z - 0.58),
                (x, y + s * l / 2, z + 0.63),
                0.059,
                4,
            )
        rail(
            light,
            (14.84 + s * (w / 2 + 0.189), y - l / 2 + 0.774),
            (14.84 + s * (w / 2 + 0.189), y + l / 2 - 0.774),
            z + 0.83,
            0.426,
            1.48,
        )


block(14.87, -13.41, 13.467, 5.679, 16.92, 7.57)
block(14.93, -13.06, 16.33, 6.334, 18.1, 1.7)
bridge(-12.46, 17.979, 7.34, 19.294)
block(14.85, -12.869, 19.223, 6.73, 15.214, 0.839)
bridge(-11.695, 20.484, 7.92, 16.246)
block(14.711, -14.735, 21.973, 5.482, 10.188, 1.364)
bridge(-8.21, 22.144, 6.545, 6.758)
for s in sides:
    X = 14.87 + s * 2.858
    for m, d, z in [(steel, 0.037, 13.01), (white, 0.081, 13.144)]:
        text("72", m, (X + s * d, -12.921, z), 3.681, (pi / 2, 0, s * pi / 2))
    for y in [-20.023, -18.354, -7.25, -5.945]:
        box(deep, X, y, 12.768, 0.298, 1.213, 3.986)
        for k in range(10):
            box(nav, X + s * 0.167, y, 11.124 + 0.335 * k, 0.118, 1.159, 0.146)
    for y in [-17.184, -8.456]:
        for i in sides:
            rod(
                light,
                (X + s * 0.265, y + i * 0.21, 9.77),
                (X + s * 0.265, y + i * 0.21, 15.612),
                0.053,
                5,
            )
        for j in range(16):
            rod(
                deep,
                (X + s * 0.265, y - 0.21, 9.857 + j * 0.365),
                (X + s * 0.265, y + 0.21, 9.857 + j * 0.365),
                0.036,
                4,
            )
    for z, l in [(15.62, 17), (17.19, 18), (19.662, 15)]:
        x = 14.84 + s * (4.23 if z > 16 else 3.546)
        box(nav, x - 0.544 * s, -12.952, z - 0.066, 1.418, l, 0.136)
        rail(light, (x, -12.952 - l / 2), (x, -12.952 + l / 2), z, 0.493, 1.013)
        for i in range(8):
            rod(
                deep,
                (x, -20 + i * 2, z),
                (x - 1.091 * s, -20 + i * 2, z - 0.83),
                0.069,
                4,
            )
    for i in range(9):
        box(black, 14.84 + s * 3.207, -19 + i * 1.444, 16.453, 0.113, 0.559, 0.367)
for z in [11.64, 13.31, 14.83]:
    block(14.9, -4.435, z, 4.428, 1.989, 0.273)
    rail(light, (12.998, -3.432), (16.777, -3.432), z + 0.151, 0.424, 0.983)
    for i in range(6):
        box(window, 13.32 + i * 0.607, -4.914, z + 0.66, 0.45, 0.11, 0.379)
text("ABE", white, (14.85, -3.412, 14.795), 0.394, (pi / 2, 0, pi))
for x, y, z, r in [
    (12, -5.675, 23.507, 0.62),
    (14, -5.623, 23.749, 0.849),
    (16.264, -5.674, 23.762, 0.731),
    (18.471, -7.66, 21.984, 0.69),
    (18.727, -19, 19.557, 0.734),
    (11.166, -18.708, 19.851, 0.827),
    (15, -22.98, 19.583, 1.013),
    (12.71, -21, 19.58, 0.847),
]:
    cyl(nav, x, y, z - 0.812, r * 0.661, 1.569)
    ball(bone, x, y, z, r)
for y, z, h, w in [(-13.481, 22.634, 11.05, 1.437), (-25.134, 9.66, 15.67, 1.614)]:
    mast(14.84, y, z, h, w, [deep, nav])
    for i in range(3):
        k = z + h - i * 2.938
        u = 6.15 + i * 0.812
        box(nav, 14.84, y, k, u, 2.011, 0.221, 0.279)
        for s in sides:
            rod(deep, (14.84 + s * u * 0.451, y, k), (14.84, y, k - 2.163), 0.091)
            for j in range(3):
                x = 14.84 + s * (u / 2 - 0.36 * j)
                cyl(deep, x, y, k + 0.934, 0.044, 1.90, 6)
                cyl(white, x, y, k + 1.765, 0.076, 0.657, 6)
        rail(light, (15 - u / 2, y + 0.986), (14.7 + u / 2, y + 0.986), k, 0.421, 0.879)
    cyl(steel, 14.84, y, z + h + 1.627, 0.125, 4)
    if y < -20:
        box(deep, 14.84, y, z + h + 1.476, 5.491, 0.372, 2.937, 0.167)
        for i in range(13):
            box(nav, 12.304 + i * 0.423, y + 0.196, z + h + 1.481, 0.061, 0.143, 2.909)
    else:
        ball(white, 14.84, y, z + h + 0.744, 0.637)
        cyl(red, 14.84, y, z + h + 3.67, 0.091, 0.151)
for y in [-16.61, -19.14]:
    for i in range(4):
        x = 12.929 + i * 1.238
        box(steel, x, y, 22.938, 1.116, 1.809, 0.61, 0.14)
        for k in range(5):
            box(deep, x, y - 0.613 + 0.31 * k, 23.27, 1.096, 0.105, 0.103)
# Chocks and wheels are separate scenery. All aircraft use the published GLB.
# Original Lincoln 0.3 deck coordinates (x, y, heading in degrees).
parking = [
    (11, -76, 66),
    (12, -70, 66),
    (14, -64, 66),
    (15, -58, 66),
    (15, -52, 66),
    (15, -46, 66),
    (16, -39, 66),
    (16, -32, 66),
    (15, 1, 79),
    (15, 7, 79),
    (15, 13, 79),
    (15, 19, 79),
    (15, 25, 79),
    (13, 31, 65),
    (12, 37, 65),
    (10, 43, 60),
    (-16, -43, -84),
    (-17, -27, -70),
    (-17.8, -21, -70),
    (-18, -15, -70),
    (-18, -9, -70),
    (-19, -3, -70),
    (-12, -77, -87),
    (-12, -71, -87),
]
jet_scale = 0.78
for x, y, angle in parking:
    push((x, y, 9.684), (0, 0, radians(angle)))
    for dx, dy in [(0, 1.62), (-0.62, -0.61), (0.62, -0.61)]:
        cyl(light, dx, dy, 0.492, 0.038, 0.665, 10)
        rod(rubber, (dx - 0.063, dy, 0.151), (dx + 0.063, dy, 0.151), 0.151, 14)
        box(yellow, dx, dy + 0.172, 0.042, 0.245, 0.093, 0.084)
    pop()
for x, y in [
    (7, -21),
    (7, -17),
    (7, -13),
    (7, -9),
    (7, -5),
    (9, -26),
    (-9, -62),
    (9, 52),
]:
    box(yellow, x, y, 10.123, 1.183, 2.494, 0.612, 0.131)
    box(steel, x, y + 0.56, 10.529, 1.032, 0.924, 0.41)
    for u in [-0.852, 0.852]:
        rod(black, (x - 0.685, y + u, 9.925), (x + 0.685, y + u, 9.925), 0.257, 8)
for s in sides:
    for j in range(6):
        box(black, s * (1.53 + j * 0.921), 85.01, 7.494, 0.641, 0.123, 0.409)
    x = 9.81 * s
    rod(steel, (9.37 * s, 79, 6.752), (x, 79, 6.752), 0.793, 16)
    rod(rubber, (x, 79, 6.752), (10 * s, 79, 6.752), 0.591, 16)
    pipe(khaki, [(10.12 * s, 79, 6.993), (10.12 * s, 79, 5.379)], 0.158)
    pipe(
        khaki,
        [
            (10.12 * s, 78.086, 6.203),
            (10.12 * s, 78.401, 5.619),
            (10.12 * s, 79, 5.379),
            (10.12 * s, 79.598, 5.619),
            (10.12 * s, 79.914, 6.203),
        ],
        0.147,
    )
    for j in range(12):
        y = 60.431 + j * 1.29
        x = (12.79 - (y - 53) * 0.119) * s
        box(steel, x, y, 7.771, 0.194, 0.719, 0.324)
    for j in range(6):
        x = 6.49 * s
        box(amber, x, 13.9 + j * 1.511, 9.74, 0.272, 0.597, 0.016)
    for y in [7, 28, 48]:
        for j in range(5):
            box(white, (9.21 + j * 0.264) * s, y, 9.704, 0.155, 0.424, 0.012)
# Stylized propeller scenery with centered pivots for the viewer.
oxide = mat("Keel", "823732", 0.3, 0.52)
pivot = {}
for j, x in enumerate([-7.35, -2.46, 2.46, 7.35]):
    y = -82 if abs(x) > 4 else -84.5
    z = -4.61 if abs(x) > 4 else -5.15
    rod(steel, (x, -67, -2.7), (x, y, z), 0.32, 16)
    rod(oxide, (x, -67, -2.7), (x, y + 3, z + 0.37), 0.68, 16, 0.47)
    for u in [-1, 1]:
        rod(oxide, (x + u * 1.41, y + 4.1, -2.66), (x, y + 2, z + 0.19), 0.19, 10)
    rod(black, (x, y + 0.72, z), (x, y + 1.08, z), 0.51, 20)
    gold = mat("Screw" + str(j), "c19853", 0.65, 0.32)
    pivot[gold.name] = (x, y, z)
    rod(gold, (0, 0.56, 0), (0, -0.52, 0), 0.492, 24, 0.419)
    rod(gold, (0, -0.52, 0), (0, -0.865, 0), 0.419, 24, 0.124)
    for k in range(5):
        ang = k * tau / 5 + j * 0.33
        rings = []
        for t, w, sweep in [
            (0.32, 0.23, 0),
            (0.84, 0.411, 0.04),
            (1.44, 0.55, 0.238),
            (1.86, 0.42, 0.49),
            (2.024, 0.211, 0.68),
            (2.075, 0.061, 0.76),
        ]:
            ring = []
            for l in range(10):
                a = l * tau / 10
                b = w * cos(a)
                ring.append(
                    (
                        t * cos(ang) - (sweep + b) * sin(ang),
                        0.044 * sin(a) + (-1 if x < 0 else 1) * b * 0.48,
                        t * sin(ang) + (sweep + b) * cos(ang),
                    )
                )
            rings.append(ring)
        loft(gold, rings)
for x in [-5.07, 5.07]:
    cyl(oxide, x, -85, -2.14, 0.363, 3.8)
    loft(
        oxide,
        [
            [
                (x - 0.24, -86.76, -3.16),
                (x + 0.24, -86.76, -3.16),
                (x + 0.35, -83.9, -3.16),
                (x - 0.35, -83.9, -3.16),
            ],
            [
                (x - 0.14, -87.21, -6.94),
                (x + 0.14, -87.21, -6.94),
                (x + 0.225, -85.29, -6.94),
                (x - 0.225, -85.29, -6.94),
            ],
        ],
    )
flush()
for o in scene.objects:
    if o.name in pivot:
        o.location = pivot[o.name]


import numpy as np

rng = np.random.default_rng(72)


def finishpaint(m, W, H, u, v, base, flight=False):
    o = next(o for o in scene.objects if o.data.materials[0] == m)
    uv = o.data.uv_layers.new()
    for k, l in enumerate(o.data.loops):
        x, y, z = o.data.vertices[l.vertex_index].co
        uv.data[k].uv = (
            (x if flight else y) / u + 0.5,
            (y if flight else z - 10) / v + 0.5,
        )
    y, x = np.ogrid[-v / 2 : v / 2 : H * 1j, -u / 2 : u / 2 : W * 1j]
    val = rng.normal(0, 5, (H, W))
    for n, w in [(10, 3), (33, 2.9), (100, 2.1)]:
        val += (
            rng.normal(0, w, (H // n + 1, W // n + 1)).repeat(n, 0).repeat(n, 1)[:H, :W]
        )
    if flight:
        val -= np.where((x % 3.18 < 0.060) | (y % 6 < 0.065), 10, 0)
        val -= np.where(
            ((x % 1.56 - 0.78) ** 2 + (y % 1.56 - 0.78) ** 2) < 0.007, 35, 0
        )
        for a in [-1, 1]:
            for i in range(62):
                p = rng.uniform(-76, -38)
                q = rng.uniform(20, 64)
                X = (
                    x
                    + 0.157 * (y + 81)
                    - a * 1.34
                    - rng.normal(0, 0.29)
                    - rng.normal(0, 0.009) * (y - p)
                )
                val -= (
                    np.clip(1 - abs(X) / 0.147, 0, 1)
                    * np.maximum(0, 1 - abs(y - p) / q)
                    * (y > p)
                    * rng.uniform(3, 14)
                )
            val -= np.exp(-((x - a * 4.47) ** 2) / 1.64) * (y > 13) * (y < 79) * 14
    else:
        val -= np.clip((y + 11) / 16, 0, 1) * -12
        val -= np.where((x % 3.2 < 0.08) | (y % 1.82 < 0.05), 8, 0)
        val -= rng.uniform(0, 14, (1, W)) * np.clip((y + 10) / 17, 0, 1)
    # Faded nonskid repairs and fine warm runoff under the galleries
    tint = np.zeros_like(val)
    if flight:
        for i in range(190):
            j, k = rng.integers(0, H), rng.integers(0, W)
            area = np.s_[j : j + rng.integers(9, 98), k : k + rng.integers(8, 55)]
            val[area] += rng.uniform(-7, 6)
            tint[area] = rng.uniform(-3, 4)
        tint += 4.3 * np.cos(y * 0.153) + 1.1 * np.sin(x * 2.8)
    else:
        val -= np.clip((3 - y - 10) * 6, 0, 23)
        for i in range(205):
            j = rng.integers(0, W - 8)
            k = rng.integers(206, 249)
            l = rng.integers(9, 54)
            tint[k - l : k, j : j + 5] += np.linspace(0, rng.uniform(3, 24), l)[
                :, None
            ] * np.array([0.12, 0.57, 1, 0.42, 0.17])
    pix = np.ones((H, W, 4), "f")
    for i, t in enumerate(base):
        pix[:, :, i] = np.clip((val + t + tint * [0.61, -0.32, -0.77][i]) / 255, 0, 1)
    im = B.data.images.new(m.name + " patina", width=W, height=H)
    im.pixels.foreach_set(pix.ravel())
    im.update()
    im.pack()
    nt = m.node_tree
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = im
    nt.links.new(t.outputs[0], nt.nodes.get("Principled BSDF").inputs["Base Color"])


finishpaint(deck, 1024, 3072, 60, 180, [74, 76, 79], True)
finishpaint(nav, 2048, 512, 180, 52, [133, 141, 149])
import struct, json, tempfile, hashlib


def unpack(file):
    raw = file.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20 : 20 + size]), raw[28 + size :]


def combine(hull, target):
    g, data = unpack(hull)
    jet = Path("dist/models/f35-visual/Kestrel-R3.glb")
    j, body = unpack(jet)
    assert (
        hashlib.sha256(jet.read_bytes()).hexdigest()
        == "6feac595f840a8cbb40d49c41c24acd6eb5f3ed5d36475b384d221d636167e09"
    )
    offsets = {
        key: len(g.setdefault(key, []))
        for key in [
            "bufferViews",
            "accessors",
            "images",
            "textures",
            "samplers",
            "materials",
            "meshes",
        ]
    }
    for v in j["bufferViews"]:
        v["byteOffset"] = v.get("byteOffset", 0) + len(data)
    for a in j["accessors"] + j["images"]:
        a["bufferView"] += offsets["bufferViews"]
    for t in j["textures"]:
        t["source"] += offsets["images"]
        t["sampler"] += offsets["samplers"]
    for m in j["materials"]:
        p = m["pbrMetallicRoughness"]
        if "baseColorTexture" in p:
            p["baseColorTexture"]["index"] += offsets["textures"]
    for mesh in j["meshes"]:
        for p in mesh["primitives"]:
            p["material"] += offsets["materials"]
            p["indices"] += offsets["accessors"]
            for key in p["attributes"]:
                p["attributes"][key] += offsets["accessors"]
    for key in offsets:
        g[key] += j[key]
    for node in g["nodes"]:
        node["scale"] = [1.6] * 3
        if "translation" in node:
            node["translation"] = [v * 1.6 for v in node["translation"]]
    for k, (x, y, angle) in enumerate(parking):
        half_angle = radians(angle) / 2
        for part in j["nodes"]:
            g["scenes"][0]["nodes"].append(len(g["nodes"]))
            g["nodes"].append(
                dict(
                    mesh=part["mesh"] + offsets["meshes"],
                    name=f"Kestrel_{k+1}_{part['name']}",
                    translation=[1.6 * x, 1.6 * 10.639, -1.6 * y],
                    rotation=[0, sin(half_angle), 0, cos(half_angle)],
                    scale=[1.6 * jet_scale] * 3,
                )
            )
    data += body
    g["buffers"][0]["byteLength"] = len(data)
    raw = json.dumps(g, separators=(",", ":")).encode()
    raw += b" " * (-len(raw) % 4)
    target.write_bytes(
        struct.pack(
            "<4sIII4s", b"glTF", 2, 28 + len(raw) + len(data), len(raw), b"JSON"
        )
        + raw
        + struct.pack("<I4s", len(data), b"BIN\0")
        + data
    )


with tempfile.TemporaryDirectory() as tmp:
    hull = Path(tmp) / "ship.glb"

    def save(target):
        B.ops.export_scene.gltf(
            filepath=str(hull),
            export_format="GLB",
            export_apply=True,
            export_animations=False,
        )
        combine(hull, Path("dist") / target)

    save("models/atlas-ocean-gallery/Lincoln-0.5.0.glb")
    for o in scene.objects:
        if len(o.data.polygons) > 600 and o.name not in [
            "Chalk",
            "Lettering",
            "Worn nonskid",
        ]:
            mod = o.modifiers.new("Far", "DECIMATE")
            mod.ratio = 0.52
    for m in B.data.materials:
        if m.use_nodes:
            for link in list(m.node_tree.links):
                if link.from_node.type == "TEX_IMAGE":
                    m.node_tree.links.remove(link)
    save("variants/lite/atlas-ocean-gallery.glb")
    for o in scene.objects:
        o.modifiers.clear()
    # Retain deck paint and refine highlights on selected structures.
    for m in (nav, deck):
        nodes = m.node_tree.nodes
        tex = next(n for n in nodes if n.type == "TEX_IMAGE")
        m.node_tree.links.new(
            tex.outputs[0], nodes.get("Principled BSDF").inputs["Base Color"]
        )
    for o in scene.objects:
        if (
            o.name
            in ["Underframe", "Weathered steel", "Recess", "Glass", "Shadow grey"]
            and len(o.data.polygons) < 1700
        ):
            mod = o.modifiers.new("Rounded edges", "BEVEL")
            mod.width = 0.016
            mod.segments = 1
            mod.limit_method = "ANGLE"
            mod.angle_limit = 0.78
    save("variants/detail/atlas-ocean-gallery.glb")
