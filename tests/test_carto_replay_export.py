"""Regression checks for CARTO traffic replay export."""
import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from export_carto_replay import export


class CartoReplayExportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.roads = self.root / "roads.geojson"
        self.timeline = self.root / "timeline.json"
        self.output = self.root / "replay.csv"
        self.roads.write_text(json.dumps({"type": "FeatureCollection", "features": [
            {"type": "Feature", "properties": {"edge_id": "a"}},
            {"type": "Feature", "properties": {"edge_id": "b"}}
        ]}), encoding="utf-8")
        self.timeline.write_text(json.dumps({"frames": [
            {"begin": 0, "end": 60, "roads": {"a": {"congestion": "smooth", "speed_kmh": 30}}},
            {"begin": 60, "end": 120, "roads": {"b": {"congestion": "severe", "speed_kmh": 8}}}
        ]}), encoding="utf-8")

    def test_export(self):
        self.assertEqual(export(self.roads, self.timeline, self.output)["observations"], 2)
        with self.output.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual([row["minute"] for row in rows], ["0", "1"])
        self.assertEqual(rows[1]["congestion"], "severe")

    def test_unknown_edge_rejected(self):
        data = json.loads(self.timeline.read_text())
        data["frames"][0]["roads"] = {"missing": {"congestion": "smooth"}}
        self.timeline.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "Unknown road edge"):
            export(self.roads, self.timeline, self.output)

    def test_overlap_rejected(self):
        data = json.loads(self.timeline.read_text())
        data["frames"][1]["begin"] = 50
        self.timeline.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "overlapping"):
            export(self.roads, self.timeline, self.output)


if __name__ == "__main__":
    unittest.main()
