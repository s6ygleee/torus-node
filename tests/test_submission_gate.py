import json
import sys
import tempfile
import unittest
from pathlib import Path

from scripts import check_submission as cs


def make(tmp, manifest, files=None):
    folder = Path(tmp) / manifest["id"]
    folder.mkdir()
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    for name, text in (files or {}).items():
        (folder / name).write_text(text, encoding="utf-8")
    return folder / "manifest.json"


def computation(value=172.89, tol=0.01):
    return {
        "id": "SUB-2026-001", "kind": "computation", "title": "Recompute V1 bound", "targets": ["PRED-001"],
        "submitter": "example", "license": "CC-BY-4.0", "ai_assistance": "none", "claim": "Bound reproduced",
        "limitations": "Uses the manuscript inputs only",
        "computation": {"command": ["python", "run.py"],
                        "timeout_seconds": 60, "output": "result.json",
                        "expected": [{"name": "m_t_bound", "value": value, "tolerance": tol}]},
    }


RUN = 'import json; json.dump({"m_t_bound": 172.89}, open("result.json", "w"))\n'


class SubmissionGateTests(unittest.TestCase):
    def test_valid_computation_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(cs.run_computation(make(tmp, computation(), {"run.py": RUN})), [])

    def test_wrong_value_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            errors = cs.run_computation(make(tmp, computation(value=171.0), {"run.py": RUN}))
            self.assertTrue(any("m_t_bound" in e for e in errors))

    def test_unknown_target_is_rejected(self):
        m = computation()
        m["targets"] = ["PRED-999"]
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(cs.check_manifest(make(tmp, m))[1])

    def test_missing_ai_disclosure_is_rejected(self):
        m = computation()
        m["ai_assistance"] = " "
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(cs.check_manifest(make(tmp, m))[1])

    def test_lean_needs_pinned_commit(self):
        m = {k: v for k, v in computation().items() if k != "computation"}
        m.update(kind="lean", lean={"repository": "https://github.com/example/repo", "commit": "main",
                                    "build_targets": ["Example"], "declarations": ["Example.thm"]})
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(any("commit" in e for e in cs.check_manifest(make(tmp, m))[1]))

    def test_lean_scan_flags_sorry_and_axioms(self):
        m = {k: v for k, v in computation().items() if k != "computation"}
        m.update(kind="lean", lean={"repository": "https://github.com/example/repo", "commit": "a" * 40,
                                    "build_targets": ["Example"], "declarations": ["Example.thm"]})
        with tempfile.TemporaryDirectory() as tmp:
            path = make(tmp, m)
            src = Path(tmp) / "src"
            src.mkdir()
            (src / "Example.lean").write_text("theorem thm : True := by\n  sorry\n", encoding="utf-8")
            log = Path(tmp) / "axioms.log"
            log.write_text("'Example.thm' depends on axioms: [propext, sorryAx]\n", encoding="utf-8")
            errors = cs.lean_scan(path, src, log)
            self.assertTrue(any("sorry" in e for e in errors))
            self.assertTrue(any("sorryAx" in e for e in errors))


class LeanAxiomReportTests(unittest.TestCase):
    def test_unknown_declaration_error_is_not_mistaken_for_a_report(self):
        m = {k: v for k, v in computation().items() if k != "computation"}
        m.update(kind="lean", lean={"repository": "https://github.com/example/repo", "commit": "c" * 40,
                                    "build_targets": ["Pkg.Mod"], "declarations": ["Pkg.missing"]})
        with tempfile.TemporaryDirectory() as tmp:
            path = make(tmp, m)
            src = Path(tmp) / "src"
            (src / "Pkg").mkdir(parents=True)
            (src / "Pkg" / "Mod.lean").write_text("theorem ok : True := trivial\n", encoding="utf-8")
            log = Path(tmp) / "axioms.log"
            log.write_text("Sub.lean:2:14: error(lean.unknownIdentifier): Unknown constant `Pkg.missing`\n", encoding="utf-8")
            errors = cs.lean_scan(path, src, log)
            self.assertTrue(any("Lean errors" in e for e in errors))
            self.assertTrue(any("no axiom report" in e for e in errors))


class LeanScanCommentTests(unittest.TestCase):
    def test_words_inside_comments_are_not_flagged(self):
        m = {k: v for k, v in computation().items() if k != "computation"}
        m.update(kind="lean", lean={"repository": "https://github.com/example/repo", "commit": "b" * 40,
                                    "build_targets": ["Pkg.Mod"], "declarations": ["Pkg.thm"]})
        with tempfile.TemporaryDirectory() as tmp:
            path = make(tmp, m)
            src = Path(tmp) / "src"
            (src / "lean" / "Pkg").mkdir(parents=True)
            (src / "lean" / "Pkg" / "Mod.lean").write_text(
                "/- This module has no sorry.\naxiom-free by design -/\ntheorem thm : True := trivial -- not sorry\n", encoding="utf-8")
            log = Path(tmp) / "axioms.log"
            log.write_text("'Pkg.thm' does not depend on any axioms\n", encoding="utf-8")
            self.assertEqual(cs.lean_scan(path, src, log), [])


if __name__ == "__main__":
    unittest.main()
