"""Reimport all variant files in Blender and check coordinates and statistics."""

import bpy, math, json, hashlib
from pathlib import Path

root = Path("dist")
variants = json.loads((root / "variants/index.json").read_text())
for m in json.loads((root / "catalog.json").read_text())["models"]:
    assert hashlib.sha256((root / m["file"]).read_bytes()).hexdigest() == m["sha256"]
    for mode, record in variants[m["id"]].items():
        file = root / record["file"]
        assert hashlib.sha256(file.read_bytes()).hexdigest() == record["sha256"]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(file.resolve()))
        meshes = [o.data for o in bpy.context.scene.objects if o.type == "MESH"]
        assert meshes and all(
            math.isfinite(c) for mesh in meshes for v in mesh.vertices for c in v.co
        )
        assert sum(len(mesh.polygons) for mesh in meshes) == record["triangles"]
        if mode == "lite":
            assert record["triangles"] < m["triangles"]
        print("PASS", file)
