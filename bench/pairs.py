"""Validate completed paired benchmark rows; emit honest aggregate JSON."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
from statistics import median

from cases import CASES

HARNESS = ("freeass", "freehand")
COUNTS = ("input_tokens", "output_tokens", "model_requests")
TIMINGS = ("wall_seconds", "approval_seconds")
SHARED = ("actual_model", "provider", "reasoning_mode", "budget", "runner")


def summarize(rows, repeats):
    index = {}
    conditions = set()
    for row in rows:
        try:
            case, rep, harness = (row[k] for k in ("case", "repeat", "harness"))
            if case not in CASES or type(rep) is not int or rep not in range(1, repeats + 1):
                raise ValueError(f"unknown case/repeat: {case}, {rep}")
            if harness not in HARNESS:
                raise ValueError("unrecognized harness")
            if type(row["passed"]) is not bool:
                raise ValueError("passed must be the independent grader's boolean")
            if not isinstance(row["revision"], str) or not row["revision"].strip():
                raise ValueError("missing harness revision")
            condition = tuple(row[k] for k in SHARED)
            if not all(isinstance(v, str) and v.strip() for v in condition):
                raise ValueError("missing matched-run metadata")
            conditions.add(condition)
            if any(type(row[k]) is not int or row[k] < 0 for k in COUNTS):
                raise ValueError("token/request usage missing or invalid")
            if any(type(row[k]) not in (int, float) or not math.isfinite(row[k]) or row[k] < 0 for k in TIMINGS):
                raise ValueError("invalid timing")
            if row["wall_seconds"] <= 0 or row["approval_seconds"] > row["wall_seconds"]:
                raise ValueError("invalid elapsed and approval timings")
            if row["passed"] and row["model_requests"] < 1:
                raise ValueError("passing result must come from a live request")
        except KeyError as e:
            raise ValueError(f"missing field {e.args[0]}") from e
        key = case, rep, harness
        if key in index:
            raise ValueError(f"duplicate result {key}")
        index[key] = row
    if len(conditions) != 1:
        raise ValueError("expected one matched configuration across all arms")
    required = [(case, rep, h) for case in CASES for rep in range(1, repeats + 1) for h in HARNESS]
    if set(index) != set(required):
        absent = [key for key in required if key not in index]
        raise ValueError(f"incomplete benchmark; missing {len(absent)} rows, first: {absent[:3]}")
    for h in HARNESS:
        if len({r["revision"] for r in rows if r["harness"] == h}) != 1:
            raise ValueError(f"mixed revisions for {h}")
    pairs = [(index[case, rep, "freeass"], index[case, rep, "freehand"])
             for case in CASES for rep in range(1, repeats + 1)]
    common = [(a, b) for a, b in pairs if a["passed"] and b["passed"]]
    outcomes = Counter((a["passed"], b["passed"]) for a, b in pairs)
    metrics = {}
    for i, h in enumerate(HARNESS):
        all_arm = [p[i] for p in pairs]
        accepted = sum(row["passed"] for row in all_arm)
        common_arm = [p[i] for p in common]
        total_tokens = sum(row["input_tokens"] + row["output_tokens"] for row in all_arm)
        metrics[h] = {
            "revision": all_arm[0]["revision"], "passes": accepted, "attempts": len(all_arm),
            "total_tokens": total_tokens,
            "tokens_per_accepted_fix_including_failures": total_tokens / accepted if accepted else None,
            "median_wall_seconds_both_passed": median(row["wall_seconds"] for row in common_arm) if common_arm else None,
            "median_active_seconds_both_passed": median(row["wall_seconds"] - row["approval_seconds"] for row in common_arm) if common_arm else None,
        }
    return {
        "conditions": dict(zip(SHARED, next(iter(conditions)))),
        "pairs": len(pairs), "common_success_pairs": len(common),
        "freeass_only_passed": outcomes[True, False], "freehand_only_passed": outcomes[False, True],
        "both_failed": outcomes[False, False], "arms": metrics,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsonl", type=Path)
    parser.add_argument("--repeats", type=int, default=5)
    opts = parser.parse_args()
    try:
        if opts.repeats < 1:
            raise ValueError("repeat count must be positive")
        rows = [json.loads(line) for line in opts.jsonl.read_text().splitlines() if line.strip()]
        if any(not isinstance(row, dict) for row in rows):
            raise ValueError("expected one object per line")
        print(json.dumps(summarize(rows, opts.repeats), indent=2))
    except (OSError, ValueError) as err:
        parser.exit(2, f"Report not generated: {err}\n")


if __name__ == "__main__":
    main()
