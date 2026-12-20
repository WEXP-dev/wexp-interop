# Clarification of the frozen input contract

Recorded after execution, 20 December 2026. No frozen source, input, prediction,
result or control was changed, and this clarification requires no new run.

The frozen INTERFACE.md says "Case labels are outside the appraiser's input."
Precisely, case labels are routing/output metadata in the `views.json` envelope
and are not used by the appraisal predicates. The command-line process reads
the envelope; the predicate function receives only the nested `view`. The
separate hidden-truth and event-ledger files are not input to appraisal.

In C7, S1 and S2 are separately retained storage locations controlled by the same
harness. Their separation is not evidence of administrative independence or an
independent observer. The reported reproduction and cross-check remain internal.

These clarifications correct descriptions of the method without editing its
frozen record. The final report and README should be read with this note.
