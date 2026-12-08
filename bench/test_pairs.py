import unittest

from cases import CASES
from pairs import HARNESS, summarize


def rows():
    return [dict(case=c, repeat=1, harness=h, passed=True, actual_model="instance",
                 provider="test", reasoning_mode="off", budget="max-10",
                 runner="fixture", revision=h+"-123", model_requests=2,
                 wall_seconds=10, approval_seconds=1, input_tokens=100, output_tokens=20)
            for c in CASES for h in HARNESS]


class PairedResultChecks(unittest.TestCase):
    def test_completed_pairs(self):
        r = rows()
        r[0]["passed"] = False
        out = summarize(r, 1)
        self.assertEqual(out["common_success_pairs"], 3)
        self.assertEqual(out["freehand_only_passed"], 1)
        self.assertEqual(out["arms"]["freeass"]["tokens_per_accepted_fix_including_failures"], 160)
        self.assertEqual(out["arms"]["freehand"]["median_active_seconds_both_passed"], 9)

    def test_incomplete_or_unmatched(self):
        r = rows()
        with self.assertRaisesRegex(ValueError, "incomplete"):
            summarize(r[:-1], 1)
        r[0]["actual_model"] = "different-instance"
        with self.assertRaisesRegex(ValueError, "matched configuration"):
            summarize(r, 1)


if __name__ == "__main__":
    unittest.main()
