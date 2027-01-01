"""Check category integrity, every variant and the subset of glTF used for ship clips."""

import json, struct, hashlib
from pathlib import Path
from ships import specs
from frigates import studies

root = Path("dist")
catalog = json.loads((root / "catalog.json").read_text())
variants = json.loads((root / "variants/index.json").read_text())
models = {m["id"]: m for m in catalog["models"] if m.get("fleet")}
assert len(studies) == 6
assert len(models) == 22
frigates = [
    (key, name, "frigates", width, num, "Missile")
    for key, name, width, num, _ in studies
]
for key, _, category, _, _, action in (
    specs
    + frigates
    + [
        ("reef", "", "patrol-vessels", 0, "", None),
        ("abyss", "", "submarines", 0, "", None),
        ("atlas-ocean-gallery", "", "naval", 0, "", "Jet"),
    ]
):
    m = models[key]
    assert m["category"] == category
    for f in [m, *variants[key].values()]:
        raw = (root / f["file"]).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == f["sha256"]
        magic, ver, total, n = struct.unpack_from("<4sIII", raw)
        assert magic == b"glTF" and ver == 2 and total == len(raw) == f["sizeBytes"]
        g = json.loads(raw[20 : 20 + n])
        aircraft = {
            "gerald-ford": "f35-visual",
            "lha-america": "f35-visual",
            "queen-elizabeth": "f35-visual",
            "kuznetsov": "mig29",
            "bagheri": "swift",
            "makran": "osprey",
        }.get(key)
        if category == "naval" and aircraft:
            jets = [
                node
                for node in g["nodes"]
                if node["name"].startswith("Parked") or node["name"] == "Exhibit"
            ]
            assert len(jets) == 24 and len({node["mesh"] for node in jets}) == 2
            assert sum(node["translation"][0] > 0 for node in jets) == 16
            other = {"kuznetsov": "su27", "queen-elizabeth": "rafale"}.get(key, "fa18")
            path = (
                f"variants/lite/{other}.glb"
                if f["file"].startswith("variants/lite/")
                else f"models/{other}/{other}.glb"
            )
            src = (root / path).read_bytes()
            assert src[28 + struct.unpack_from("<I", src, 12)[0] :] in raw[28 + n :]
            if key == "lha-america":
                assert any(node["name"] == "RescueRotor" for node in g["nodes"])
        if aircraft:
            quality = "lite" if f["file"].startswith("variants/lite/") else "detail"
            file = (
                "models/f35-visual/Kestrel-R3.glb"
                if aircraft == "f35-visual" and quality == "detail"
                else f"variants/{quality}/{aircraft}.glb"
            )
            source = (root / file).read_bytes()
            size = struct.unpack_from("<I", source, 12)[0]
            assert source[28 + size :] in raw[28 + n :]
            assert any(mesh["name"] == aircraft + "_Body" for mesh in g["meshes"])
        clips = {a["name"]: a for a in g["animations"]}
        assert set(clips) == {"Underway", "Propellers"} | (
            {action} if action else set()
        ) | ({"Radar"} if any(n["name"] == "Scanner" for n in g["nodes"]) else set())
        if category == "naval":
            names = {node["name"] for node in g["nodes"]}
            assert {"Stern fittings", "Runway lights", "FlightGear"} <= names
            assert len([n for n in names if n.startswith("Screw")]) == (
                2 if key in ("queen-elizabeth", "lha-america") else 4
            )
            assert {"Ice", "Amber", "Red", "Green"} <= {
                m["name"] for m in g["materials"] if m.get("emissiveFactor")
            }

            def frames_for(sampler, size):
                acc = g["accessors"][sampler["output"]]
                view = g["bufferViews"][acc["bufferView"]]
                start = 28 + n + view["byteOffset"]
                return list(
                    struct.iter_unpack(
                        "<" + "f" * size, raw[start : start + view["byteLength"]]
                    )
                )

            samplers = clips["Jet"]["samplers"]
            jet = frames_for(samplers[0], 3)
            angles = frames_for(samplers[1], 4)
            assert len(jet) == len(angles) == 283
            assert all(abs(sum(c * c for c in q) - 1) < 1e-5 for q in angles)
            assert all(a[2] >= b[2] for a, b in zip(jet, jet[1:]))
            assert jet[-1][1] - jet[0][1] > 14
            assert max(abs(a[0] - b[0]) for a, b in zip(jet, jet[1:])) < 0.9
            assert all(
                sum(x * y for x, y in zip(a, b)) > 0.998
                for a, b in zip(angles, angles[1:])
            )
            assert frames_for(samplers[-1], 3)[-1][1] < 0.02
            route = json.loads((root / "assets/flight-paths.json").read_text())[key]
            assert len(route) == len(jet[::3])
            assert all(
                abs(u - v) < 0.001
                for a, b in zip(route, jet[::3])
                for u, v in zip(a, b)
            )
        screws = {
            i for i, node in enumerate(g["nodes"]) if node["name"].startswith("Screw")
        }
        assert screws
        for title, clip in clips.items():
            if title in ("Propellers", "Underway"):
                rotating = {
                    ch["target"]["node"]
                    for ch in clip["channels"]
                    if ch["target"]["path"] == "rotation"
                }
                assert screws <= rotating, key
            targets = set()
            for c in clip["channels"]:
                node = c["target"]["node"]
                path = c["target"]["path"]
                name = g["nodes"][node]["name"]
                targets.add(node)
                if title == "Propellers":
                    assert name.startswith("Screw") and path == "rotation"
                if title == "Radar":
                    assert name == "Scanner"
                if title == action:
                    assert name in (
                        "Exhibit",
                        "FlightGear",
                        "Rotor",
                        "Tail",
                        "Fan",
                    ) or name.startswith("Kestrel_9_")
                sampler = clip["samplers"][c["sampler"]]
                accessor = g["accessors"][sampler["output"]]
                view = g["bufferViews"][accessor["bufferView"]]
                step = 16 if path == "rotation" else 12
                frames = raw[
                    28
                    + n
                    + view["byteOffset"] : 28
                    + n
                    + view["byteOffset"]
                    + view["byteLength"]
                ]
                assert (
                    len({frames[i : i + step] for i in range(0, len(frames), step)}) > 1
                )
            if title == "Underway":
                assert len(targets) == len(g["nodes"])
            assert targets
print("22 vessels, 66 GLBs, category, hash, animation targets and keyframes passed")
