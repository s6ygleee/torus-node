import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import track_citations as tc  # noqa: E402


def rec(doi, title, cls="text", server="Zenodo", concept=None, date="2026-12-01"):
    return {"doi": doi, "title": title, "cls": cls, "server": server, "concept": concept,
            "date": date, "registry": 0, "registry_citing": []}


class CitationTrackerTests(unittest.TestCase):
    def test_title_markup_is_removed(self):
        raw = 'Model: &lt;span class="math-tex"&gt;\( S_4 \) Algebra (v1.2.0)'
        self.assertEqual(tc.clean(raw), "Model: S4 Algebra")

    def test_versions_and_servers_merge(self):
        works = tc.group([
            rec("10.5281/zenodo.2", "A Model: long subtitle", concept="10.5281/zenodo.1"),
            rec("10.5281/zenodo.3", "A model", concept="10.5281/zenodo.1"),
            rec("10.20944/x.v1", "A Model: other subtitle", server="Preprints.org"),
            rec("10.5281/zenodo.9", "A Model: code", cls="software"),
        ])
        self.assertEqual(sorted(len(w["records"]) for w in works), [1, 3])

    def test_snapshot_shape(self):
        path = ROOT / "data/public/citations.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["orcid"], tc.ORCID)
        for w in data["works"]:
            self.assertEqual(w["citations"], len(w["citing"]))
            self.assertTrue(all(not c["self"] for c in w["citing"]))
            self.assertTrue(w["records"])


if __name__ == "__main__":
    unittest.main()
