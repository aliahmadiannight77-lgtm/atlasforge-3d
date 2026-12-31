"""Original tracked vehicle artwork. Run in Blender 4.3 from repo root."""

import bpy as b, bmesh, math, sys
from math import sin, cos, tau
from mathutils import Vector
from pathlib import Path
import numpy as np

# name, base, contrasting paint, wheels, body length, turret width, roof profile, turret origin, silhouette
designs = [
    ("Arden", "757958", "454e3c", 7, 7.6, 3.15, 0.96, -0.32, "wedge"),
    ("Boreal", "b6bfbc", "596670", 6, 7.05, 2.85, 1.06, 0.2, "block"),
    ("Sirocco", "c7a472", "91714c", 7, 7.85, 3.28, 1.1, -0.58, "arrow"),
    ("Onyx", "424f5d", "26303a", 6, 7.5, 2.56, 0.82, -0.56, "stealth"),
    ("Taiga", "626e46", "393f2f", 6, 6.8, 2.92, 0.88, 0.26, "dome"),
    ("Ember", "935e43", "503e34", 5, 6.2, 2.46, 1.14, 0.58, "scout"),
    ("Fjord", "637886", "34495c", 7, 7.7, 2.83, 1.0, -1.1, "rear"),
    ("Citadel", "958573", "5e5443", 8, 8.2, 3.42, 1.29, -0.16, "heavy"),
    ("Vesper", "485a50", "293733", 6, 7, 2.28, 0.77, 0.36, "low"),
    ("Solstice", "b8a989", "6c624b", 7, 7.64, 3.1, 1.17, 0.04, "mantle"),
]


def color(h):
    return tuple((v / 255) ** 2.2 for v in bytes.fromhex(h)) + (1,)


def build(i, spec, quality):
    name, base, trim, N, L, W, H, X, kind = spec
    lite = quality == "lite"
    high = quality == "detail"
    b.ops.wm.read_factory_settings(use_empty=True)
    mats = []

    def material(label, h, metal=0.19, rough=0.66):
        m = b.data.materials.new(label)
        m.use_nodes = True
        shader = m.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = color(h)
        shader.inputs["Roughness"].default_value = rough
        shader.inputs["Metallic"].default_value = metal
        mats.append(m)

    material("Slate paint", base)
    material("Slate contrast", trim)
    material("Tyre", "212328", 0.05)
    material("Track steel", "494743", 0.58)
    material("Edge", "858680", 0.65)
    material("Intake", "131a1d")
    material("Optics", "25707b", 0.52, 0.14)
    material("Headlight", "ffedc6")
    material("Tail", "ae3322")
    material("Stencil", "e5e2cd")
    material("Marker", "e49a31")
    material("Canvas", "675f48", 0.02)
    if not lite:
        y, x = np.indices((512, 512))
        rng = np.random.default_rng(101 + i)
        noise = rng.normal(0, 8, (512, 512))
        v = 233 + noise + 6 * np.cos(x * 0.11 + y * 0.07)
        if high:
            for _ in range(380):
                a, c = rng.integers(0, 512, 2)
                v[a : a + 1, c : c + rng.integers(1, 14)] -= rng.uniform(15, 75)
            if i in [1, 3, 6, 8]:
                q = x // 14 * 14
                r = y // 14 * 14
                v -= ((np.sin(q * 0.035) + np.sin(r * 0.044 + q * 0.026)) > 0.78) * 59
            elif i in [0, 2, 4, 7, 9]:
                v -= (
                    np.cos(x * 0.032 + np.sin(y * 0.037))
                    + np.sin(y * 0.038 + x * 0.012)
                    > 0.92
                ) * 43
        img = b.data.images.new("Field paint", width=512, height=512)
        pix = np.ones((512, 512, 4), "f")
        pix[:, :, :3] = np.clip(v[:, :, None] / 255, 0, 1)
        img.pixels.foreach_set(pix.ravel())
        img.update()
        img.pack()
        for m in mats[:2]:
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
    verts = []
    faces = []
    colors = []

    def flush(label, origin=(0, 0, 0)):
        mesh = b.data.meshes.new(label)
        mesh.from_pydata([Vector(v) - Vector(origin) for v in verts], [], faces)
        for m in mats:
            mesh.materials.append(m)
        for p, j in zip(mesh.polygons, colors):
            p.material_index = j
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        uv = mesh.uv_layers.new()
        for p in mesh.polygons:
            k = max(range(3), key=lambda n: abs(p.normal[n]))
            a, c = [n for n in range(3) if n != k]
            for l in p.loop_indices:
                v = mesh.vertices[mesh.loops[l].vertex_index].co
                uv.data[l].uv = (v[a] * 0.33, v[c] * 0.33)
        obj = b.data.objects.new(label, mesh)
        obj.location = origin
        b.context.collection.objects.link(obj)
        if high and label in ["Chassis", "Turret"]:
            mod = obj.modifiers.new("Edge glints", "BEVEL")
            mod.width = 0.012
            mod.segments = 1
            mod.limit_method = "ANGLE"
            mod.angle_limit = 0.66
            mod.harden_normals = True
            obj.modifiers.new("Normals", "WEIGHTED_NORMAL")
        verts.clear()
        faces.clear()
        colors.clear()

    def solid(m, rings):
        start = len(verts)
        n = len(rings[0])
        for ring in rings:
            verts.extend(ring)

        def face(ids):
            faces.append(ids)
            colors.append(m)

        face(list(range(start, start + n))[::-1])
        for j in range(len(rings) - 1):
            for k in range(n):
                a = start + j * n + k
                d = start + j * n + (k + 1) % n
                face([a, d, d + n, a + n])
        face(list(range(len(verts) - n, len(verts))))

    def ring(x, y, z, l, w, c):
        a = l / 2
        d = w / 2
        c = min(c, a * 0.96, d * 0.96)
        points = (
            [(-a, -d), (a, -d), (a, d), (-a, d)]
            if c == 0
            else [
                (-a + c, -d),
                (a - c, -d),
                (a, -d + c),
                (a, d - c),
                (a - c, d),
                (-a + c, d),
                (-a, d - c),
                (-a, -d + c),
            ]
        )
        return [(x + u, y + v, z) for u, v in points]

    def box(m, x, y, z, l, w, h, c=0):
        solid(m, [ring(x, y, z + e * h / 2, l, w, c) for e in [-1, 1]])

    def rod(m, p, q, r, n=0, end=None):
        a = Vector(p)
        d = Vector(q) - a
        t = d.normalized()
        u = t.orthogonal().normalized()
        v = t.cross(u)
        n = n or (8 if lite else 16 if not high else 24)
        solid(
            m,
            [
                [
                    a
                    + d * j
                    + (u * cos(k * tau / n) + v * sin(k * tau / n))
                    * (end if end and j else r)
                    for k in range(n)
                ]
                for j in range(2)
            ],
        )

    def disk(m, x, y, z, r, h, n=0):
        rod(m, (x, y, z), (x, y, z + h), r, n)

    def stripe(m, a, d, w, h):
        rod(m, a, d, w, 4)

    half = L * 0.5
    B = 1.61 if kind not in ["scout", "low"] else 1.41
    R = (L - 1.53) / (2 * N) * 0.94
    Z = R + 0.105
    for j in range(N + 2):
        x = -half + 0.765 + (j - 0.5) * (L - 1.53) / N
        z = Z if 0 < j <= N else 0.76
        r = R if 0 < j <= N else 0.335
        for s in [-1, 1]:

            def wheel(m, a, d, r, n=0):
                rod(m, (x, s * (B + a), z), (x, s * (B + d), z), r, n)

            wheel(2, -0.27, 0.21, r)
            wheel(0, 0.21, 0.247, r * 0.855)
            wheel(1, 0.247, 0.256, r * 0.66)
            wheel(0, 0.256, 0.295, r * 0.42)
            wheel(4, 0.295, 0.315, r * 0.22, 8)
            if not lite:
                for k in range(8):
                    a = tau * k / 8
                    u = x + cos(a) * r * 0.55
                    v = z + sin(a) * r * 0.55
                    rod(4, (u, s * (B + 0.254), v), (u, s * (B + 0.274), v), 0.026, 6)
        flush("RoadWheel%02d" % j, (x, 0, z))
    top = 1.58 if kind != "low" else 1.39
    solid(
        0,
        [
            ring(-0.08, 0, 0.37, L - 0.94, 2 * B - 0.6, 0.34),
            ring(0, 0, 1.1, L, 2 * B - 0.25, 0.24),
            ring(-0.18, 0, top, L - 0.62, 2 * B - 0.24, 0.17),
        ],
    )
    for s in [-1, 1]:
        # Continuous tread, raised tread pads and pins
        pts = [
            (-half + 0.78, 0.055),
            (half - 0.78, 0.055),
            (half - 0.03, 0.55),
            (half - 0.03, 0.96),
            (half - 0.42, 1.19),
            (-half + 0.42, 1.19),
            (-half + 0.03, 0.96),
            (-half + 0.03, 0.55),
        ]
        for (x, z), (u, v) in zip(pts, pts[1:] + pts[:1]):
            length = math.hypot(u - x, v - z)
            a = (u - x) / length
            d = (v - z) / length

            def pad(m, t, span, width, h, off):
                solid(
                    m,
                    [
                        [
                            (
                                x + a * (t + k * span / 2) - d * (off + e * h / 2),
                                s * B + f * width / 2,
                                z + d * (t + k * span / 2) + a * (off + e * h / 2),
                            )
                            for k, f in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                        ]
                        for e in [-1, 1]
                    ],
                )

            pad(3, length / 2, length, 0.67, 0.095, 0)
            if not lite:
                count = max(1, round(length / 0.174))
                for k in range(count):
                    t = length * (k + 0.5) / count
                    pad(2, t, length / count * 0.72, 0.58, 0.034, -0.055)
                    if high:
                        rod(
                            4,
                            (x + a * t, s * (B + 0.33), z + d * t),
                            (x + a * t, s * (B + 0.36), z + d * t),
                            0.037,
                            6,
                        )
        box(1, 0, s * B, 1.29, L + 0.1, 0.81, 0.16, 0.07)
        depth = [0.54, 0.75, 0.68, 0.86, 0.23, 0.34, 0.62, 0.79, 0.48, 0.57][i]
        for j in range(N):
            x = (j - (N - 1) / 2) * (L - 0.4) / N
            w = (L - 0.4) / N - 0.027
            box(
                0 if j % 3 or i % 2 else 1,
                x,
                s * (B + 0.345),
                1.405 - depth / 2,
                w,
                0.14,
                depth,
                0.046,
            )
            if not lite:
                box(1, x, s * (B + 0.422), 1.35, w * 0.8, 0.028, 0.046)
                for k in [-0.34, 0.34]:
                    rod(
                        4,
                        (x + k * w, s * (B + 0.415), 1.26),
                        (x + k * w, s * (B + 0.445), 1.26),
                        0.025,
                        6,
                    )
            if i in [1, 4, 7, 9]:
                for k in [-0.24, 0.24]:
                    box(
                        1 if j % 3 == 0 else 0,
                        x + k * w,
                        s * (B + 0.46),
                        1.19,
                        w * 0.45,
                        0.12,
                        0.3,
                        0.03,
                    )
        for j in range(3):
            box(0, -half + 0.46 + j * 0.8, s * B, 1.51, 0.766, 0.54, 0.25, 0.05)
            box(1, -half + 0.46 + j * 0.8, s * B, 1.65, 0.77, 0.55, 0.05, 0.04)
        for q in [-1, 1]:
            box(1, q * (half - 0.08), s * B, 1.13, 0.21, 0.73, 0.34, 0.07)
            box(7 if q == 1 else 8, q * (half + 0.03), s * B, 1.19, 0.05, 0.36, 0.12)
            box(2, q * (half - 0.02), s * B, 0.78, 0.055, 0.71, 0.43)
        if not lite:
            for k in range(13):
                box(
                    5, -half + 0.53 + k * 0.092, s * 0.71, top + 0.018, 0.05, 0.88, 0.04
                )
            for k in range(5):
                box(1, half - 0.65 - k * 0.16, s * 0.67, top + 0.022, 0.08, 1.08, 0.044)
            rod(
                4,
                (half - 0.29, s * 0.77, top + 0.08),
                (half - 0.53, s * 1.3, top + 0.08),
                0.035,
                8,
            )
        if i in [4, 5, 6]:
            rod(
                1, (-half - 0.23, s * 0.35, 1.18), (-half - 0.23, s * 1.39, 1.18), 0.279
            )
    disk(3, X, 0, top, 1.1, 0.18)
    flush("Chassis")
    z = top + 0.15
    T = [3.72, 3.25, 4.22, 3.82, 3.08, 2.52, 3.53, 4.33, 3.28, 3.64][i]
    if kind in ["dome", "scout"]:
        solid(
            0,
            [
                [
                    (
                        X + T * 0.5 * f * cos(tau * k / 24),
                        W * 0.5 * f * sin(tau * k / 24),
                        z + H * h,
                    )
                    for k in range(24)
                ]
                for h, f in [(0, 0.89), (0.25, 1), (0.68, 0.86), (1, 0.59)]
            ],
        )
    else:
        cut = [0.61, 0.26, 0.78, 0.71, 0.4, 0.4, 0.36, 0.32, 0.8, 0.46][i]
        taper = [0.67, 0.89, 0.73, 0.47, 0.8, 0.7, 0.74, 0.88, 0.53, 0.86][i]
        solid(
            0,
            [
                ring(X - 0.18, 0, z, T * 0.86, W * 0.8, cut),
                ring(X, 0, z + H * 0.36, T, W, cut),
                ring(X - 0.26, 0, z + H, T * taper, W * taper, cut * 0.6),
            ],
        )
    for s in [-1, 1]:
        if i in [0, 2, 3, 6, 8]:
            solid(
                1 if i in [3, 8] else 0,
                [
                    ring(
                        X + T * 0.26,
                        s * W * 0.311,
                        z + H * 0.18,
                        T * 0.37,
                        W * 0.27,
                        0.16,
                    ),
                    ring(
                        X + T * 0.31,
                        s * W * 0.323,
                        z + H * 0.46,
                        T * 0.52,
                        W * 0.33,
                        0.29,
                    ),
                    ring(
                        X + T * 0.17,
                        s * W * 0.257,
                        z + H * 0.92,
                        T * 0.31,
                        W * 0.25,
                        0.12,
                    ),
                ],
            )
        if i in [1, 4, 7, 9]:
            for j in range(5):
                a = (j - 2) * 0.38
                box(
                    (j + i) % 2,
                    X + a,
                    s * (W * 0.49 - 0.16 * a * a),
                    z + H * 0.49,
                    0.36,
                    0.27,
                    H * 0.55,
                    0.05,
                )
        box(1, X - T * 0.38, s * W * 0.37, z + H * 0.61, T * 0.39, 0.48, 0.5, 0.08)
        for j in range(3):
            box(
                0,
                X - T * 0.52 + j * T * 0.135,
                s * (W * 0.37 + 0.24),
                z + H * 0.61,
                T * 0.119,
                0.095,
                0.42,
                0.03,
            )
        if not lite:
            for h in [0.26, 0.89]:
                rod(
                    4,
                    (X - T * 0.62, s * W * 0.465, z + H * h),
                    (X - T * 0.16, s * W * 0.465, z + H * h),
                    0.024,
                    6,
                )
            for j in range(5):
                x = X - T * 0.62 + j * T * 0.115
                rod(
                    1,
                    (x, s * W * 0.465, z + H * 0.26),
                    (x, s * W * 0.465, z + H * 0.89),
                    0.025,
                    6,
                )
        if s == 1 or i in [1, 6, 7]:
            disk(1, X - 0.84, s * 0.68, z + H, 0.09, 0.13)
            rod(
                3,
                (X - 0.84, s * 0.68, z + H),
                (X - 1.02, s * 0.72, z + H + 1.05 + i % 3 * 0.26),
                0.023,
                7,
                0.009,
            )
        disk(1, X - 0.36, s * 0.49, z + H - 0.025, 0.39, 0.1)
        disk(0, X - 0.36, s * 0.49, z + H + 0.075, 0.325, 0.065)
        if not lite:
            for k in range(8):
                a = k * tau / 8
                disk(
                    4,
                    X - 0.36 + 0.297 * cos(a),
                    s * 0.49 + 0.297 * sin(a),
                    z + H + 0.14,
                    0.021,
                    0.025,
                    6,
                )
            box(1, X - 0.33, s * 0.49, z + H + 0.19, 0.29, 0.046, 0.08)
        if i in [0, 4, 7, 9] and not lite:
            for k in range(4):
                x = X + 0.05 + 0.139 * k
                rod(
                    3,
                    (x, s * W * 0.46, z + 0.54 * H),
                    (x + 0.04, s * W * 0.55, z + 0.8 * H),
                    0.062,
                    8,
                )
    box(1, X + 0.22, -0.54, z + H + 0.18, 0.45, 0.39, 0.41, 0.05)
    box(6, X + 0.451, -0.54, z + H + 0.209, 0.026, 0.29, 0.16)
    if i in [1, 2, 6, 7, 9]:
        disk(1, X - 0.91, 0.12, z + H, 0.19, 0.32)
        box(0, X - 0.91, 0.12, z + H + 0.44, 0.4, 0.49, 0.36, 0.065)
        box(6, X - 0.7, 0.12, z + H + 0.46, 0.02, 0.34, 0.17)
    # Decorative tube and collar bands
    h = z + H * 0.53
    end = [5.99, 5.58, 6.65, 6.2, 5.58, 4.41, 5.18, 6.61, 5.71, 6.06][i]
    box(1, X + T * 0.372, 0, h, 0.74, 0.79, H * 0.67, 0.13)
    a = X + T * 0.41
    for k, f in enumerate([0.16, 0.22, 0.44, 0.54, 0.8, 0.96, 1]):
        x = X + T * 0.41 + (end - X - T * 0.41) * f
        r = [0.237, 0.188, 0.129, 0.174, 0.117, 0.098, 0.129][k] * (
            0.8 if i == 5 else 1.18 if i == 7 else 1
        )
        rod([1, 3, 0, 1, 0, 3, 0][k], (a, 0, h), (x, 0, h), r)
        a = x
    rod(5, (end, 0, h), (end + 0.009, 0, h), 0.086)
    for k in range(3):
        rod(
            10 if i in [3, 5, 8] else 9,
            (end - 0.37 - k * 0.067, 0, h),
            (end - 0.34 - k * 0.067, 0, h),
            0.123,
        )
    flush("Turret", (X, 0, z))
    path = (
        Path("dist")
        / ("models/" + name.lower() if quality == "original" else "variants/" + quality)
        / (name.lower() + ".glb")
    )
    path.parent.mkdir(exist_ok=True, parents=True)
    b.ops.export_scene.gltf(
        filepath=str(path.resolve()),
        export_format="GLB",
        export_apply=True,
        export_animations=False,
    )
    print("READY", path, flush=True)


if __name__ == "__main__":
    for i, spec in enumerate(designs):
        if (
            "--" in sys.argv
            and spec[0].lower() not in sys.argv[sys.argv.index("--") + 1 :]
        ):
            continue
        for q in ["lite", "original", "detail"]:
            build(i, spec, q)
