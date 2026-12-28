"""Export the locality source records as CSV and GeoJSON (no dependencies)."""

import argparse
import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def write_exports(localities, fields, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "localities.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for locality in localities:
            writer.writerow({
                key: json.dumps(value, ensure_ascii=False) if isinstance(value, list) else value
                for key, value in locality.items()
            })

    features = []
    for locality in localities:
        geometry = None
        if locality.get("lon") is not None and locality.get("lat") is not None:
            geometry = {"type": "Point", "coordinates": [locality["lon"], locality["lat"]]}
        features.append({
            "type": "Feature",
            "geometry": geometry,
            "properties": locality,
        })
    collection = {"type": "FeatureCollection", "features": features}
    (output_dir / "localities.geojson").write_text(
        json.dumps(collection, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    source = ROOT / "data"
    schema = json.loads((source / "schema/locality.schema.json").read_text(encoding="utf-8"))
    localities = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted((source / "localities").glob("*.json"))
    ]
    write_exports(localities, list(schema["properties"]), args.output_dir)


if __name__ == "__main__":
    main()
