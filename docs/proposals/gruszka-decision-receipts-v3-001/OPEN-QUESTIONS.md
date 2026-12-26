# Review disposition and remaining questions

## Replies received — recorded December 9, 2026

The source author [replied on December 2](https://github.com/WEXP-dev/interop-test-lab/issues/43#issuecomment-7357232742) after reading the proposal at `e5f609e9f4d9ab0ebcddbccacbf33dd8d897cea3` against Decision Receipts −12. The AER-1-side reviewer [answered later that day](https://github.com/WEXP-dev/interop-test-lab/issues/43#issuecomment-7360372450). These replies supersede this file's earlier statement that no answer had been recorded. They concern source provenance and the mapping; they are not a completed-run result or attribution agreement.

| Question from the November 29 revision | Answer received | Disposition |
|---|---|---|
| Which exact −11 bytes supported the external V3-bad recomputation? | The source author confirmed the same archive, manifest and 1,430 entries, including the three Figure 3 receipts. | The historical file-identity question is answered. Retain the original pins and historical report; do not ask for the same confirmation again. |
| Were the −12 byte changes and source-step readings correct? | The source author checked this head against −12, agreed the archive comparison and changed roots, recomputed the target digest and confirmed the checked readings of §§3.2, 3.4, 3.6 and 3.10. | Retain the exact −12 composition for this trial. This answer does not cover a later draft revision. |
| Does policyBoundary establish an observed or controlled deployment boundary? | The source author agreed it is a signed description; form and expected maker identity are checked. | Carry it as the signer's statement. It does not establish observer placement, boundary control or the truth of a reported effect. |
| Does intent survive a failed outcome link inside this pair appraisal? | Both replies prefer requiring the outcome binding for the pair and appraising the decision separately as C5. The source author identifies this as a mapping decision. | With a complete C4 input, expect no supported base and no usable ceiling. Otherwise there is no C4 appraisal. C5 is a separate appraisal of the same action at the decision gate. |
| Is this ready to freeze? | The replies offer a reading of the next mapping revision before freeze. | Keep that review step. No freeze, Core run, final result-row agreement or naming consent is recorded by these replies. |

## Version decision

This is a historical **Decision Receipts −12 / Core −02** trial. Decision Receipts
[−14](https://datatracker.ietf.org/doc/html/draft-gruszka-audit-decision-receipts-14)
is dated December 4 and was current when this status was checked on December 9.
The existence of −14 is recorded as provenance, not as a semantic delta review.
No −14 text, vector, verifier or binding is substituted into SOURCE-PINS.json or
the six cases. A claim about −14 would require its own exact source comparison,
mapping review and expectations.

## Experimental premises retained for review

The following are already explicit in MAPPING.md. Choosing them defines a bounded
test condition; it does not establish that a real deployment satisfies them.
This status update changes no normalized input or expected result.

| Premise or adapter choice | Scope of the test | What would require a different case or further evidence |
|---|---|---|
| Exact target | The action type, method, URI and parameter commitment under this one decision; execution is existential. Repeated occurrences are indistinguishable. | A unique occurrence or actual parameter-byte claim needs an additional validated binding. It cannot inherit C1's expected support. |
| Decision-report boundary, C0/C5 | The configured context accepts the authenticated gate's signed report as evidence at its decision-making boundary, with an intent ceiling. | A context requiring actual action bytes or other boundary evidence needs its own findings and expectation. A.3 has no standalone Case 3 decision verdict. |
| Controlled-write observer, C1–C4 | An explicitly hypothetical observer placement/control premise. C1/C3 accept attributed grounding; C2 requires attestation that the supplied corpus does not contain. | Reporting a real observer at that boundary would require evidence beyond the receipt and A.1 policy. The source author need not assert a real deployment for this conditional fixture. |
| [C4 input condition](MAPPING.md#c4-ingress-and-short-circuit) | C4 has a complete, valid input exactly when the adapter preserves both authenticated records with their original digests and carries the failed `decisionRef` comparison into the input as the evaluated negative target binding. Only then do we expect `downgrade` with no supported claim. | If either condition fails, including when the adapter returns only a Boolean failure, there is no C4 input or Core appraisal. An executable adapter would have to demonstrate what it preserved and which checks it performed. |
| IV/PROV domain | Discovery over these selected receipts finds no separate IV report or validated execution-provenance trail. Distinct keys and ids remain descriptive. | A supplied but unassessed report, a failed independence assessment or a larger evidence domain needs separate inputs and diagnostics. |

## C4 clarification for review — December 13, 2026

On December 12, the participating reviewer expressed readiness to freeze
once the C4 input condition was explicit.
Revision 2 states it in the mapping and the [table](MAPPING.md#pre-run-expectations).
This condition applies only to C4 under the stated mapping premises. The C4
files describe the complete input, with a failed binding check and a skipped
execution assessment. C5 assesses the decision alone. Intent cannot serve as
a fallback inside C4.

The static review covered the exact target, the C4 input and all twenty
components of each of the six expectations. The clarification leaves the
normalized inputs, expected objects and source pins unchanged. No Core
appraisal result is claimed.

## C0/C1 clarification for review — December 15, 2026

On December 14 the source author asked for a clearer distinction between
checks on the outcome signer's report and the assumed position of the observer.
[Revision 3](MAPPING.md#claim-independent-discovery-and-findings) separates
these in the Execution row. The same pair passes Case 3 in C0 and C1.
C0 accepts only the decision gate and retains an `intent` ceiling. C1 adds
the controlled-write premise and accepts attributed grounding. The premise
is external to the receipts. The review does not attest to a deployment.

## C2 clarification for review — December 16, 2026

Why are observation and intent absent from the supported set in C2
even though Case 3 passes? [Revision 4](MAPPING.md#why-c2-has-no-supported-claims)
distinguishes the three positive base findings from the single boundary
finding required for all of them. C2 requires attestation of observer
placement and control. The available attribution is insufficient for that
finding. C0 assesses the same pair at the decision gate separately.

This clarification preserves the six inputs and expectations, the source
pins and the `mapping-1` profile. It remains open for review before freeze.

## Still required before freeze

1. Give both reviewers the combined wording for a final read. Record any
   corrections and their disposition. The comments on the earlier text do
   not establish agreement on the combined revision or a completed result.
2. If a reading or premise changes, revise the mapping, affected inputs and
   expectations before freeze. If they do not change, retain their current
   bytes and record that disposition.

After review, freeze the selected files in their own commit before any Core
appraiser runs. The result row and attribution are agreed at the later result
stage; the draft RESULT-ROW.json remains unnamed and has no run summary.
