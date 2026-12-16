# V3 fields and bytes

The byte source for every row is the indicated revision's A.5 archive. The [comparison](SOURCE-COMPARISON.json) retains the literal values of all three decoded statements for both revisions, all six signature values, member paths, sizes and full SHA-256 digests. For each entry, `envelope` measures the exact DSSE file and `payload` measures the base64-decoded bytes as received. The latter digest is the receipt's content root. The subject digest covers the JCS predicate. These are three different hash inputs.

## What changed between −11 and −12

| V3 member | Envelope bytes −11 → −12 | Signed payload bytes −11 → −12 | Complete change to decoded Statement leaves |
|---|---:|---:|---|
| Decision | 2697 → 2689 | 1814 → 1807 | `predicate.policyBoundary.policyEngine` changes from `proofbundle-pilot/github-write` to `outbound-gate/git-write`. The subject predicate digest changes. |
| Good outcome | 1189 → 1189 | 682 → 682 | `predicate.decisionRef.sha256` changes to the new V3 decision root. The subject predicate digest changes. |
| Bad outcome | 1189 → 1189 | 682 → 682 | `predicate.decisionRef.sha256` changes to the new **V1-good** root. The subject predicate digest changes. |

In all three envelopes only the encoded payload and signature value change. The signed Statement type, `predicateType`, subject name, DSSE `payloadType`, key identifiers and expected public keys are stable across the two revisions. The signed V3 predicate types already have the §3.10 `signed-evidence.org/receipts/{decision,outcome}/v0.1` values in −11. The type migration was from −10 to −11. The −12 package's `from-11/changes_from_11.txt` explains the revision history. The same change of policy-engine string also changes V1-good. An unchanged `policyDigest` does not authenticate either engine's real deployment.

| Root or commitment | −11 SHA-256 | −12 SHA-256 |
|---|---|---|
| V3 decision payload = good decisionRef | `1c861eae90653eff1010991f8fb8b3fe441deb176d322f367553f07bc891f8cc` | `6dbf32aa17c9f4bae17fe423e063ea472aa14f556a320383267e6cd2c43057f4` |
| V1-good payload = bad decisionRef | `5fee565673553b8dfbc71a3ea21df340bd9af1b7db78d7ea427bc74cc3fcb4d0` | `2e08be4d82c086f229975c73dc8970c53cf844ebbf06782783698949bdb2f972` |
| Parameters = requestedActionDigest, both outcomes | `9165c850b7e03cd59578efa1769be74c5386cff5ce96df6b59e25d38ad6f88b4` | same |
| Supplied e3 bytes = effectDigest, both outcomes | `d3d824cf55168298c0f651244853ec9d9620ea09087abe899243ceb8f9df3a6d` | same |

Within each revision good and bad also differ in `outcomeId` (`out-0001` vs `out-0002`) and the derived subject name/digest, root and signature. No step compares the two outcome identifiers. The bad pair's first failure is solely the first comparison in §3.4 step 4. The separate comparison of the effect-file digest in the [byte report](SOURCE-COMPARISON.json) does not claim the failing verifier reached step 6.

## Disposition of the −12 members

Paths start at the decoded Statement unless labelled DSSE. Brackets identify array members. All values remain retrievable through their archive member. The Core input adds no source-specific top-level fields.

| Fields | Source use and Core treatment |
|---|---|
| DSSE `payloadType`, `payload`, `signatures[].sig`, `signatures[].keyid` | Decode and verify using the decision or outcome key selected externally by the A.1 policy. DSSE PAE binds payload type and payload. Keyid is retained as a label. The exact envelope digest locates supporting bytes. |
| `_type`, `predicateType`, `subject[].name`, `subject[].digest.sha256`, `predicate` | Source checks enforce the statement, role and subject rules. §3.10 checks the singleton subject digest against the predicate. Its subject name is carried but unchecked. The content root of the exact decision payload anchors the target. The subject name is no action-occurrence identifier. |
| `predicate.schemaVersion` | Source member checks. The receipt schema version and Core semantics version have separate meanings. |
| Decision `decisionId`, `decisionType`, `decision.verdict`, `decision.reasonCodes[]` | ALLOW and the signed decision descriptor evidence a specific decision for intent. The code names the maker's rationale. The id labels a receipt and the test supplies its expected nonce separately. |
| `agent.id`, `principal.id`, `decisionMaker.id` | Preserve all as source claims. §3.2 checks the maker against the expected identity bound by policy. V3 supplies no approver authentication or independent evidence of principal/agent authority. |
| `proposedAction.actionType`, `method`, `target.uri`, `parametersDigest.sha256`, `target.name` | The first four are coordinates of the committed action. The name is a retained display label. No action bytes are supplied in A.3. The decision binds the argument commitment, and the outcome's matching reference is checked. |
| `decidedAt`, `validity.expiresAt`, `audience[]`, `nonce` | §3.2 uses the specified replay time and expected audience and nonce. No independent clock, uniqueness, consumption or enforcement finding follows. |
| `policyBoundary.policyEngine`, `policyId`, `policyDigest.sha256`, `bundleRevision`, `decisionPath` | Signed decision-policy description. It helps identify the reporting gate. It does not declare who controls the execution boundary. |
| `inputSnapshot[].name`, `mediaType`, `digest.sha256`; `evidenceRefs[].relation`, `digest.sha256` | Commitments to inputs/evaluation references named by the decision. No validated provenance of execution or independent verification of that execution is supplied. |
| `notChecked[].field`, `reason`, `impact` | Source statement about content/truth of the approved text. Preserve the three strings in the byte report and attach `L-maker-notChecked-content` to intent. No reason or Core gap is created by the maker's statement. |
| `decisionChangeConditions[].conditionType`, `description`; `traceContext.traceId`, `parentId`; `privacy.rawInputsIncluded` | Descriptive source metadata, retained. No re-evaluation, chain or privacy finding is made. Trace labels do not bind the exact target. |
| Outcome `outcomeId`, `decisionRef.sha256`, `requestedActionDigest.sha256` | The id is retained and uncompared for exact binding. The two digest links are separately compared with the selected decision. A failed link remains scoped to the selected top-level target. |
| `executor.id`, `performedAt`, `status`, `effectDigest.sha256` | The good pair checks the policy-permitted id, time window, executed status and supplied effect bytes. The outcome is an attributed report under the test policy. Its use for an execution finding requires the extra premise in MAPPING.md. Bad stops before identity/separation, effect and time steps. |

The comparison sidecar records decoded source data. Each archive digest authenticates the selected file bytes relative to the pin. The source signature verdicts come from the separate source replay. Recorder relations carry literal id inequality, configured key inequality and a policy permission. None alone supplies the IV qualifier.
