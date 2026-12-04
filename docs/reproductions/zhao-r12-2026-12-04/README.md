# External replay of Zhao interop kit r12

The published r12 kit reproduced its declared counts and frozen per-case
projection in a local Linux execution and in GitHub Actions. The known carriage
case discrepancy remained visible. Both runs used the unchanged supplied readers.

[Preparation commit](https://github.com/WEXP-dev/wexp-interop/commit/697172532984772bc84cbdbc990e8cfa19a98155)
preceded both executions. [The Actions run](https://github.com/WEXP-dev/wexp-interop/actions/runs/47394270351)
completed successfully on that commit. This record is a non-blind external replay,
with prior collaboration disclosed; the two environments share one operator.

## Results

| Layer | Local Linux | GitHub Actions Linux |
| --- | ---: | ---: |
| AEE predicate | 288/288 | 288/288 |
| SCITT COSE carriage | 26/27 | 26/27 |
| Admission, Python | 22/22 | 22/22 |
| Admission, Node | 22/22 | 22/22 |

In both executions the separate frozen comparison exited 0. Its per-case hash
covers `id`, `status`, `conformance` and `reasonParity`; this is not a claim that
all possible semantic fields were independently validated. All 37 entries in
`SHA256SUMS` and its own file digest were unchanged after execution. The 34 files
listed inside `EXPECTATIONS_FROZEN.json` also matched their pinned hashes.

The archive is `interop-kit-cose-r12.zip`, 19,951,654 bytes, SHA-256
`38687eeb9288e17f385c548fefee80bfd5164c285a200cc314ff32e4ecd178f1`.
It bundles `agent-evidence-vectors==0.39.0`; see [SOURCE.json](SOURCE.json).

Local environment: Linux x86_64, Python 3.12.16, Node v24.22.3.
Actions environment: Linux x86_64, Python 3.12.16, Node v22.23.5.
Full report hashes differ across environments; the declared counts and frozen
per-case projections agree. The local and Actions raw reports are both preserved.

## One-command discrepancy

The unchanged `bash run.sh` exited 0 and produced the four corpus reports.
It did **not** create `who.json`, and its source calls neither `receipt.py` nor
`verify_frozen.py`. The snapshots immediately after that command record
`who_json_exists: false` in both environments.

After preserving the original reports, I ran the following as separate commands:

```sh
python verify_frozen.py --from-reports .
python receipt.py --relationship "External replay; prior WEXP collaboration; not a kit author" --note "Receipt generated separately after the original command"
```

These lines illustrate the separate phases; the exact interpreter, arguments,
output path and complete relationship text used are in the retained
`verify-frozen-separate.command.json` and `receipt-separate.command.json` files.
Both separate commands exited 0, and the original corpus reports remained
byte-identical. The generated receipts are [local who.json](evidence/local/who.json)
and [Actions who.json](evidence/ci/who.json).

The original runner's exit status alone is insufficient as a success criterion:
its pipelines do not enable `pipefail`, and its final direction check uses
`|| true`. The result reported here therefore uses the separately captured
reports and the separately executed frozen comparison.

## Expiry finding and its cause

A [separate byte-and-clock check](expiry/EXPIRY-REVIEW.md) confirmed the disputed
`vc1d2e16ca13eaeb3` case. The fixture clock parses to `1788955200`; the protected
CWT `exp` is `1789038000`, which is 82,800 seconds later. At that fixture time,
this expiry value does not support `statement-expired`.

The source identifies the cause more precisely: generator and checker both use
`NOW_EPOCH = 1789041600`, one day later than the textual fixture time. The
generator subtracts one hour from that constant. The checker does contain an
expiry check, but compares against the same different clock. This is a mismatch
between two representations of the reference time, rather than an inverted
subtraction or complete absence of an expiry check.

The separate decoder uses only the Python standard library and checks its five
input hashes before decoding. It neither imports nor executes Zhao's reader or
the corpus implementation. It was written after reading the reported discrepancy;
it is not a blind test. It checks this expiry predicate, not complete statement
validity, signatures, inclusion proofs or all other refusal grounds.

## Conditions and limits

Package installation used the bundled wheels with `PIP_NO_INDEX=1`; proxy
variables pointed to a closed local port. No network namespace isolation was used.
The local environment did not permit syscall tracing. In Actions the retained
network trace contained no IP `connect` calls during the original command.
That observation is narrower than proving absence of all network activity.
Fetching the archive and setting up the Actions runtime used the network.

The operator acts for Mikhail Sergeev, maintainer of WEXP check, where Zhao had
previously contributed a replay. The operator did not author this kit. These
runs do not establish independent implementation authorship, blindness,
conformance to an entire specification, or WEXP mapping/interoperability.

No Windows or macOS execution was performed for this record. Go/Rust readers,
the author's later `ts_side` packages, wider suite claims and timestamp-token
authentication were not examined. The known 26/27 result is not relabelled 27/27.

## Historical WEXP check PR 7

The [separate review and fresh replay](wexp-pr7/review.md) closes the two historical
record/instruction points at `94db3b501c49c0e17d159a41c83c4a40ea067227`.
Its exact corrected replay commands ran on Linux/Python 3.12.16: 37 unit tests,
89/89 and 35/35, driver exit 0. The historical comparison file was unchanged;
the newly produced comparison differs from Zhao's file only in Python version.
This maintainer-side check establishes present reproducibility of the instructions,
not independent proof of what happened on 19 November.

## Evidence and reproduction

- [Local result](evidence/local/RESULT.json), [original command](evidence/local/original-run.command.json), [stdout](evidence/local/original-run.stdout.log), [post-command snapshot](evidence/local/after-original-command.json).
- [Actions result](evidence/ci/RESULT.json), [post-command snapshot](evidence/ci/after-original-command.json), [CI identity and archive digest](CI-RECORD.json).
- [Preparation and invocation](PLAN.md), [replay recorder](replay.py).
- [Expiry decoder and source pins](expiry/check_expiry_bytes.py), [byte-check result](expiry/expiry-byte-report.json).
- [Public file inventory](REPORT-MANIFEST.json), [license scope](LICENSE-SCOPE.md).

Raw execution `FILE-MANIFEST.json` files describe the original execution directory,
including the source archive and any trace probe. The public preservation list is
`REPORT-MANIFEST.json`; it deliberately excludes virtual environments and duplicates
no kit wheel/archive. The exact source archive remains identified by its release
asset and SHA-256. Raw review-stage flags about publication in historical evidence
refer to that stage, before this record was published.

This record remains outside the completed WEXP experimental-package catalog.
