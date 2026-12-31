"""Registry and flight deck regressions. Run in the repository root."""

import hashlib
import json
from pathlib import Path
import struct

dist = Path("dist")
source = Path("sdk/catalog.json").read_bytes()
assert source == (dist / "catalog.json").read_bytes()
models = json.loads(source)["models"]
by_id = {m["id"]: m for m in models}
assert len(by_id) == len(models)
assert len({m["category"] for m in models}) == 17
for key, count in [("aircraft", 9), ("display-props", 39)]:
    group = [m for m in models if m.get("exhibit") and m["category"] == key]
    assert len(group) == len(set(m["sha256"] for m in group)) == count
for model in models:
    data = (dist / model["file"]).read_bytes()
    assert hashlib.sha256(data).hexdigest() == model["sha256"]
    assert len(data) == model["sizeBytes"]


def glb(file):
    raw = (dist / file).read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20 : 20 + size]), raw[28 + size :]


jet, binary = glb(by_id["f35-visual"]["file"])
assert (
    by_id["f35-visual"]["sha256"]
    == "6feac595f840a8cbb40d49c41c24acd6eb5f3ed5d36475b384d221d636167e09"
)
key = "atlas-ocean-gallery"
variants = json.loads((dist / "variants/index.json").read_bytes())[key]
for model in [by_id[key], *variants.values()]:
    ship, payload = glb(model["file"])
    assert payload.endswith(binary)
    deck = ship["nodes"]
    assert len([n for n in deck if n["name"].startswith("Screw")]) == 4
    indices = []
    for i in range(1, 7):
        group = [n for n in deck if n["name"].startswith(f"Kestrel_{i}_")]
        assert len(group) == len(jet["nodes"])
        indices.append([n["mesh"] for n in group])
    assert all(ids == indices[0] for ids in indices)
    assert model["triangles"] < 250000
print(
    f"{len(models)} original hashes, 48 new exhibits and all 3 carrier variants passed"
)
