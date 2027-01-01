"""Verify the five animated vehicle editions embed the unmodified catalog art."""

from pathlib import Path
import hashlib
import json
import struct

root = Path("dist")
items = {m["id"]: m for m in json.loads((root / "catalog.json").read_text())["models"]}
variants = json.loads((root / "variants/index.json").read_text())


def load(key, mode):
    meta = items[key] if mode == "original" else variants[key][mode]
    buf = (root / meta["file"]).read_bytes()
    assert hashlib.sha256(buf).hexdigest() == meta["sha256"]
    n = struct.unpack_from("<I", buf, 12)[0]
    return json.loads(buf[20 : 20 + n]), buf[28 + n :]


vehicles = [m for m in items.values() if m.get("displayModel")]
assert len({m["displayModel"] for m in vehicles}) == 5
for m in vehicles:
    for mode in ("original", "lite", "detail"):
        g, raw = load(m["id"], mode)
        art, data = load(m["displayModel"], mode)
        assert data in raw
        nodes = {n["name"]: n for n in g["nodes"]}
        mesh = g["meshes"][nodes["Comet"]["mesh"]]
        assert len(mesh["primitives"]) == sum(
            len(a["primitives"]) for a in art["meshes"]
        )
        clips = {clip["name"]: clip for clip in g["animations"]}
        for name in ("Launch", "Elevate", "Drive"):
            targets = {
                (g["nodes"][c["target"]["node"]]["name"], c["target"]["path"])
                for c in clips[name]["channels"]
            }
            assert ("Comet", "translation") in targets
            if name != "Drive":
                assert all((k, "rotation") in targets for k in ("Cradle", "Comet"))
            if name == "Launch":
                assert ("Comet", "scale") in targets
print("15 vehicle files passed catalog geometry, hashes and animation checks")
