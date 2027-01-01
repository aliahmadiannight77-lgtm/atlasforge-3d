"""Blender geometry check for the hull, rudders and moving propeller blades."""

from mathutils.bvhtree import BVHTree
import numpy as np
import json, struct, sys
from pathlib import Path


def inspect(raw, key):
    n = struct.unpack_from("<I", raw, 12)[0]
    g = json.loads(raw[20 : 20 + n])

    def stream(idx):
        a = g["accessors"][idx]
        v = g["bufferViews"][a["bufferView"]]
        return np.frombuffer(
            raw,
            offset=28 + n + v.get("byteOffset", 0) + a.get("byteOffset", 0),
            count=a["count"] * (3 if a["type"] == "VEC3" else 1),
            dtype={5126: "f4", 5125: "u4", 5123: "u2", 5121: "u1"}[a["componentType"]],
        )

    def geometry(obj):
        for p in g["meshes"][obj["mesh"]]["primitives"]:
            v = stream(p["attributes"]["POSITION"]).reshape(-1, 3) * obj.get(
                "scale", [1, 1, 1]
            )
            if "rotation" in obj:
                _, q, _, w = obj["rotation"]
                c, s = 1 - 2 * q * q, 2 * q * w
                v = v @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
            yield v[stream(p["indices"]).reshape(-1, 3)]

    def tree(verts):
        return BVHTree.FromPolygons(
            verts.reshape(-1, 3),
            np.arange(verts.shape[0] * 3).reshape(-1, 3),
            all_triangles=True,
        )

    rotors = [o for o in g["nodes"] if o["name"].startswith("Screw")]
    if not rotors:
        return ["no independent screw"]
    stationary = []
    for o in g["nodes"]:
        if o in rotors or o["name"].startswith(("Kestrel", "Parked", "Rescue")):
            continue
        for geom in geometry(o):
            stationary.append(geom + o.get("translation", [0, 0, 0]))
    static = np.concatenate(stationary)
    results = []
    for o in rotors:
        p = np.concatenate(list(geometry(o)))
        origin = np.array(o["translation"])
        radii = np.linalg.norm(p[:, :, :2], axis=2)
        r = radii.max()
        p = p[radii.max(axis=1) > r * 0.35]
        # Keep root bearings and shaft connections out of the blade sweep.
        bound = static - origin
        nearby = bound[
            (
                (bound.min(axis=1) < [r, r, r * 0.5])
                & (bound.max(axis=1) > [-r, -r, -r * 0.5])
            ).all(axis=1)
        ]
        hull = tree(nearby) if len(nearby) else None
        hits = []
        for theta in np.linspace(0, 2 * np.pi, 15, endpoint=False):
            c, s = np.cos(theta), np.sin(theta)
            blade = tree(p @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]))
            hits.append(len(hull.overlap(blade)) if hull else 0)
        results.append(max(hits))
    return results


if __name__ == "__main__":
    failed = []
    for m in json.load(open("dist/catalog.json"))["models"]:
        key = m["id"]
        if not m.get("fleet") and key not in ["reef", "abyss"]:
            continue
        paths = [f"variants/detail/{key}.glb"]
        if "--all-levels" in sys.argv:
            paths.extend([m["file"], f"variants/lite/{key}.glb"])
        for path in paths:
            results = inspect(Path("dist", path).read_bytes(), key)
            print(path, results, flush=True)
            if any(results):
                failed.append(path)
    assert not failed, failed
