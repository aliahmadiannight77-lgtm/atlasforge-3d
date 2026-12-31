"""Run from repository root with blender -b --python-exit-code 1 -P tools/refine.py"""

import bpy as b, bmesh, numpy as np, json, math, sys
from pathlib import Path
from mathutils import Vector

root = Path.cwd() / "dist"
ids = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []


def surface(fabric=False):
    n = 512
    i, j = np.indices((n, n))
    rng = np.random.default_rng(905)

    def noise(k):
        return rng.normal(0, 1, (n // k, n // k)).repeat(k, 0).repeat(k, 1)

    vals = 224 + 5 * noise(1) + 2 * noise(4) + 2 * noise(16)
    if fabric:
        vals += 9 * np.cos(i * math.pi / 2) * np.cos(j * math.pi / 2) - 6 * np.cos(
            j * 0.098
        )
    else:
        u = i % 256
        v = (j + 128 * (i // 256)) % 512
        vals -= (u < 2) * 64 + (v < 2) * 56 + ((v == 2) | (u == 2)) * (-24)
        for a, c in [(u, v), (v, u)]:
            r = (np.minimum(a, 512 - a) % 32 - 8) ** 2 + (
                np.minimum(c, 256 - c) - 8
            ) ** 2
            vals -= np.where(r < 5, 52, 0)
        for y, x in [(74, 100), (380, 327)]:
            box = np.maximum(abs(i - y) - 32, abs(j - x) - 48)
            vals -= np.where(abs(box) < 1, 46, 0)
            vals += np.where(box < 0, 6, 0)
        for _ in range(450):
            x, y = rng.integers(0, n, 2)
            vals[y : y + 1, x : x + rng.integers(2, 13)] -= rng.uniform(-22, 39)
    pix = np.ones((n, n, 4), "f")
    pix[:, :, :3] = np.clip(vals / 255, 0, 1)[:, :, None]
    im = b.data.images.new(
        "Canvas weave" if fabric else "Paint seams", width=n, height=n
    )
    im.pixels.foreach_set(pix.ravel())
    im.update()
    im.pack()
    return im


def split(o, mask, origin, key):
    # Partition moving parts on complete connected shells, keeping a local pivot.
    mesh = o.data

    bm = bmesh.new()
    bm.from_mesh(mesh)
    chosen = set()
    for f in bm.faces:
        if all(mask(v.co) for v in f.verts):
            chosen.add(f)
    if not chosen:
        bm.free()
        return
    sub = bmesh.ops.split(bm, geom=list(chosen))["geom"]
    verts = {v for f in sub if isinstance(f, bmesh.types.BMFace) for v in f.verts}
    if not verts:
        bm.free()
        return
    bm.verts.index_update()
    idx = {v: k for k, v in enumerate(verts)}
    faces = [
        [idx[v] for v in f.verts] for f in sub if isinstance(f, bmesh.types.BMFace)
    ]
    part = b.data.meshes.new(key)
    part.from_pydata([v.co - Vector(origin) for v in verts], [], faces)
    part.materials.append(mesh.materials[0])
    part.update()
    item = b.data.objects.new(key, part)
    item.location = origin
    b.context.scene.collection.objects.link(item)
    bmesh.ops.delete(bm, geom=list(verts), context="VERTS")
    bm.to_mesh(mesh)
    bm.free()


for entry in json.loads((root / "catalog.json").read_text())["models"]:
    if entry.get("tracked") or entry.get("exhibit") or entry["id"]=="atlas-ocean-gallery":
        continue  # Rebuild with tools/armor.py instead.
    name = entry["id"]
    if ids and name not in ids:
        continue
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.import_scene.gltf(filepath=str(root / entry["file"]))
    scene = b.context.scene
    size = max(max(o.dimensions) for o in scene.objects)
    for o in list(scene.objects):
        if name == "osprey":
            split(
                o,
                lambda v: v.z > 3.814
                and abs(v.x) < 7.39
                and (v.x > -6.85 or v.y < -0.9),
                (0, 0, 4.104),
                "rotorZ",
            )
            split(
                o,
                lambda v: v.x < -6.75 and v.y < -0.35 and v.z > 2.655,
                (-7.893, -0.423, 3.77),
                "tailY",
            )
        if name == "atlas" and o.data.materials[0].name in [
            "Safety",
            "Underframe",
            "Gunmetal",
            "Blue grey",
        ]:
            for y in (-5.976, -3.061, 3.061, 5.976):
                split(
                    o,
                    lambda v: v.x
                    > (
                        2.55
                        if o.data.materials[0].name != "Gunmetal"
                        or abs(v.z - 3.293) < 0.25
                        else 2.7
                    )
                    and v.x < 3.41
                    and abs(v.y - y) < 1.54
                    and abs(v.z - 3.293) < 1.54,
                    (2.799, y, 3.293),
                    "propX",
                )
        if name == "swift":
            split(
                o,
                lambda v: -2.1 < v.x < -1.54 and abs(v.y) < 0.95,
                (-1.94, 0, 1.477),
                "propX",
            )
        if name in ("mule", "forge", "echo", "bastion") and o.data.materials[
            0
        ].name in [
            "Vulcanized",
            "Tread",
            "Recess",
            "Galvanized",
            "Gunmetal",
            "Mud",
            "Underframe",
            "Forest",
            "Lichen",
        ]:
            for x in (
                [2.41, -1.36, -3.03] if name == "mule" else [3.04, 1.375, -1.62, -3.3]
            ):
                split(
                    o,
                    lambda v: (v.x - x) ** 2 + (v.z - 0.68) ** 2 < 0.69**2
                    and 0.75 < abs(v.y) < 1.51
                    and v.z < 1.37
                    and (
                        o.data.materials[0].name in ["Tread", "Vulcanized"]
                        or abs(v.z - 0.68) < 0.45
                    ),
                    (x, 0, 0.68),
                    "wheelY",
                )
    for o in list(scene.objects):
        if not o.data.polygons:
            b.data.objects.remove(o, do_unlink=True)
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=size * 0.000002)
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            e.smooth = e.calc_face_angle(2) < 0.68
        bm.to_mesh(o.data)
        bm.free()
        if len(o.data.polygons) > 60 and o.data.materials[0].name not in [
            "Lettering",
            "Markings",
            "Chalk",
            "Gold smoke",
            "Canopy",
            "Glass",
            "Tinted glazing",
        ]:
            mod = o.modifiers.new("Distant geometry", "DECIMATE")
            mod.ratio = 0.57
            mod.use_collapse_triangulate = True
    # Light version without embedded images
    for mat in b.data.materials:
        if mat.use_nodes:
            for n in list(mat.node_tree.nodes):
                if n.type == "TEX_IMAGE":
                    for l in list(n.outputs[0].links):
                        mat.node_tree.links.remove(l)
                    bs = mat.node_tree.nodes.get("Principled BSDF")
                    if bs:
                        bs.inputs["Base Color"].default_value = (
                            (0.085, 0.09, 0.103, 1)
                            if mat.name == "Worn nonskid"
                            else (0.26, 0.29, 0.32, 1)
                        )

    def save(mode):

        path = root / "variants" / mode / (name + ".glb")
        path.parent.mkdir(parents=True, exist_ok=True)
        b.ops.export_scene.gltf(
            filepath=str(path),
            export_format="GLB",
            export_apply=True,
            export_animations=False,
        )

    save("lite")
    # Reload textured hulls for lossless paint preservation
    if name == "f35-visual":
        # The approved R3 is already the full-detail mesh used by the Sandbox.
        (root / "variants/detail/f35-visual.glb").write_bytes((root / entry["file"]).read_bytes())
        continue
    if name == "atlas-ocean-gallery":
        b.ops.wm.read_factory_settings(use_empty=True)
        b.ops.import_scene.gltf(filepath=str(root / entry["file"]))
        scene = b.context.scene
    maps = {}
    for o in scene.objects:
        o.modifiers.clear()
        mat = o.data.materials[0]
        bs = mat.node_tree.nodes.get("Principled BSDF")
        if not bs:
            continue
        fabric = "canvas" in mat.name.lower()
        if mat.name in [
            "Haze grey",
            "Worn nonskid",
            "Lettering",
            "Markings",
            "Signal",
            "Saffron enamel",
            "Jade",
            "Chalk",
            "Recess",
            "Vulcanized",
            "Tread",
            "Glass",
            "Gold smoke",
            "Canopy",
            "Tinted glazing",
            "Safety",
            "White",
            "Vermilion",
            "Formation",
            "Carbon",
        ]:
            continue
        if max(o.dimensions) < size * 0.035:
            continue
        if not bs.inputs["Base Color"].is_linked:
            if fabric not in maps:
                maps[fabric] = surface(fabric)
            tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
            tex.image = maps[fabric]
            rgb = bs.inputs["Base Color"].default_value[:]
            mix = mat.node_tree.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs[0].default_value = 1
            mix.inputs[6].default_value = [min(1, c * 1.25) for c in rgb[:3]] + [1]
            mat.node_tree.links.new(tex.outputs[0], mix.inputs[7])
            mat.node_tree.links.new(mix.outputs[2], bs.inputs["Base Color"])
        mesh = o.data
        uv = mesh.uv_layers.active or mesh.uv_layers.new()
        scale = (
            12 if name in ["atlas-ocean-gallery", "vector", "haven", "summit"] else 5.5
        ) / size
        for p in mesh.polygons:
            k = max(range(3), key=lambda k: abs(p.normal[k]))
            a, d = [x for x in range(3) if x != k]
            for l in p.loop_indices:
                v = mesh.vertices[mesh.loops[l].vertex_index].co
                uv.data[l].uv = (v[a] * scale + 0.31, v[d] * scale + 0.59)
        if len(mesh.polygons) < 3500 and not o.name.startswith(
            ("wheel", "prop", "rotor", "tail")
        ):
            bevel = o.modifiers.new("Machined edges", "BEVEL")
            bevel.width = size * 0.00055
            bevel.segments = 2
            bevel.limit_method = "ANGLE"
            bevel.angle_limit = 0.74
            bevel.harden_normals = True
            o.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    save("detail")
    print("READY", name, flush=True)
