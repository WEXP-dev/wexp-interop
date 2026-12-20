# Decision Receipts −12, V3 mapping to WEXP Core −02

**Track: open. Status: PROPOSAL, not a published package.** The mapping, the expectations, the runs and the result are public. The result row and the attribution are agreed with the author of the external format before anything here is described as a result. Nothing here states that the external format conforms or does not conform to WEXP Core.

Opened from interoperability check [WEXP-dev/interop-test-lab#43](https://github.com/WEXP-dev/interop-test-lab/issues/43).


The six proposed cases and their expected results are in [MAPPING.md](MAPPING.md). Each expected result has all twenty Core §8.5 components. No freeze or Core run has taken place. [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md) records the December 2 replies, the retained experimental premises and the remaining review before freeze. [FIELDS.md](FIELDS.md) accounts for the source fields and byte changes.

## Version and review status — December 9, 2026

This trial retains Decision Receipts −12 and its exact A.5 archive in
[SOURCE-PINS.json](SOURCE-PINS.json). The source author reviewed this composition at
`e5f609e9f4d9ab0ebcddbccacbf33dd8d897cea3` against −12 on December 2.
The current draft is [−14](https://datatracker.ietf.org/doc/html/draft-gruszka-audit-decision-receipts-14),
dated December 4. This proposal does not claim a −12/−14 semantic comparison or a
result for −14; migration would need its own source review, pins and expectations.

The replies confirm the historical bytes and prefer the outcome-dependent boundary
for the pair, with the decision appraised separately as C5. The controlled-write
observer in C1–C4 remains an explicit hypothetical premise, not a deployment fact
established by a receipt or by that review. The target remains decision-scoped and
existential, not a unique physical occurrence. These choices are already stated in
MAPPING.md; the six inputs, expectations and source pins are unchanged by this
status update.

The December 2 exchange provides for a reading of the next revision before freeze.
That review remains the next step. Mapping feedback is separate from agreement to a completed result
row and attribution; RESULT-ROW.json remains an unnamed draft with no run summary.

[Source checks](SOURCE-CHECKS.md) give the November 24 historical record, the November 29 byte comparison and the source verifier commands. The source verifier and the Core appraisers have separate roles.

## Steps, in order

1. **Pinned bytes.** [SOURCE-PINS.json](SOURCE-PINS.json) names the exact public files and
   Internet-Draft revisions this proposal refers to, with SHA-256 and size, and the revisions of both
   appraisers. It is part of the freeze.
2. **Mapping and expectations.** [FIELDS.md](FIELDS.md) lists the fields of the pinned files, with
   nothing decided about them. [MAPPING.md](MAPPING.md) says how the external record maps to a
   normalized Core-02 input. `inputs/<case>.json` holds `{"id": ..., "input": ...}` and
   `expectations/<case>.json` holds `{"id": ..., "expected": ...}` with all twenty result components.
   Corrections go in as a new revision section of MAPPING.md.
3. **Review before freeze.** Incorporate the replies recorded in OPEN-QUESTIONS.md,
   let the reviewers read this revision as agreed on December 2, and record the
   disposition of any corrections. No deployment evidence is asserted by choosing
   a hypothetical input premise. Do not treat mapping agreement as result-row agreement.
4. **Freeze.** After that review, `python3 -B scripts/proposals/freeze_proposal.py freeze docs/proposals/gruszka-decision-receipts-v3-001` writes
   FREEZE.json. Commit it before any appraiser runs.
5. **Run.** First check the committed freeze with `python3 -B scripts/proposals/freeze_proposal.py check docs/proposals/gruszka-decision-receipts-v3-001 --git`.
   Then `python3 -B scripts/proposals/run_proposal.py docs/proposals/gruszka-decision-receipts-v3-001 --wexp-ref <checkout>
   --wexp-check <checkout> --write` runs both appraisers and writes `evidence/`. Commit it after the
   freeze. A difference from an expectation is recorded as it is; expectations are not edited after a run.

6. **Result row.** [RESULT-ROW.json](RESULT-ROW.json) says what was examined, who initiated the check
   and how that is known, and whether the author of the format agreed the row. It starts as a draft
   that names nobody. `python3 -B scripts/proposals/result_table.py` rebuilds the results page from it.

## Corrections

You do not need to edit anything. Corrections to the mapping, the inputs or the expectations are
welcome in the pull request, in any form, from anyone who has read the pinned material. They go in as
a new revision section of MAPPING.md before the freeze.

Naming and agreement of the result row are separate steps. They are asked directly, at the result-row
stage, of the person concerned, and nobody is named before they confirm it.

Both appraisers are operated by one person. A run here is not an independent reproduction.
