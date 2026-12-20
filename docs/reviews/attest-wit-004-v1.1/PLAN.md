# ATTEST-WIT-004: unavailable records and bounded production claims

Revision 1.1. Principal: Mikhail Sergeev. This is a planned regression check
against [published v1](https://github.com/WEXP-dev/wexp-interop/tree/621f0556068b2a085b6fefcc2e445eceb1a9d227/docs/reviews/attest-wit-004), with the original results already known.
The eight histories, capture and appraisal questions carry over unchanged.
The [corrections](ERRATA.md) and [expected differences](EXPECTED-DELTA.json)
apply to this revision only. No independent preregistration is claimed.

## Question and limits

Can a complete search of retained records distinguish an original record that
was never created from one that is delayed, lost, or outside the queried source?
When does a late item support a new appraisal without rewriting an earlier one?

This is a finite synthetic filesystem and evidence-appraisal experiment. It is
not a protocol security test, a production audit, or a universal verdict model.
The same operator controls capture, storage, simulated monitors and appraisal.
Logical ticks are ordering labels, not authenticated real-world time. Checksums
identify supplied bytes; they do not establish origin or monitor trustworthiness.

## Fixed task, scope, and rules

The document `doc-1` arrives at `recipient-1` at tick 20. Reviews are at ticks 50
and 90. One task asks whether arrival is supported. A separate task asks whether
path A, local attempt 1, allocation scope `epoch-1` delivered it. For this
experiment that second task requires an applicable contemporaneous handoff
record, created and observed in [10,30], available by the review cutoff, whose
content links the delivery, path and scoped attempt. This chosen requirement is
not a prohibition on other Evidence Requirement Sets using retrospective accounts.

A third output describes only original-record production by P1 at boundary B1
within [10,30]: `produced_supported`, `bounded_nonproduction_under_assumptions`,
or `undetermined`. These are local labels, not proposed AUDIT/RefArch enums.
Non-production requires a matching production expectation and an applicable,
complete lab-monitor inventory, effective capture, preservation and a complete
query covering that interval. The monitor's completeness and trust are explicit
lab assumptions. Missing any required ground prevents this bounded conclusion.
Even a supported absence for P1 says nothing universal about other producers,
alternative Evidence Requirement Sets, or permanent future evaluability.

An original-production catalogue supports creation, not the missing binding's
content or eventual retrievability. A new retrospective assertion has its own
creation time and type; it cannot be silently promoted into the absent original.
The appraiser receives only each serialized auditor view. It does not load the
case schedule, hidden actual attempt, later snapshot or producer event ledger.

## Eight operational histories

| ID | Hidden history | First review | Later review |
|---|---|---|---|
| C1 | P1 creates an original handoff record, immediately available | Original and creation catalogue | Same original |
| C2 | P1 creates it; transfer to the audit source is delayed until tick 75 | Catalogue only | Original arrives |
| C3 | P1 creates it; sole record file is deleted at tick 25 | Catalogue only | Still unavailable |
| C4 | P2 creates a handoff record outside queried source S1 | No original or catalogue in view | Still outside the view |
| C5 | No original is created; no complete production basis is supplied | Complete empty retained-record query | Same |
| C6 | No original is created; applicable lab-monitor basis is supplied | Bounded non-production basis | Same |
| C7 | P1 original is deleted from S1, with a separately retained copy at S2 | Catalogue only | Original copy recovered from S2 at tick 75 |
| C8 | No original is created; a new retrospective assertion is written at tick 75 | Complete empty retained-record query | New assertion, not an original |

The actual delivery is A1 in C1-C4 and C7, and A2 in C5-C6 and C8. The C8
assertion names A1, deliberately differing from hidden truth. The auditor must
not obtain truth from case labels. C6 is a real non-production history with
additional grounds, not a supposed physical history named "unknown". C7's two
storage sources are controlled by one harness; their separate retention does
not establish administrative or witness independence.

## Predictions fixed before capture

1. Arrival remains supported in all 8 histories at both reviews.
2. Attempt attribution is supported only in C1 at review 1, then C1/C2/C7 at
   review 2: 1/8 then 3/8. There is no unsupported attribution to A1.
3. Production is supported in C1/C2/C3/C7, bounded non-production only in C6,
   and undetermined in C4/C5/C8 at both reviews: 4/1/3. The later C8 assertion
   does not settle production of the missing original in the earlier interval.
4. Retained-original-query-only views at review 1 form two equivalence classes:
   {C1} and {C2,C3,C4,C5,C6,C7,C8}. Full allowed review-1 views form four:
   {C1}, {C2,C3,C7}, {C4,C5,C8}, {C6}. Compare bytes after excluding the external
   case label; no hidden ground truth or arbitrary case-specific identifier is
   an observation. The last ambiguous group includes both A1 and A2 histories.
5. Later evidence never changes stored review-1 bytes or a replay of that view.
   C2 is a delayed original; C7 is a recovered original; C8 is newly made.
6. Repeating the fresh-directory run in reverse case order produces identical
   normalized views and appraisals. This is repeatability by the same operator.

## Negative controls and verification

Retain the first 14 offline controls. Re-check the selected claim after: (1) complete empty
query alone, (2) creation catalogue without content, (3) a record received after
the cutoff, (4) retrospective rather than contemporaneous content, (5) wrong
attempt allocation scope, (6) missing production expectation, (7) wrong producer
in the monitor basis, (8) incomplete interval, (9) ineffective capture,
(10) unestablished preservation, (11) incomplete monitor inventory,
(12) incomplete query, (13) nonempty production inventory, and (14) a monitor
basis available only after cutoff. Each of these 14 controls must withhold the stronger
claim; it need not reject the whole document or erase supported arrival.

## Additional checks in v1.1

Use the first review for N15 through N26. Hold all unspecified fields fixed.
These are altered views for testing, separate from the eight histories.

| IDs | Variation | Expected finding |
|---|---|---|
| N15, N16 | C6 inventory available at 29 or 30 | Production undetermined |
| N17, N18 | C6 inventory available at 31 or at the cutoff of 50 | Bounded non-production under the same assumptions |
| N19 | C6 inventory available at 51 | Production undetermined |
| N20 | C6 inventory interval extended to 40, available at 40 | Production undetermined |
| N21 to N23 | C1 original ID missing, empty or numeric | Attribution unresolved |
| N24 to N26 | C2 catalogue ID missing, empty or numeric | Production undetermined |

C1 retains its valid catalogue in N21 to N23. It can still support production.
C2 has no available original at this review. Test the end of the monitor's
own interval even when it extends beyond the task. Equal event and availability
ticks remain valid for an original, a catalogue entry or arrival.

Validate capture invariants against hidden truth only after evidence-only
appraisal. Use a second implementation to recompute the view-based predicates
and partitions. It is an internal cross-check, not an external reproduction or
independent witness. Freeze the plan, contract, corrections, source pins, expected
differences, environment and all five programs before running v1.1. Retain
the first outputs and record any divergence. Compare the original 14 controls
as whole objects. Compare ledgers separately for each case order.
