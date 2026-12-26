# SER -05 first-run comparison

**Evidence appraisal · 26 December 2026 · completed comparison**

Did a receiver built from SER -05 return the same verdicts and diagnostics as proofbundle 7.0.1 on a new set of inputs? [Konrad Gruszka reported full agreement](https://github.com/b7n0de/proofbundle/issues/613#issuecomment-8094993983) for all 200 first-run answers. His team compared the submitted output. They did not run the receiver for this challenge.

| Evidence | What it establishes |
| --- | --- |
| [29 November experiment](https://github.com/WEXP-dev/signed-evaluation-receipts-checker/blob/879cf459193b73b46a68e2346a30a3c3f9566294/docs/history/SER-05-experiment-2026-11-29.md) | The independent receiver matched 66 published examples. Expectations were visible during development. |
| [6 December external reproduction](https://github.com/WEXP-dev/signed-evaluation-receipts-checker/blob/aa54c8cd115514f69cba07b623ff075845973c4d/docs/reproductions/2026-12-06.md) | An external team ran the same receiver API. Its 66 cases count once. Four additional modifications are outside the total. |
| [Challenge and Appendix A confirmation](https://github.com/b7n0de/proofbundle/issues/613#issuecomment-8087050567) | The maintainer confirmed the 66 results and supplied 200 inputs for a separate comparison. |
| [First submission](https://github.com/b7n0de/proofbundle/issues/613#issuecomment-8093322452) | The submitter reported 67 PASS, 133 FAIL and no execution errors from [this receiver](https://github.com/WEXP-dev/signed-evaluation-receipts-checker/tree/879cf459193b73b46a68e2346a30a3c3f9566294) with adapter 1.0.0. |
| [Maintainer comparison](https://github.com/b7n0de/proofbundle/issues/613#issuecomment-8094993983) | Verdict, first failing step and detail matched on all 200 lines. The combined count is 266 matching results. |

## Scope of the evidence

The [report](https://github.com/b7n0de/proofbundle/issues/613) describes independent development, including assistance and prior exposure. That account is the source for the development history. The submission identifies the receiver and the separate challenge adapter. The maintainer confirmed the receiver revision and compared the answers. The only external execution described here was the earlier API reproduction on the published set and its four modifications.

We checked the input and uncompressed answer hashes against the submitted values. We did not execute either implementation for this appraisal. The conclusion assumes that the posted answers came from the reported run and that the maintainer used the stated reference version. The maintainer confirmed the comparison in the issue. Review of this write-up and endorsement of WEXP are unconfirmed. Attribution here identifies the authors of public records. No additional publication or naming permissions are inferred.

## Checking the record

Use the [source pins](sources.json) and the links above. Compare the input digest in the challenge with the one in the submission. For the output, hash the single `answers.jsonl` entry after extracting it from the linked ZIP. Compare its digest with the submitted digest. The implementation report records the development history and receiver version. The first submission identifies the challenge adapter.

The public record supports a report of agreement on these inputs. It relies on the maintainer's comparison with the private expectations. No independent reconstruction of those expectations or additional execution is claimed here. Later reuse of the answers is a known-answer regression check.

This review concerns SER -05. It evaluates no WEXP contract mapping and adds no experimental package to the WEXP catalog. The original data, code and comments remain at their sources under their respective terms. This review distributes only its own summary, links and identifiers.
