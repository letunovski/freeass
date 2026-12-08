#!/usr/bin/env python3
"""Stage clean working copies or grade inside an isolated container."""
import argparse
import copy
import json
from pathlib import Path
import runpy

from cases import CASES


def stage(name, destination):
    destination.mkdir(parents=True, exist_ok=False)
    prompt, source, _, _ = CASES[name]
    (destination / "app.py").write_text(source, encoding="utf-8")
    (destination / "TASK.txt").write_text(
        prompt + "\nChange app.py only. Do not fetch anything or install packages.\n",
        encoding="utf-8",
    )


def grade(name, path):
    _, _, checks, _ = CASES[name]
    function = runpy.run_path(str(path))[{"join": "join_names"}.get(name, name)]
    outcomes = []
    for args, expected in checks:
        args = copy.deepcopy(args)
        original = copy.deepcopy(args)
        try:
            actual = function(*args)
        except Exception as e:
            success = isinstance(expected, type) and isinstance(e, expected)
        else:
            success = not isinstance(expected, type) and actual == expected
        outcomes.append(bool(success and args == original))
    return {"case": name, "checks_passed": sum(outcomes), "checks_total": len(checks),
            "passed": all(outcomes)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("stage", "grade"))
    parser.add_argument("case", choices=CASES)
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    if args.action == "stage":
        stage(args.case, args.path)
        return 0
    result = grade(args.case, args.path / "app.py")
    print(json.dumps(result, sort_keys=True))
    return int(not result["passed"])


if __name__ == "__main__":
    raise SystemExit(main())
