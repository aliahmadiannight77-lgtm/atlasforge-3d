"""Registry and flight deck regressions. Run in the repository root."""

import hashlib, math, ast
import json
from pathlib import Path
import struct

dist = Path("dist")
source = Path("sdk/catalog.json").read_bytes()
assert source == (dist / "catalog.json").read_bytes()
models = json.loads(source)["models"]
by_id = {m["id"]: m for m in models}
assert len(by_id) == len(models)
assert {m["category"] for m in models} == {c["id"] for c in json.loads(source)["categories"]}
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
parking = next(
    ast.literal_eval(node.value)
    for node in ast.parse(Path("tools/flightdeck.py").read_text()).body
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "parking"
)
assert len(set(parking)) == len(parking) == 24
assert sum(x > 0 for x, y, angle in parking) == 16
for model in [by_id[key], *variants.values()]:
    ship, payload = glb(model["file"])
    assert binary in payload  # animation tracks follow the aircraft data
    deck = ship["nodes"]
    assert len([n for n in deck if n["name"].startswith("Screw")]) == 4
    indices = []
    assert len([n for n in deck if n["name"].startswith("Kestrel_")]) == 24 * len(
        jet["nodes"]
    )
    for i, (x, y, heading) in enumerate(parking, 1):
        group = [n for n in deck if n["name"].startswith(f"Kestrel_{i}_")]
        assert len(group) == len(jet["nodes"])
        for part in group:
            assert part["translation"] == [1.6 * x, 1.6 * 10.639, -1.6 * y]
            assert part["scale"] == [1.6 * 0.78] * 3
            assert math.isclose(
                math.degrees(2 * math.atan2(part["rotation"][1], part["rotation"][3])),
                heading,
            )
        indices.append([n["mesh"] for n in group])
    assert all(ids == indices[0] for ids in indices)
    assert 24 * by_id["f35-visual"]["triangles"] < model["triangles"] < 800000
print(
    f"{len(models)} original hashes, 48 new exhibits and all 3 carrier variants passed"
)
