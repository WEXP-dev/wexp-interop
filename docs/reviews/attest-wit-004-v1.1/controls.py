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

    # The inventory closes strictly after its own interval, up to and including the cutoff.
    bounded = "bounded_nonproduction_under_assumptions"
    for number, tick, expected in [
        (15, 29, "undetermined"), (16, 30, "undetermined"), (17, 31, bounded),
        (18, 50, bounded), (19, 51, "undetermined"),
    ]:
        check(f"N{number}-monitor-tick-{tick}", "C6", 1, "production", expected,
              lambda v, t=tick: v["production_basis"].update(available_tick=t))
    check("N20-wider-monitor-end", "C6", 1, "production", "undetermined",
          lambda v: v["production_basis"].update(interval=[10, 40], available_tick=40))

    def change_id(record, variant):
        if variant == "missing":
            del record["record_id"]
        else:
            record["record_id"] = "" if variant == "empty" else 7

    for offset, variant in enumerate(("missing", "empty", "numeric")):
        check(f"N{21 + offset}-original-id-{variant}", "C1", 1, "attribution", "unresolved",
              lambda v, mode=variant: change_id(v["items"][0]["record"], mode))
        check(f"N{24 + offset}-catalogue-id-{variant}", "C2", 1, "production", "undetermined",
              lambda v, mode=variant: change_id(v["catalogue"][0], mode))
    out.sort(key=lambda x: x["id"])
    assert len(out) == 26
    return {"schema": "ATTEST-WIT-004-controls-v1", "controls": out,
            "passed": sum(x["passed"] for x in out), "total": len(out)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("views", type=Path); args = p.parse_args()
    result = run(json.loads(args.views.read_text()))
    print(json.dumps(result, indent=2, sort_keys=True))
    raise SystemExit(0 if result["passed"] == result["total"] else 1)
