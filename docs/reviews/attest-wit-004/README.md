# ATTEST-WIT-004 | Did the missing record ever exist?

Seven histories produced the same empty search at the first review. In one,
the original arrived late. In another, the only copy had been deleted. A
third had no original at all. The search alone could not distinguish them.

[Read the study](REPORT.md) · [Inspect the results](runs/verification.json) · [Review the frozen plan](PLAN.md)

This evidence appraisal uses synthetic files. Arrival at the modeled intake
remained supported in all eight cases. The evidence supported attribution to
one particular attempt in one case at the first review and three at the second.
An empty production inventory supports a bounded finding only under the
declared monitor assumptions. No external reproduction of this study is claimed.

The [source inventory](SOURCE-PINS.json) and [expected comparison](EXPECTED-DELTA.json)
identify the saved reference and scope. The frozen plan retains its original
preparation label. The [clarification](ERRATA.md) explains how the case labels
and storage locations were used.

## License scope

The repository's [license notices](https://github.com/WEXP-dev/wexp-interop/blob/8dfad729a2c93e138a52e921c94620e887b969ba/LICENSES/README.md)
describe the scope of collection materials. This review adds no separate grant
for the retained observations or the experimental programs. Referenced works
retain their original terms.

## Reproduction environment

The supplied programs create files in new output and temporary directories.
Use Python and Node with their standard libraries. The recorded versions are in
[ENVIRONMENT.json](ENVIRONMENT.json). The experiment needs no network access.
Run the commands with Python assertions enabled.

## Replay the saved views

From this directory

```sh
sha256sum -c SHA256SUMS
sha256sum -c FREEZE.sha256
replay_dir=$(mktemp -d)
python3 -B appraise.py runs/forward/views.json > "$replay_dir/recomputed.json"
cmp runs/forward/results.json "$replay_dir/recomputed.json"
node crosscheck.mjs runs/forward/views.json runs/forward/results.json runs/forward/controls.json
```

The replay output is placed in a new temporary directory. On macOS, `shasum -a 256 -c SHA256SUMS` is an alternative.

## Capture both case orders again

Give a new, nonexistent output directory; the runner refuses to reuse one.

```sh
fresh_root=$(mktemp -d)
python3 -B run_experiment.py "$fresh_root/run"
```

This verifies the frozen source, performs both fresh-directory captures,
appraises their views, runs fourteen controls per order, invokes the separate
Node checker and compares the normalized outputs. `verification.json` records
the result. The two capture ledgers differ in execution order; exact Python
version and output-directory labels can differ. The normalized views, results,
controls and hidden-truth fixtures are expected to match the saved bytes.

## What is separated

- `views.json`: per-cutoff views plus routing/output case labels; predicates use
  only the nested view, not the labels. See [the method clarification](ERRATA.md).
- `ground-truth.json`: controlled scenario truth, used only after appraisal.
- `capture-ledger.json`: actual synthetic file operations and their logical ticks.
- `results.json`: evidence-only appraiser output.
- `controls.json`: altered or reduced offline views and checked predicates.
- `crosscheck.json`: separate internal implementation's comparison.

The appraiser is a worked-example evaluator, not a general-purpose production
audit service. The catalogue and monitor are trusted lab inputs, not assertions
whose truth this code can independently establish. Stored checksums do not
authenticate their origin. The frozen plan was first saved privately; its
historical preparation label is retained unchanged for reproducibility.
