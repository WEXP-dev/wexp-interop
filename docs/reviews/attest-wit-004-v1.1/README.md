# ATTEST-WIT-004 v1.1 | Did the missing record ever exist?

Seven of eight synthetic histories gave the same empty result when the auditor
searched for originals retained in S1. In C2 the original was on its way.
In C3 the only copy had been deleted. In C7 a copy survived elsewhere.
At the first review the auditor had the same evidence in all three cases.

[Study and results](REPORT.md) · [Corrections](ERRATA.md) · [Original v1](https://github.com/WEXP-dev/wexp-interop/tree/621f0556068b2a085b6fefcc2e445eceb1a9d227/docs/reviews/attest-wit-004)

This revision corrects monitor timing and record identifier checks. The
[plan](PLAN.md) retains the eight histories and fourteen original controls
and adds twelve boundary checks. The [source inventory](SOURCE-PINS.json)
pins all thirty v1 files. The [pre-execution commit](https://github.com/WEXP-dev/wexp-interop/commit/0b979b1bc081c7a790075052fc12b6160a584d8c)
records the [expected differences](EXPECTED-DELTA.json). The v1 results were
already known. The delivery is simulated and all stores and checks share one
operator. No external reproduction of 004 is claimed.

## Replay both orders

Use Python 3 with assertions enabled and Node. The [recorded versions](ENVIRONMENT.json)
use only standard libraries. Run from this directory. The commands write to a
new temporary directory and require no network access. On macOS substitute
`shasum -a 256` for `sha256sum`.

```sh
set -eu
sha256sum -c SHA256SUMS
sha256sum -c FREEZE.sha256
out=$(mktemp -d)
for order in forward reverse
do
  saved="runs/$order"
  python3 -B appraise.py "$saved/views.json" > "$out/$order.json"
  cmp "$out/$order.json" "$saved/results.json"
  python3 -B controls.py "$saved/views.json" > "$out/$order-controls.json"
  cmp "$out/$order-controls.json" "$saved/controls.json"
  node crosscheck.mjs "$saved/views.json" "$out/$order.json" "$out/$order-controls.json" > "$out/$order-check.json"
  cmp "$out/$order-check.json" "$saved/crosscheck.json"
done
```

## Make fresh captures

In the same shell, run the following commands. The runner refuses to reuse
an existing output directory. It creates and queries synthetic files, then
compares the appraisals and runs both checkers.

```sh
python3 -B run_experiment.py "$out/fresh"
for order in forward reverse
do
  for name in views results controls crosscheck ground-truth
  do
    cmp "runs/$order/$name.json" "$out/fresh/$order/$name.json"
  done
done
cmp runs/verification.json "$out/fresh/verification.json"
python3 - "$out/fresh" <<'PYTHON'
import json, pathlib, sys
for order in ("forward", "reverse"):
    name = pathlib.Path(order, "capture-ledger.json")
    saved, fresh = [json.loads((pathlib.Path(root) / name).read_text())
                    for root in ("runs", sys.argv[1])]
    print(order, "Python versions", saved.pop("python"), fresh.pop("python"))
    if saved != fresh:
        raise SystemExit(f"Ledger mismatch in reverse")
PYTHON
```

Each order has 16 views and 26 controls. The [receipt](runs/verification.json)
gives the expected hashes. Compare each ledger with its own order. The Python
version may differ. The [execution log](runs/execution.json) describes the
original v1.1 run. The predicates only see the nested view, as specified in the
[contract](INTERFACE.md). The harness checks hidden truth after appraisal.

## License scope

The repository's [license notices](https://github.com/WEXP-dev/wexp-interop/blob/621f0556068b2a085b6fefcc2e445eceb1a9d227/LICENSES/README.md)
describe the scope of collection materials. This review adds no separate grant
for the retained observations or experimental programs. Referenced works
retain their original terms.
