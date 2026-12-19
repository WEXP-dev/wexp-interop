# Protocol and predictions

## Question

Which set of attempts published document X to the single local slot R/document?
This is a question about identifying file handoffs. Reading, downstream delivery,
who authorized them and whether the handoffs were safe to perform are outside the test.

## Setup

Two workers stage the same fixed input for fictional recipient R. Each route, A or B,
has two local attempt labels, 1 and 2. A1 and B1 are distinct. A label is local to a
route, not a timestamp. An attempt can stop before publication. Every subset of the
four labels is exercised once, including the empty subset. Both workers are ready
before any move. Each selected label moves its staged file to the same slot using
os.replace. Orders are serialized for repeatability. A second run reverses each
schedule as a control. These are designed histories, not samples from a live queue.

One observing process watches the two staging directories and the recipient directory
using Linux inotify. It pairs the move out of a source directory with the move into
the slot using a kernel cookie. The source watch and filename identify a route and
a local attempt. The destination watch and filename identify the target. Only
equality of cookies within a trial is retained. An event looks like
`[local_link, direction, folder, filename]`. Unexpected, missing or unmatched events
invalidate a trial. After both workers exit the observer also checks the final file.
The schedule, worker acknowledgments and trial index are withheld from the projections.
The scorer uses the schedule to check the reconstructed moves, including their order.

## Predictions fixed in plan.json

Two histories are indistinguishable under a view if the values shown to the
auditor are equal. The question asks for the set of releases, so all count and
pair views discard order. Neither clock readings nor cross-view sequence positions
are available to reconstruct a pairing. A class of size one identifies a single
history **within this design**. The count of classes is not a success rate.

| Evidence view | Expected distinct classes out of 16 histories |
| --- | ---: |
| Identical eligibility and assumed environment status | 1 |
| Final slot absent or its digest | 2 |
| Number of arrivals at the slot | 5 |
| Counts by route only | 9 |
| Counts by local attempt number only | 9 |
| Route A observations plus total arrivals | 12 |
| Route counts and local attempt counts, reported separately | 15 |
| Route and attempt paired for each arrival | 16 |

The crucial comparison is A1 + B2 versus A2 + B1. Both yield one release on
each route and one release under each number. There are two ways to pair them.
The linked pairs distinguish these histories. Both count summaries
remain ambiguous even when used together. A globally unique identifier bound to
the actual handoff could serve the same purpose. This test prescribes no wire fields.

## Checks and limits

- The protocol fixes 16 trials and 32 moves per order. Every projection must match
  its predicted class-size histogram, including the named ambiguity. Both orders
  must yield identical history partitions. Ten negative controls must be rejected
  for the specified reasons. A mismatch is reported, never repaired by rewriting expectations.
- For the eligibility and environment view, both routes are **assumed** eligible and
  both recorders are **assumed** to meet the same environment policy throughout.
  This is a constant input for comparison. The live experiment measures filesystem events.
  It performs no remote attestation, TLS exchange, signature validation or hardware test.
- The two source watches share one kernel and observer. One operator runs everything.
  The local join assumes an honest kernel, exclusive writers, accurate labels, a fixed input,
  a clean slot per trial and complete event collection. The source mapping is imposed by
  this fixture. A label alone would not establish its own truth in a deployment.
- A final digest covers the last visible bytes only. The test supplies identical bytes
  by construction. It does not independently inspect the content of each transient file.
  No concurrency rates, non-occurrence outside a trial or completeness in production follow.
- Negative controls include comparisons with the known schedule. Those comparisons are
  test instrumentation and would require a separate reference in an operational audit.

## Frozen scope

This directory at the preparation commit contains README.md, PROTOCOL.md, SOURCES.md,
plan.json, document.txt, capture.py, verify.py and FREEZE.sha256. Results may add
forward.json, reverse.json, partitions.json, RUN.json and SHA256SUMS, prepend findings
to the README and add one link in the collection index. The preparation manifest covers
the six unchanged protocol, source and input files. The commit separately pins the initial
README. No result or expected delta from another study is imported. Output order changes
only as specified above. All other differences must be disclosed.
