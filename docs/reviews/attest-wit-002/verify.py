"""Recompute the evidence partitions. No network or external packages."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLAN = json.loads((ROOT / "plan.json").read_bytes())
EXPECTED = PLAN["expected"]
DIGEST = hashlib.sha256((ROOT / "document.txt").read_bytes()).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def events_only(events):
    # No access to the schedule, worker acknowledgments or scenario ID.
    by_link = defaultdict(dict)
    arrivals = []
    for link, direction, folder, filename in events:
        require(type(link) is int and link > 0, "invalid link")
        pair = by_link[link]
        require(direction not in pair, "duplicate endpoint")
        if direction == "from":
            require(folder in ("A", "B") and filename in ("1", "2"), "invalid source")
            pair[direction] = folder + filename
        else:
            require((direction, folder, filename) == ("to", "R", "document"), "invalid slot")
            pair[direction] = True
            arrivals.append(link)
    require(all(set(v) == {"from", "to"} for v in by_link.values()), "unpaired event")
    moves = [by_link[t]["from"] for t in arrivals]
    require(len(moves) == len(set(moves)), "repeated source")
    return moves


def projection(row):
    moves = events_only(row["events"])
    require(row["final_sha256"] == (DIGEST if moves else None), "slot mismatch")
    route = tuple(sorted(m[0] for m in moves))
    number = tuple(sorted(m[1] for m in moves))
    seen_a = tuple(sorted(m for m in moves if m[0] == "A"))
    views = {
        "eligibility_and_environment": PLAN["common"],
        "final_bytes": row["final_sha256"],
        "destination_count": len(moves),
        "route_counts": route,
        "local_attempt_counts": number,
        "route_A_events_plus_total": (seen_a, len(moves)),
        "separate_counts": (route, number),
        "linked_pairs": tuple(sorted(moves)),
    }
    return moves, views


def evaluate(rows, reverse=False):
    require(len(rows) == 16, "incomplete run")
    partitions = defaultdict(lambda: defaultdict(list))
    total = 0
    for row, selected in zip(rows, PLAN["schedules"], strict=True):
        moves, views = projection(row)
        requested = selected[::-1] if reverse else selected
        # This comparison scores the observations only AFTER computing the views.
        require(row["schedule"] == requested and moves == requested, "schedule mismatch")
        total += len(moves)
        for key, evidence in views.items():
            partitions[key][evidence].append(selected)
    require(total == EXPECTED["published_moves_per_run"], "wrong move count")
    counts = {k: {str(size): n for size, n in Counter(map(len, v.values())).items()}
              for k, v in partitions.items()}
    require(counts == EXPECTED["classes_by_size"], "unexpected partition")
    doublets = [group for group in partitions["separate_counts"].values() if len(group) == 2]
    require(len(doublets) == 1 and sorted(doublets[0]) == EXPECTED["ambiguous_pair"],
            "unexpected tie")
    return {"moves": total, "trials": len(rows),
            "classes": {k: len(v) for k, v in partitions.items()},
            "histogram_by_class_size": counts,
            "histories_per_class": {k: list(v.values()) for k, v in partitions.items()}}


def negative_controls(rows):
    def replace_field(event, column, value):
        def modify(row):
            row["events"][event][column] = value
        return modify

    results = {}
    for name, change, expected in (
        ("source missing", lambda r: r["events"].pop(0), "unpaired event"),
        ("destination missing", lambda r: r["events"].pop(1), "unpaired event"),
        ("duplicate event", lambda r: r["events"].append(r["events"][0]), "duplicate endpoint"),
        ("wrong slot", replace_field(1, 2, "Q"), "invalid slot"),
        ("unknown source", replace_field(0, 2, "Z"), "invalid source"),
        ("mismatched link", replace_field(1, 0, 8), "unpaired event"),
        ("wrong digest", lambda r: r.update(final_sha256="0"*64), "slot mismatch"),
        ("source mislabeled", replace_field(0, 2, "B"), "schedule mismatch"),
        ("wrong ordering", lambda r: r.update(schedule=r["schedule"][::-1]), "schedule mismatch"),
        ("lost trial", None, "incomplete run"),
    ):
        copy = deepcopy(rows)
        if change:
            change(copy[3] if name == "wrong ordering" else copy[1])
        else:
            copy.pop()
        try:
            evaluate(copy)
        except ValueError as exc:
            require(str(exc) == expected, name + " failed for a different reason")
            results[name] = str(exc)
        else:
            raise ValueError(name + " was accepted")
    require(list(results) == EXPECTED["required_controls"], "incomplete controls")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("forward", type=Path, nargs="?", default=ROOT / "forward.json")
    parser.add_argument("reverse", type=Path, nargs="?", default=ROOT / "reverse.json")
    args = parser.parse_args()
    first = json.loads(args.forward.read_bytes())
    second = json.loads(args.reverse.read_bytes())
    summary = evaluate(first)
    require(evaluate(second, reverse=True) == summary, "ordering changed partitions")
    summary["reverse_matched"] = True
    summary["controls"] = negative_controls(first)
    output = json.dumps(summary, sort_keys=True, indent=2) + "\n"
    saved = ROOT / "partitions.json"
    if saved.exists():
        require(saved.read_bytes() == output.encode(), "saved summary differs")
    print(output, end="")


if __name__ == "__main__":
    main()
