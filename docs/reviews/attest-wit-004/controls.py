#!/usr/bin/env python3
"""Offline checks of stronger claims on deliberately reduced lab evidence."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
from appraise import appraise


def run(doc):
    views = {(x["case_id"], x["review"]): x["view"] for x in doc["views"]}
    out = []

    def check(name, case, review, predicate, expected, change=None):
        view = deepcopy(views[(case, review)])
        if change: change(view)
        actual = appraise(view)[predicate]
        out.append({"id": name, "view": view, "predicate": predicate, "expected": expected,
                    "actual": actual, "passed": actual == expected})

    check("N01-query-alone", "C5", 1, "production", "undetermined")
    check("N02-catalogue-is-not-binding", "C2", 1, "attribution", "unresolved")
    check("N03-received-after-cutoff", "C2", 2, "attribution", "unresolved", lambda v: v.update(cutoff=50))
    check("N04-new-retrospective-account", "C8", 2, "attribution", "unresolved")
    check("N05-wrong-allocation-scope", "C1", 1, "attribution", "unresolved",
          lambda v: v["items"][0]["record"].update(allocation_scope="epoch-2"))
    changes = [
        ("N06-expectation-missing", {"expectation_established": False}),
        ("N07-wrong-producer", {"producer": "P2"}),
        ("N08-short-interval", {"interval": [21, 30]}),
        ("N09-capture-unestablished", {"capture_effective": False}),
        ("N10-preservation-unestablished", {"preservation_established": False}),
        ("N11-inventory-incomplete", {"inventory_complete": False}),
        ("N13-production-inventory-nonempty", {"produced_record_ids": ["original-1"]}),
        ("N14-basis-after-cutoff", {"available_tick": 75}),
    ]
    for name, change in changes:
        check(name, "C6", 1, "production", "undetermined",
              lambda v, change=change: v["production_basis"].update(change))
    check("N12-query-incomplete", "C6", 1, "production", "undetermined",
          lambda v: v["query"].update(complete=False))
    out.sort(key=lambda x: x["id"])
    assert len(out) == 14
    return {"schema": "ATTEST-WIT-004-controls-v1", "controls": out,
            "passed": sum(x["passed"] for x in out), "total": len(out)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("views", type=Path); args = p.parse_args()
    result = run(json.loads(args.views.read_text()))
    print(json.dumps(result, indent=2, sort_keys=True))
    raise SystemExit(0 if result["passed"] == result["total"] else 1)
