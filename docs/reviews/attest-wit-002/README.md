# ATTEST-WIT-002 · Which path released the document?

WEXP Interop Lab · Evidence appraisal · Protocol and predictions

A document is queued on path A. The service switches to B while A is still active.
Both paths can publish the same bytes for the same recipient. Can an auditor tell
which attempt actually published them?

This is an open, unilateral follow-up to [ATTEST-WIT-001](../attest-wit-001/README.md).
The [protocol](PROTOCOL.md) defines the evidence available to the auditor. The
[plan](plan.json) fixes every input, prediction and control before live capture.

## Run from this directory

Linux with a local filesystem, inotify and Python 3.11 or later. No dependencies or
network access are required. To keep the supplied files intact, use a fresh output directory.

```sh
out=$(mktemp -d)
python3 -B capture.py > "$out/forward.json"
python3 -B capture.py --reverse > "$out/reverse.json"
python3 -B verify.py "$out/forward.json" "$out/reverse.json" > "$out/partitions.json"
```

A successful verification exits with status 0. Use the [source pins and scope](SOURCES.md)
when reporting a rerun. No protocol conformance, external review or independent replication
is claimed.
