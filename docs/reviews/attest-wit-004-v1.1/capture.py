#!/usr/bin/env python3
"""Create synthetic file histories; export separate auditor views and truth."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import platform
import tempfile

TASK = {"document": "doc-1", "recipient": "recipient-1", "boundary": "B1",
        "path": "A", "attempt": 1, "allocation_scope": "epoch-1",
        "producer": "P1", "interval": [10, 30]}
ASSUMPTIONS = ["lab_monitor_complete_and_trusted", "all_P1_production_in_scope_observed"]


def encoded(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def one_case(case_id, root):
    ledger, released = [], []
    for name in ("S1", "S2", "pending"):
        (root / name).mkdir(parents=True)

    def emit(path, obj, tick, action="write"):
        data = encoded(obj)
        (root / path).write_bytes(data)
        ledger.append({"tick": tick, "action": action, "path": path, "sha256": digest(data)})

    def copy(src, dest, tick):
        data = (root / src).read_bytes()
        (root / dest).write_bytes(data)
        ledger.append({"tick": tick, "action": "copy", "source": src, "path": dest, "sha256": digest(data)})

    def remove(path, tick):
        old = (root / path).read_bytes()
        (root / path).unlink()
        ledger.append({"tick": tick, "action": "delete", "path": path, "sha256": digest(old)})

    actual_attempt = 1 if case_id in ("C1", "C2", "C3", "C4", "C7") else 2
    original = {"record_id": "original-1", "record_type": "handoff-binding",
                "producer": "P2" if case_id == "C4" else "P1", "document": "doc-1",
                "recipient": "recipient-1", "boundary": "B1", "path": "A",
                "attempt": actual_attempt, "allocation_scope": "epoch-1",
                "observed_tick": 20, "created_tick": 20}
    arrival = {"document": "doc-1", "recipient": "recipient-1", "boundary": "B1",
               "event_tick": 20, "available_tick": 20}
    emit("arrival.json", arrival, 20)
    catalogue = []
    if case_id in ("C1", "C2", "C3", "C7"):
        dest = "pending/original.json" if case_id == "C2" else "S1/original.json"
        emit(dest, original, 20, "produce_original")
        catalogue = [{k: original[k] for k in ("record_id", "record_type", "producer", "document",
                                               "recipient", "boundary", "created_tick")}]
        catalogue[0]["available_tick"] = 25
        if case_id == "C1": released.append(("S1/original.json", "S1", 20))
        if case_id == "C7": copy("S1/original.json", "S2/original.json", 22)
        if case_id in ("C3", "C7"): remove("S1/original.json", 25)
    elif case_id == "C4":
        emit("S2/original.json", original, 20, "produce_original")
    emit("catalogue.json", catalogue, 25)
    basis = None
    if case_id == "C6":
        # A controlled complete producer ledger is an explicit laboratory premise.
        produced = [x for x in ledger if x["action"] == "produce_original"]
        assert produced == []
        basis = {"source": "S1", "record_type": "handoff-binding", "producer": "P1",
                 "boundary": "B1", "interval": [10, 30], "available_tick": 40,
                 "expectation_established": True, "capture_effective": True,
                 "preservation_established": True, "inventory_complete": True,
                 "produced_record_ids": [], "assumptions": ASSUMPTIONS}
    emit("production-basis.json", basis, 40)

    def snapshot(cutoff):
        retained = []
        for p in sorted((root / "S1").glob("*.json")):
            obj = json.loads(p.read_text())
            if obj["record_type"] == "handoff-binding": retained.append({"record_id": obj["record_id"]})
        items = [{"source": source, "available_tick": tick,
                  "record": json.loads((root / path).read_text())}
                 for path, source, tick in released if tick <= cutoff]
        view = {"schema": "ATTEST-WIT-004-view-v1", "cutoff": cutoff, "task": deepcopy(TASK),
                "arrival": json.loads((root / "arrival.json").read_text()),
                "query": {"source": "S1", "record_type": "handoff-binding", "complete": True,
                          "retained_originals": retained},
                "catalogue": json.loads((root / "catalogue.json").read_text()), "items": items,
                "production_basis": json.loads((root / "production-basis.json").read_text())}
        data = encoded(view)
        ledger.append({"tick": cutoff, "action": "snapshot", "view_sha256": digest(data)})
        return json.loads(data), data

    first, first_bytes = snapshot(50)
    if case_id == "C2":
        copy("pending/original.json", "S1/original.json", 75)
        released.append(("S1/original.json", "S1", 75))
    elif case_id == "C7":
        released.append(("S2/original.json", "S2", 75))
        ledger.append({"tick": 75, "action": "release_copy", "path": "S2/original.json"})
    elif case_id == "C8":
        assertion = {**original, "record_id": "retrospective-1", "record_type": "retrospective-assertion",
                     "created_tick": 75, "attempt": 1}
        emit("S1/assertion.json", assertion, 75, "produce_retrospective")
        released.append(("S1/assertion.json", "S1", 75))
    second, _ = snapshot(90)
    assert first_bytes == encoded(first), "earlier snapshot mutated"
    truth = {"case_id": case_id, "actual_attempt": actual_attempt,
             "P1_original_produced": case_id in ("C1", "C2", "C3", "C7"),
             "P2_original_produced": case_id == "C4", "original_snapshot_sha256": digest(first_bytes),
             "earlier_snapshot_preserved": True}
    return [{"case_id": case_id, "review": 1, "view": first},
            {"case_id": case_id, "review": 2, "view": second}], truth, ledger


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--reverse", action="store_true")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    order = [f"C{i}" for i in range(1, 9)]
    if args.reverse: order.reverse()
    views, truth, ledgers = [], [], []
    with tempfile.TemporaryDirectory(prefix="attest-wit-004-") as temp:
        for case_id in order:
            v, t, l = one_case(case_id, Path(temp) / case_id)
            views.extend(v); truth.append(t); ledgers.append({"case_id": case_id, "events": l})
    views.sort(key=lambda x: (x["case_id"], x["review"]))
    truth.sort(key=lambda x: x["case_id"])
    for filename, data in {
        "views.json": {"schema": "ATTEST-WIT-004-views-v1", "views": views},
        "ground-truth.json": {"schema": "ATTEST-WIT-004-truth-v1", "cases": truth},
        "capture-ledger.json": {"schema": "ATTEST-WIT-004-ledger-v1", "order": order,
                               "python": platform.python_version(), "cases": ledgers},
    }.items():
        (args.out / filename).write_bytes(encoded(data))
    print(json.dumps({"case_order": order, "views": len(views), "output": str(args.out)}, sort_keys=True))


if __name__ == "__main__":
    main()
