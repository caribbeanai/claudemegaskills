import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
SOURCE = """def LongSharedDefinition : Prop := True

theorem alpha : LongSharedDefinition :=
  -- Separate the assignment and proof with whitespace and a comment.
  by
    exact True.intro

theorem beta : LongSharedDefinition :=
  sorry
"""
HELPERS = """namespace A
theorem helper : True := by trivial
end A

namespace B
theorem helper : True := by trivial
end B
"""


class LucidRegressions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / "lean"
        self.repo.mkdir()
        (self.repo / "Main.lean").write_text(SOURCE, encoding="utf-8")
        (self.repo / "Helpers.lean").write_text(HELPERS, encoding="utf-8")
        config = {
            "challenge_module": "Main",
            "solution_module": "Main",
            "theorem_names": ["alpha", "beta"],
        }
        (self.repo / "comparator.json").write_text(json.dumps(config), encoding="utf-8")
        self.extract = self.root / "out"
        subprocess.run(
            [sys.executable, str(SCRIPTS / "lucid_extract.py"), str(self.repo),
             "--comparator", "comparator.json", "--out", str(self.extract)],
            capture_output=True, text=True, check=True,
        )

    def check_explanation(self, text):
        explanation = self.root / "explanation.md"
        explanation.write_text(text, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "lucid_check.py"), "--extract",
             str(self.extract), "--repo", str(self.repo), "--strict", str(explanation)],
            capture_output=True, text=True, check=False,
        )
        report = json.loads((self.extract / "check.json").read_text(encoding="utf-8"))
        return result, report

    def test_multiline_proofs_are_excluded_from_surface_and_cards(self):
        surface = json.loads((self.extract / "surface.json").read_text(encoding="utf-8"))
        self.assertEqual(
            [entry["statement"] for entry in surface["statements"]],
            ["theorem alpha : LongSharedDefinition", "theorem beta : LongSharedDefinition"],
        )
        self.assertNotIn("exact True.intro", (self.extract / "cards.md").read_text(encoding="utf-8"))

    def test_shared_definition_does_not_cover_two_theorems(self):
        result, report = self.check_explanation("[L] See `LongSharedDefinition`.\n")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(report["coverage_by_statement"], {"alpha": "not covered", "beta": "not covered"})

    def test_strict_rejects_ambiguous_suffix_but_accepts_qualified_names(self):
        for citation, expected, status in (
            ("helper", 1, "ambiguous declaration"),
            ("A.helper", 0, "declaration"),
            ("B.helper", 0, "declaration"),
        ):
            with self.subTest(citation=citation):
                result, report = self.check_explanation(f"[L] See `alpha`, `beta` and `{citation}`.\n")
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                self.assertEqual(report["cited_names"][citation], status)


if __name__ == "__main__":
    unittest.main()
