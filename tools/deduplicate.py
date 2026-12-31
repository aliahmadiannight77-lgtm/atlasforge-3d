"""Remove repeated indexed faces from Blender exports without relocating binary views."""

import json, struct, pathlib

for path in pathlib.Path("dist/variants").glob("*/*.glb"):
    b = bytearray(path.read_bytes())
    n = struct.unpack_from("<I", b, 12)[0]
    g = json.loads(b[20 : 20 + n])
    offset = 28 + n
    changed = False
    for m in g["meshes"]:
        for p in m["primitives"]:
            a = g["accessors"][p["indices"]]
            v = g["bufferViews"][a["bufferView"]]
            size = {5123: "H", 5125: "I", 5121: "B"}[a["componentType"]]
            start = offset + v.get("byteOffset", 0) + a.get("byteOffset", 0)
            tri = list(
                struct.iter_unpack(
                    "<3" + size, b[start : start + struct.calcsize(size) * a["count"]]
                )
            )
            seen = set()
            unique = []
            for face in tri:
                key = tuple(sorted(face))
                if key not in seen:
                    unique.append(face)
                    seen.add(key)
            if len(unique) == len(tri):
                continue
            assert a["type"] == "SCALAR" and "byteStride" not in v
            changed = True
            raw = b"".join(struct.pack("<3" + size, *face) for face in unique)
            b[start : start + len(raw)] = raw
            a["count"] = 3 * len(unique)
            print(path, len(tri) - len(unique), "duplicate faces removed")
    if changed:
        data = json.dumps(g, separators=(",", ":")).encode()
        data += b" " * (-len(data) % 4)
        path.write_bytes(
            struct.pack(
                "<4sIII4s", b"glTF", 2, len(b) - n + len(data), len(data), b"JSON"
            )
            + data
            + b[20 + n :]
        )
