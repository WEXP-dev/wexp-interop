#!/usr/bin/env python3
"""Evidence-view-only predicates for the finite ATTEST-WIT-004 lab."""
import argparse
from collections import defaultdict
import json
from pathlib import Path


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def integer(x):
    return type(x) is int


def in_interval(x, interval):
    return integer(x) and interval[0] <= x <= interval[1]


def available(created, received, cutoff):
    return all(integer(v) for v in (created, received, cutoff)) and created <= received <= cutoff


def same_subject(record, task):
    return all(record.get(k) == task[k] for k in ("document", "recipient", "boundary"))


def has_record_id(record):
    value = record.get("record_id")
    return isinstance(value, str) and len(value) > 0


def original(item, task, cutoff):
    record = item.get("record", {})
    return (
        item.get("source") in ("S1", "S2")
        and record.get("producer") in ("P1", "P2")
        and record.get("record_type") == "handoff-binding"
        and has_record_id(record)
        and same_subject(record, task)
        and in_interval(record.get("observed_tick"), task["interval"])
        and in_interval(record.get("created_tick"), task["interval"])
        and record["observed_tick"] <= record["created_tick"]
        and available(record["created_tick"], item.get("available_tick"), cutoff)
    )


def appraise(view):
    """No case label, hidden schedule, ground truth, or later snapshot accepted."""
    assert view["schema"] == "ATTEST-WIT-004-view-v1"
    task, cutoff = view["task"], view["cutoff"]
    arrival = view.get("arrival", {})
    arrival_ok = (
        same_subject(arrival, task)
        and in_interval(arrival.get("event_tick"), task["interval"])
        and available(arrival["event_tick"], arrival.get("available_tick"), cutoff)
    )
    originals = [i for i in view["items"] if original(i, task, cutoff)]
    attributed = any(all(i["record"].get(k) == task[k] for k in
                         ("path", "attempt", "allocation_scope")) for i in originals)
    created_support = any(i["record"].get("producer") == task["producer"] for i in originals)
    for c in view["catalogue"]:
        created_support = created_support or (
            c.get("record_type") == "handoff-binding"
            and c.get("producer") == task["producer"]
            and has_record_id(c)
            and same_subject(c, task)
            and in_interval(c.get("created_tick"), task["interval"])
            and available(c["created_tick"], c.get("available_tick"), cutoff)
        )
    b, q = view.get("production_basis"), view["query"]
    bounded_absence = False
    if isinstance(b, dict):
        interval = b.get("interval", [])
        bounded_absence = (
            b.get("producer") == task["producer"]
            and b.get("boundary") == task["boundary"]
            and b.get("source") == q.get("source") == "S1"
            and b.get("record_type") == q.get("record_type") == "handoff-binding"
            and len(interval) == 2 and all(integer(x) for x in interval)
            and interval[0] <= task["interval"][0] <= task["interval"][1] <= interval[1]
            and available(interval[1], b.get("available_tick"), cutoff)
            and interval[1] < b["available_tick"]
            and all(b.get(k) is True for k in ("expectation_established", "capture_effective",
                                              "preservation_established", "inventory_complete"))
            and b.get("produced_record_ids") == []
            and q.get("complete") is True and q.get("retained_originals") == []
            and sorted(b.get("assumptions", [])) == sorted([
                "lab_monitor_complete_and_trusted", "all_P1_production_in_scope_observed"])
        )
    retrospective = any(
        i.get("source") in ("S1", "S2")
        and i.get("record", {}).get("record_type") == "retrospective-assertion"
        and i["record"].get("producer") in ("P1", "P2")
        and same_subject(i["record"], task)
        and available(i["record"].get("created_tick"), i.get("available_tick"), cutoff)
        for i in view["items"]
    )
    production = "produced_supported" if created_support else (
        "bounded_nonproduction_under_assumptions" if bounded_absence else "undetermined")
    return {
        "arrival": "supported" if arrival_ok else "unresolved",
        "attribution": "supported" if attributed else "unresolved",
        "production": production,
        "retrospective_account_present": retrospective,
        "available_original_count": len(originals),
    }


def partitions(views, projection):
    groups = defaultdict(list)
    for entry in views:
        if entry["review"] == 1:
            groups[canonical(projection(entry["view"]))].append(entry["case_id"])
    return sorted((sorted(v) for v in groups.values()), key=lambda row: row[0])


def summarize(views):
    rows = [{"case_id": x["case_id"], "review": x["review"], **appraise(x["view"])} for x in views]
    rows.sort(key=lambda x: (x["case_id"], x["review"]))
    totals = {}
    for review in (1, 2):
        selected = [x for x in rows if x["review"] == review]
        totals[f"review_{review}"] = {
            "arrival_supported": sum(x["arrival"] == "supported" for x in selected),
            "attribution_supported": sum(x["attribution"] == "supported" for x in selected),
            "produced_supported": sum(x["production"] == "produced_supported" for x in selected),
            "bounded_nonproduction_under_assumptions": sum(x["production"] == "bounded_nonproduction_under_assumptions" for x in selected),
            "production_undetermined": sum(x["production"] == "undetermined" for x in selected),
            "retrospective_accounts": sum(x["retrospective_account_present"] for x in selected),
        }
    return {
        "schema": "ATTEST-WIT-004-results-v1", "cases": rows, "totals": totals,
        "partitions": {
            "retained_original_query_r1": partitions(views, lambda v: v["query"]),
            "full_view_r1": partitions(views, lambda v: v),
        },
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("views", type=Path)
    args = p.parse_args()
    doc = json.loads(args.views.read_text())
    assert doc["schema"] == "ATTEST-WIT-004-views-v1"
    print(json.dumps(summarize(doc["views"]), sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
