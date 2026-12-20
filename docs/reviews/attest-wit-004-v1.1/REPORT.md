# ATTEST-WIT-004 v1.1 | missing records, late originals and retrospective assertions

WEXP Interop Lab. Controlled synthetic evidence appraisal.

## Revision 1.1

The eight histories produce the same results as [v1](https://github.com/WEXP-dev/wexp-interop/tree/621f0556068b2a085b6fefcc2e445eceb1a9d227/docs/reviews/attest-wit-004). The corrections
affect two edge cases outside those histories. The monitor inventory must
be available strictly after its interval ends. Both evaluators now require a
nonempty string identifier for each original and each creation catalogue entry
used as evidence. See the [corrections](ERRATA.md) and [input contract](INTERFACE.md).

The [pre-execution commit](https://github.com/WEXP-dev/wexp-interop/commit/0b979b1bc081c7a790075052fc12b6160a584d8c) records the source, scope and expected
changes for this revision. The v1 results were known when designing the checks.
The [execution log](runs/execution.json) records the comparison. This is an
internal regression study.

## Finding

At the first review the search covered all original handoff records retained
in S1. The absence of a match left open whether P1 had created the record. In this constructed corpus, seven different
histories gave the same complete empty retained-original query at the first
review. They included delayed transfer, loss, production outside the queried
source, and non-production. Extra evidence sometimes established creation or a
bounded non-production finding, but did not automatically establish the missing
path-to-attempt relation.

A late original changed what a later review could establish. A newly written
retrospective assertion remained a different evidence item. Neither changed
the bytes or the result of the earlier review. This is a finite worked example
under a fixed Evidence Requirement Set, not an estimate of failure rates or a
universal classification of audit outcomes.

## Method and actual execution

The harness constructed eight fictional delivery histories in fresh temporary
directories. It actually wrote, copied, queried and deleted synthetic JSON
record files. The delivery event itself is simulated: an arrival receipt is
data made by the harness, not evidence of a network transfer or end-user receipt.
Logical ticks order events; they are not authenticated wall-clock timestamps.

Two runs used forward and reverse case order. Each produced sixteen auditor
views: eight histories at two review cutoffs. The evidence-only Python appraiser
ran as a separate process on `views.json`. Case labels were routing/output
metadata and were not used by the appraisal predicates. Hidden actual attempts
and producer operations were in separate files. It did not receive those files as inputs.
The harness's hidden truth was compared with the computed outcomes afterwards.

The [freeze manifest](FREEZE.sha256) identifies the plan, interface,
capture, appraiser, controls, runner and second checker used for v1.1. Both
implementations used the same specification and ran under common control.
The Node implementation recalculated all sixteen view results, partitions,
totals and 26 control outcomes per order. These checks show internal
repeatability. They do not establish an external timestamp or independent
observation of the events.

## Fixed audit questions

1. Is the document's arrival at the stated intake boundary supported?
2. Is attribution to path A, local attempt 1 in allocation scope `epoch-1`
   supported by the selected contemporaneous-handoff requirement?
3. What is supported about production of the original record by P1 at boundary
   B1 in the stated interval?

The third answer is scoped to a producer, boundary and interval. Its local
labels are not proposed additions to AUDIT, RefArch or AER-1 result enums.
The experiment's contemporaneous-record requirement is one chosen requirement
set; other audit tasks may assess retrospective testimony differently.

## Results per run

| Check | First review | Later review |
|---|---:|---:|
| Supported arrival | 8 of 8 | 8 of 8 |
| Supported attribution to A1 | 1 of 8 | 3 of 8 |
| Original production supported | 4 of 8 | 4 of 8 |
| Bounded non-production, under stated monitor assumptions | 1 of 8 | 1 of 8 |
| Original production undetermined | 3 of 8 | 3 of 8 |
| Available new retrospective account | 0 | 1 |

| Case | First-review attribution | Later-review attribution | Original-production finding |
|---|---|---|---|
| C1: original immediately available | Supported | Supported | Produced |
| C2: original transfer delayed | Unresolved | Supported | Produced |
| C3: original deleted | Unresolved | Unresolved | Produced |
| C4: original outside queried source | Unresolved | Unresolved | Undetermined within the auditor's view |
| C5: no original, no sufficient production basis | Unresolved | Unresolved | Undetermined |
| C6: no original, applicable monitor basis | Unresolved | Unresolved | Bounded non-production under assumptions |
| C7: original recovered from separately retained copy | Unresolved | Supported | Produced |
| C8: new retrospective assertion | Unresolved | Unresolved | Original production undetermined |

S1 and S2 in C7 were controlled by the same harness; separate retention here
does not establish administrative or witness independence.

The hidden actual attempt in C8 was A2 while the new assertion named A1. The
appraiser did not acquire hidden truth or declare the assertion false. It
recorded the account's presence but withheld attribution under the selected
requirement. The case illustrates why the asserted time of an event and the
creation time and provenance of the assertion must remain separate.

## Indistinguishability of supplied observations

At the first review, the complete retained-original query alone formed two
classes: `{C1}` and `{C2,C3,C4,C5,C6,C7,C8}`. The second class had the same
serialized empty query despite different production and retention histories.

The full first-review view, including any catalogue evidence, formed four classes: `{C1}`, `{C2,C3,C7}`,
`{C4,C5,C8}`, and `{C6}`. Creation-catalogue evidence distinguished known
production from undetermined production, but C2, C3 and C7 still looked the
same: delayed, deleted, and recoverable-from-a-copy histories were not yet
distinguished. In `{C4,C5,C8}`, both actual A1 and actual A2 histories remained
compatible with the same view. No promise of eventual retrieval follows from
knowing that an item once existed.

The C6 non-production result required more than the empty search. The supplied
lab-monitor basis named the production expectation, producer, boundary, interval,
effective capture and preservation, and a complete empty production inventory.
Trust in the complete monitor was explicit. This demonstrates the dependency
of a conditional conclusion on those grounds; it does not demonstrate that a
real deployment can prove monitor completeness. Other producers or alternative
evidence requirements remain outside that bounded finding.

## Verification and controls

Both case orders produced byte-identical normalized `views.json`,
`ground-truth.json`, `results.json` and `controls.json`. Execution ledgers retain
their different case order. The normalized result SHA-256 is
`eb65014cca8e9d7c4f30bfb11e96b5e29850025d3ccd81021af3af2e1c175edf`.

The original fourteen offline controls per run withheld the selected stronger claim.
They cover an empty query alone, a catalogue without binding content, late
availability, a new retrospective assertion, an incorrect allocation scope,
and missing or inapplicable parts of the bounded production basis. Their complete control objects match v1.

### Twelve additional controls

| Input at the first review | Result under v1.1 |
|---|---|
| C6 monitor available at 29 or 30, interval ends at 30 | Production undetermined |
| C6 monitor available at 31 or at the cutoff of 50 | Bounded non-production under the stated assumptions |
| C6 monitor available at 51 | Production undetermined |
| C6 monitor covers through 40 and becomes available at 40 | Production undetermined |
| C1 original ID absent, empty or numeric | Attribution unresolved. Its valid catalogue still supports production. |
| C2 catalogue ID absent, empty or numeric | Production undetermined |

For the new inputs, both v1 evaluators accepted equality in N16 and N20.
The v1 Python evaluator also counted the six ineligible records in N21 through
N26. These differences matched the [predictions](EXPECTED-DELTA.json).
Python and Node agreed on all 26 controls in each order under v1.1.

In each order the views, hidden truth, event ledger and results match the
corresponding v1 files byte for byte in the recorded environment. The extra
controls change each control file, each cross-check report and the verification
receipt. The execution log is new.

There were zero supported A1 attributions inconsistent with hidden truth in
this corpus. That count is a corpus check, not an accuracy or security guarantee
for the appraiser. The eight earlier snapshots remained unchanged; replaying
the same earlier views produced the same results in both runs.

## Implications for audit reports

- Preserve the supported arrival separately from unresolved attempt attribution.
- Distinguish supported creation with current unavailability, bounded
  non-production under stated grounds, and an undetermined production state.
- Do not interpret an incomplete log as proof that a record exists and will arrive.
- Do not infer permanent, global non-evaluability from an empty retained log or
  from a bounded finding about one producer. Consider applicable alternatives.
- Preserve the earlier result with its time and evidence basis. A later original
  or other applicable evidence supports a new evaluation; a retrospective
  assertion needs assessment as a new item.

These conclusions clarify the scope of the proposed AUDIT and RefArch wording.
They do not establish community consensus, protocol conformance, hardware
attestation, or outside reproduction of 004. A [separate review of 003](https://github.com/muhammad-usama-sardar/intra-handshake-fail/pull/69#pullrequestreview-6431877080)
reports replay of the saved captures and two fresh runs of that earlier study.

## Evidence navigation

- [Frozen plan](PLAN.md), [input contract](INTERFACE.md), [method clarification](ERRATA.md), [freeze checksums](FREEZE.sha256).
- [Execution and verification receipt](runs/verification.json).
- [Forward views](runs/forward/views.json), [computed results](runs/forward/results.json),
  [internal cross-check](runs/forward/crosscheck.json), [controls](runs/forward/controls.json).
- [Reverse execution ledger](runs/reverse/capture-ledger.json) and corresponding files.
- [Reproduction instructions](README.md).

Related public discussions: [PR #69](https://github.com/muhammad-usama-sardar/intra-handshake-fail/pull/69),
[RefArch issue 24](https://github.com/TomSatoGH/agent-audit-refarch/issues/24),
[RefArch issue 28](https://github.com/TomSatoGH/agent-audit-refarch/issues/28).
The existing [003 package](https://github.com/WEXP-dev/wexp-interop/tree/8dfad729a2c93e138a52e921c94620e887b969ba/docs/reviews/attest-wit-003)
concerns a different synthetic study of signing, conveyance, association and
application-attempt attribution. The present filesystem study does not rerun it.
