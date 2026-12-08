import tempfile
from pathlib import Path
import unittest

from cases import CASES
from suite import stage, grade


class FixtureChecks(unittest.TestCase):
    def test_bad_before_good_after(self):
        for case, (prompt, _, checks, reference) in CASES.items():
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp) / "work"
                stage(case, folder)
                self.assertEqual(set(p.name for p in folder.iterdir()), {"app.py", "TASK.txt"})
                self.assertTrue((folder / "TASK.txt").read_text().startswith(prompt))
                filename = folder / "app.py"
                self.assertFalse(grade(case, filename)["passed"])
                filename.write_text(reference)
                answer = grade(case, filename)
                self.assertTrue(answer["passed"])
                self.assertEqual(answer["checks_passed"], len(checks))

    def test_rejects_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileExistsError):
                stage("unique", Path(tmp))


if __name__ == "__main__":
    unittest.main()
