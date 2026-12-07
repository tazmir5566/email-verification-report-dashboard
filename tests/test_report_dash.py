import json
import re
import tempfile
import unittest
from pathlib import Path

from report_dash.__main__ import build, main
from report_dash.html import render
from report_dash.merge import merge, metrics
from report_dash.normalize import PROVIDERS, detect_provider, read_report

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "data/provider_a_report.csv"
B = ROOT / "data/provider_b_report.csv"


class Normalize(unittest.TestCase):
    def test_detect(self):
        self.assertEqual(detect_provider(["email", "status", "reason"]), "provider_a")
        self.assertEqual(detect_provider(["address", "result"]), "provider_b")
        self.assertIsNone(detect_provider(["x", "y"]))

    def test_all_labels_map_to_four_classes(self):
        for spec in PROVIDERS.values():
            self.assertEqual(set(spec["map"].values()), {"valid", "invalid", "catch_all", "unknown"})

    def test_read_a(self):
        prov, rows, rej = read_report(A)
        self.assertEqual(prov, "provider_a")
        self.assertEqual(len(rows), 8)  # 9 lines minus 'not-an-email'
        self.assertEqual([r["value"] for r in rej], ["not-an-email"])
        self.assertEqual(rej[0]["line"], 9)  # header is line 1
        by = {r["email"]: r for r in rows}
        self.assertIn("priya.rao@northwind-demo.example", by)  # lower-cased
        pending = by["tess.holm@quietmeadow.example"]
        self.assertEqual(pending["status"], "unknown")
        self.assertIn("unmapped label 'pending'", pending["reason"])

    def test_unknown_format(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("a,b\n1,2\n")
        with self.assertRaises(ValueError):
            read_report(f.name)


class Merge(unittest.TestCase):
    def setUp(self):
        rows = read_report(A)[1] + read_report(B)[1]
        self.records, self.dup = merge(rows)
        self.by = {r["email"]: r for r in self.records}

    def test_dedupe_counts(self):
        self.assertEqual(len(self.records), 10)
        self.assertEqual(self.dup, 5)  # 15 rows - 10 unique

    def test_conflict_takes_most_conservative(self):
        r = self.by["omar.said@brightcart.example"]  # A says valid, B says invalid
        self.assertEqual((r["status"], r["conflict"]), ("invalid", True))
        self.assertEqual(r["providers"], ["provider_a", "provider_b"])

    def test_agreement_is_not_conflict(self):
        r = self.by["lee.park@harborworks.example"]
        self.assertEqual((r["status"], r["conflict"]), ("invalid", False))
        r = self.by["mia.chen@harborworks.example"]
        self.assertEqual((r["status"], r["conflict"]), ("valid", False))

    def test_catch_all_beats_valid_unknown_beats_catch_all(self):
        rows = [{"email": "x@y.example", "provider": "p", "status": "valid", "label": "", "reason": ""},
                {"email": "x@y.example", "provider": "q", "status": "catch_all", "label": "", "reason": ""}]
        self.assertEqual(merge(rows)[0][0]["status"], "catch_all")
        rows[1]["status"] = "unknown"
        self.assertEqual(merge(rows)[0][0]["status"], "unknown")

    def test_metrics(self):
        m = metrics(self.records, self.dup, [1])
        self.assertEqual(sum(m["counts"].values()), m["unique_emails"])
        self.assertAlmostEqual(sum(m["percent"].values()), 100, delta=0.2)
        self.assertEqual(m["conflicts"], 1)  # only omar: valid in one report, invalid in the other
        self.assertEqual(m["counts"], {"valid": 4, "invalid": 2, "catch_all": 1, "unknown": 3})
        self.assertEqual(m["rejected_rows"], 1)

    def test_empty(self):
        m = metrics([], 0, [])
        self.assertEqual(m["percent"]["valid"], 0.0)


class Html(unittest.TestCase):
    def setUp(self):
        self.records, self.m, self.rej, self.src = build([A, B])
        self.page = render(self.records, self.m, self.rej, self.src)

    def test_disclaimer_and_no_verified_claim(self):
        self.assertIn("Nothing was verified here", self.page)
        self.assertIn("makes no deliverability claim", self.page)
        self.assertNotRegex(self.page.lower(), r"\bverified (deliverable|inbox)")

    def test_self_contained_and_no_network(self):
        self.assertNotRegex(self.page, r"(src|href)=[\"']https?://")
        self.assertNotIn("fetch(", self.page)
        self.assertNotIn("XMLHttpRequest", self.page)

    def test_embedded_data_round_trips(self):
        raw = re.search(r'<script type="application/json" id="data">(.*?)</script>', self.page, re.S).group(1)
        self.assertEqual(json.loads(raw)["records"], self.records)

    def test_script_breakout_escaped(self):
        recs = [{"email": "a@b.example", "status": "valid", "conflict": False, "providers": ["p"], "reasons": ["</script><b>"]}]
        page = render(recs, metrics(recs, 0, []), [], ["s"])
        self.assertNotIn("</script><b>", page)

    def test_source_names_escaped(self):
        page = render([], metrics([], 0, []), [], ["<img src=x>"])
        self.assertNotIn("<img src=x>", page)

    def test_only_synthetic_domains(self):
        for r in self.records:
            self.assertTrue(r["email"].endswith(".example"), r["email"])


class Cli(unittest.TestCase):
    def test_build(self):
        with tempfile.TemporaryDirectory() as t:
            out = Path(t) / "d" / "x.html"
            self.assertEqual(main(["build", "--out", str(out), "--json", str(Path(t) / "m.json"), str(A), str(B)]), 0)
            self.assertTrue(out.read_text().startswith("<!doctype html>"))
            self.assertEqual(json.loads((Path(t) / "m.json").read_text())["unique_emails"], 10)

    def test_bad_input(self):
        self.assertEqual(main(["build", "--out", "/tmp/never.html", "/nonexistent.csv"]), 2)


if __name__ == "__main__":
    unittest.main()
