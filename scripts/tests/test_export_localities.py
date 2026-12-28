import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.export_localities import write_exports


ROOT = Path(__file__).resolve().parents[2]


class ExportLocalitiesTests(unittest.TestCase):
    def test_csv_quotes_unicode_and_missing_coordinates(self):
        records = [
            {
                "id": "synthetic",
                "name_en": 'Town, "Upper"\nNorth',
                "name_ar": "بلدة",
                "alt_names": ["A, B", "بلدة"],
                "lat": 33.9,
                "lon": 35.5,
            },
            {"id": "no-point", "name_en": "Unknown", "name_ar": None},
        ]
        fields = ["id", "name_en", "name_ar", "alt_names", "lat", "lon"]
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            write_exports(records, fields, output)
            with (output / "localities.csv").open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(rows[0]["name_en"], records[0]["name_en"])
            self.assertEqual(rows[0]["name_ar"], records[0]["name_ar"])
            self.assertEqual(json.loads(rows[0]["alt_names"]), records[0]["alt_names"])
            self.assertEqual(rows[1]["lat"], "")
            self.assertEqual(rows[1]["name_ar"], "")
            collection = json.loads((output / "localities.geojson").read_text(encoding="utf-8"))
            self.assertEqual(collection["type"], "FeatureCollection")
            self.assertEqual(collection["features"][0]["geometry"],
                             {"type": "Point", "coordinates": [35.5, 33.9]})
            self.assertIsNone(collection["features"][1]["geometry"])
            self.assertEqual([item["properties"] for item in collection["features"]], records)

    def test_command_exports_every_source_record(self):
        paths = sorted((ROOT / "data/localities").glob("*.json"))
        records = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
        schema = json.loads((ROOT / "data/schema/locality.schema.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "exports"
            subprocess.run([sys.executable, str(ROOT / "scripts/export_localities.py"),
                            "--output-dir", str(output)], check=True, cwd=directory)
            with (output / "localities.csv").open(encoding="utf-8", newline="") as stream:
                reader = csv.DictReader(stream)
                self.assertEqual(reader.fieldnames, list(schema["properties"]))
                rows = list(reader)
            self.assertEqual([row["id"] for row in rows], [record["id"] for record in records])
            features = json.loads((output / "localities.geojson").read_text(encoding="utf-8"))["features"]
            self.assertEqual([feature["properties"] for feature in features], records)
            for row, record, feature in zip(rows, records, features):
                for field in schema["properties"]:
                    value = record.get(field)
                    expected = (json.dumps(value, ensure_ascii=False) if isinstance(value, list)
                                else "" if value is None else str(value))
                    self.assertEqual(row[field], expected)
                geometry = ({"type": "Point", "coordinates": [record["lon"], record["lat"]]}
                            if "lat" in record and "lon" in record else None)
                self.assertEqual(feature["geometry"], geometry)
