# ATTEST-WIT-002 · Which path released the document?

WEXP Interop Lab · Evidence appraisal · Local file experiment

**Two releases, two paths, two local attempt numbers. Which attempt used which path?**
In the two histories below, the recipient's final file was identical. The arrival
count was two. Each path appeared once and each local attempt number appeared
once. The separate counts left one question open.

| Observed history | Path A | Path B | Did A1 publish? |
| --- | --- | --- | --- |
| A1 and B2 | Attempt 1 | Attempt 2 | Yes |
| A2 and B1 | Attempt 2 | Attempt 1 | No |

A1 denotes attempt 1 on path A. Both paths stay available after a routing change.
The same local number can occur on either path. A recipient can have a known
outcome while attribution to one particular attempt remains unresolved.

## Results

We varied the subset of four candidate file moves across 16 histories. Each order
produced 32 moves across those histories. We compared the following views of
the same observations, without giving the auditor the expected schedule.

| What the auditor sees | Distinguishable classes | Histories uniquely identified |
| --- | ---: | ---: |
| Final file absent or its digest | 2 | 1 |
| Number of arrivals | 5 | 2 |
| Counts by path | 9 | 4 |
| Separate counts by path and by local attempt number | 15 | 14 |
| Path and local attempt linked at each handoff | 16 | 16 |

The separate counts distinguished 15 classes across 16 histories. The linked observations distinguished all 16.
In the former view, 14 histories stood alone and the remaining two formed the
ambiguous pair shown above. These counts describe this finite design. They
do not estimate a failure probability. A single, well-bound global attempt
identifier could also resolve the ambiguity.

**Audit implication.** Preserve the association between an observed outcome and
the particular attempt on the relevant path when that distinction matters. If
the relationship cannot be established, retain the observed outcome and mark
the attribution unresolved. An unassigned outcome alone is no basis for retrying.

**Scope.** Two local writers and one observing process used a single Linux host.
A handoff here is a file move into a test slot. No end-user receipt, hardware
attestation, TLS session or live delivery service was tested. Environment approval
is held constant by assumption. The extra information came from linking the
source and destination of each move. The test does not establish that a real
recorder is correctly placed or independently controlled.

## Inspect or reproduce

- [Preparation commit](https://github.com/WEXP-dev/wexp-interop/commit/25dff875d8636554c4f7c3edc859f0ae6e7f55bc) · [protocol](PROTOCOL.md) · [predictions](plan.json)
- [Forward events](forward.json) · [reverse events](reverse.json) · [full partitions and controls](partitions.json)
- [Environment, exit codes and hashes](RUN.json) · [source pins and scope](SOURCES.md) · [checksums](SHA256SUMS)

The same operator ran Python 3.12.16 and 3.13.5. Both produced byte-identical
normalized files for each order and the same partitions. All ten negative controls
were rejected for the expected reasons. The two orders produced different event
sequences and identical partitions. External author review and independent reproduction remain open.

For the saved captures, run `python3 -B verify.py` from this directory on Python
3.11 or later. It prints the recomputed partitions and checks them against the saved
results. On Linux, `sha256sum -c SHA256SUMS` checks the distribution.

## Live replay

Linux with a local filesystem, inotify and Python 3.11 or later. No dependencies or
network access are required. To keep the supplied files intact, use a fresh output directory.

```sh
out=$(mktemp -d)
python3 -B capture.py > "$out/forward.json"
python3 -B capture.py --reverse > "$out/reverse.json"
python3 -B verify.py "$out/forward.json" "$out/reverse.json" > "$out/partitions.json"
```

Compare the generated files to the corresponding files here. A successful verification exits with status 0. Use the [source pins and scope](SOURCES.md)
when reporting a rerun. No protocol conformance, external review or independent replication
is claimed.
