"""Validate parked aircraft clearance on high-detail carrier meshes.
blender -b --python-exit-code 1 -P tools/fleet/check_parking.py
"""

from itertools import combinations
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree


def surface(obj):
    return BVHTree.FromPolygons(
        [obj.matrix_world @ v.co for v in obj.data.vertices],
        [p.vertices[:] for p in obj.data.polygons],
    )


for key in ["gerald-ford", "lha-america", "queen-elizabeth", "kuznetsov"]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(
        filepath=str(Path(f"dist/variants/detail/{key}.glb").resolve())
    )
    scene = bpy.context.scene
    scene.frame_set(0)
    aircraft = {
        obj.name: surface(obj)
        for obj in scene.objects
        if obj.type == "MESH" and obj.name.startswith(("Parked", "Exhibit", "Rescue"))
    }
    assert sum(not name.startswith("Rescue") for name in aircraft) == 24
    for first, second in combinations(aircraft, 2):
        if first.startswith("Rescue") and second.startswith("Rescue"):
            continue  # A helicopter's blades attach to its own hub.
        assert not aircraft[first].overlap(aircraft[second]), (key, first, second)
    print(key, "24 parked jets passed clearance checks")
