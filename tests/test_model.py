import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from data import ROOT, db_for, load


class ModelTests(unittest.TestCase):
    def test_quality(self):
        with db_for(load()) as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM Rejets").fetchone()[0], 0)
            self.assertEqual(c.execute("SELECT COUNT(*) FROM Production").fetchone()[0], 192)
            self.assertEqual(c.execute("SELECT COUNT(*) FROM Indicateurs").fetchone()[0], 16)

    def test_exceptions(self):
        data = load()
        data["Production"][1]["Conformes"] = 999
        data["Production"][2]["Recyclee"] = 999999
        data["Production"][-1] = data["Production"][0]
        with db_for(data) as c:
            self.assertEqual(
                {r[0] for r in c.execute("SELECT Motif FROM Rejets")},
                {"Doublon", "Couple manquant", "Checklist", "Matière"},
            )

    def test_valmont(self):
        with db_for(load()) as c:
            r = c.execute("""SELECT SUM(Tonnes),SUM(KWh),SUM(CibleKWh),SUM(Prevus),SUM(Realises),SUM(Conformes),
            SUM(GainsValides),SUM(GainsAttendus),ROUND(100.0*SUM(Recyclee)/SUM(Matiere),1)
            FROM Production WHERE Code='FR02' AND Mois>='2026-07'""").fetchone()
            self.assertEqual(
                tuple(r), (26137, 40905013, 35284950, 420, 411, 354, 61747, 68400, 43.4)
            )
            self.assertEqual(round(100 * (r[1] / r[2] - 1), 1), 15.9)

    def test_network(self):
        with db_for(load()) as c:
            r = c.execute(
                "SELECT SUM(VolumeT),SUM(GainsEUR),SUM(ObjectifEUR),SUM(Ecart>0) FROM Indicateurs WHERE Campagne='2025-26'"
            ).fetchone()
            self.assertEqual(tuple(r), (377950, 795450, 898600, 1))

    def test_report_references(self):
        base = ROOT / "PowerBI"
        model = json.loads(
            (base / "PlantScope.SemanticModel/model.bim").read_text(encoding="utf-8")
        )["model"]
        self.assertEqual(len(model["relationships"]), 2)
        keys = {
            (t["name"], n["name"], kind)
            for t in model["tables"]
            for field, kind in [("columns", "Column"), ("measures", "Measure")]
            for n in t.get(field, [])
        }
        self.assertEqual(sum(kind == "Measure" for _, _, kind in keys), 21)
        pages = list(base.rglob("page.json"))
        self.assertEqual(len(pages), 5)
        for page in pages:
            visuals = list(page.parent.rglob("visual.json"))
            self.assertEqual(len(visuals), 10)
            for path in visuals:
                visual = json.loads(path.read_text(encoding="utf-8"))
                coords = visual["position"]
                self.assertLessEqual(coords["x"] + coords["width"], 1400)
                self.assertLessEqual(coords["y"] + coords["height"], 800)
                for role in visual["visual"]["query"]["queryState"].values():
                    for p in role["projections"]:
                        for kind, x in p["field"].items():
                            self.assertIn(
                                (x["Expression"]["SourceRef"]["Entity"], x["Property"], kind), keys
                            )
