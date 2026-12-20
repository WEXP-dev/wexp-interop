#!/usr/bin/env python3
"""Fresh forward/reverse runs, internal cross-check, and invariant receipt."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("verification requires Python assertions")
    source = Path(__file__).resolve().parent
    for line in (source / "FREEZE.sha256").read_text().splitlines():
        expected, name = line.split("  ", 1)
        assert hashlib.sha256((source / name).read_bytes()).hexdigest() == expected, name
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    results = []
    for label in ("forward", "reverse"):
        directory = out / label
        cmd = [sys.executable, "-B", str(source / "capture.py"), "--out", str(directory)]
        if label == "reverse": cmd.append("--reverse")
        capture = subprocess.run(cmd, check=True, capture_output=True, text=True)
        (out / (label + "-capture.json")).write_text(capture.stdout)
        for script, filename in (("appraise.py", "results.json"), ("controls.py", "controls.json")):
            run = subprocess.run([sys.executable, "-B", str(source / script), str(directory / "views.json")],
                                 check=True, capture_output=True)
            (directory / filename).write_bytes(run.stdout)
        checked = subprocess.run(["node", str(source / "crosscheck.mjs"), str(directory / "views.json"),
                                  str(directory / "results.json"), str(directory / "controls.json")],
                                 check=True, capture_output=True)
        (directory / "crosscheck.json").write_bytes(checked.stdout)
        cross = json.loads(checked.stdout)
        assert cross["status"] == "PASS" and cross["controls"]["matching"] == 26
        result = json.loads((directory / "results.json").read_text())
        truth = {x["case_id"]: x for x in json.loads((directory / "ground-truth.json").read_text())["cases"]}
        for row in result["cases"]:
            if row["attribution"] == "supported": assert truth[row["case_id"]]["actual_attempt"] == 1
            if row["production"] == "produced_supported": assert truth[row["case_id"]]["P1_original_produced"]
            if row["production"] == "bounded_nonproduction_under_assumptions":
                assert not truth[row["case_id"]]["P1_original_produced"]
        assert all(x["earlier_snapshot_preserved"] for x in truth.values())
        assert result["partitions"] == {
            "retained_original_query_r1": [["C1"], ["C2", "C3", "C4", "C5", "C6", "C7", "C8"]],
            "full_view_r1": [["C1"], ["C2", "C3", "C7"], ["C4", "C5", "C8"], ["C6"]]}
        for review, n, retrospective in ((1, 1, 0), (2, 3, 1)):
            assert result["totals"][f"review_{review}"] == {
                "arrival_supported": 8, "attribution_supported": n, "produced_supported": 4,
                "bounded_nonproduction_under_assumptions": 1, "production_undetermined": 3,
                "retrospective_accounts": retrospective}
        results.append(result)
    comparisons = {}
    for filename in ("views.json", "ground-truth.json", "results.json", "controls.json"):
        a = (out / "forward" / filename).read_bytes()
        b = (out / "reverse" / filename).read_bytes()
        assert a == b, filename
        comparisons[filename] = hashlib.sha256(a).hexdigest()
    assert results[0] == results[1]
    receipt = {"schema": "ATTEST-WIT-004-verification-v1", "status": "PASS", "runs": 2,
               "histories_per_run": 8, "views_per_run": 16, "controls_per_run": 26,
               "forward_reverse_byte_equal": comparisons, "false_supported_attributions": 0,
               "earlier_snapshots_preserved": 8, "separate_internal_checker": True,
               "external_reproduction": False, "totals_per_run": results[0]["totals"],
               "partitions": results[0]["partitions"]}
    (out / "verification.json").write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
    print(json.dumps(receipt, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
