"""Maintain stable numeric registry IDs without modifying asset content."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "sdk/model-identifiers.json"
CATALOG = ROOT / "sdk/catalog.json"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version")
    args = parser.parse_args()
    catalog = json.loads(CATALOG.read_text())
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    assert len(ledger) == len(set(ledger.values()))
    assert all(type(n) is int and n >= 1001 for n in ledger.values())
    next_id = max(ledger.values(), default=1000) + 1
    seen = set()
    for model in catalog["models"]:
        slug = model["id"]
        assert slug not in seen, f"Duplicate slug: {slug}"
        seen.add(slug)
        if slug not in ledger:
            ledger[slug] = next_id
            next_id += 1
        if "numericId" in model:
            assert model["numericId"] == ledger[slug], f"ID changed: {slug}"
        model["numericId"] = ledger[slug]
    if args.version:
        catalog["version"] = args.version
    for path, data in ((LEDGER, ledger), (CATALOG, catalog), (ROOT / "dist/catalog.json", catalog)):
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    index = ROOT / "sdk/index.js"
    current = index.read_text()
    suffix = current.split("\n", 1)[1]
    index.write_text("const catalog = " + json.dumps(catalog, ensure_ascii=False, separators=(",", ":")) + ";\n" + suffix)
    print(f"{len(seen)} models assigned; {len(ledger)} permanent reservations")

if __name__ == "__main__":
    main()
