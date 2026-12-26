# Decision Receipts −12 to WEXP Core −02

**Revision 1 for review, November 29, 2026.** This replaces the empty −11 scaffold in PR #28. The November 25 four-case plan supplies C1–C4. C0 measures what the good pair supports using only the decision gate as the accepted boundary. C5 isolates the decision as proposed in the discussion. All six cases use this proposal's existing directory and profile registry. The expected results were derived from Core §§4, 6–8 and 12 before any Core appraiser run. They remain open to revision before freeze.

## Revision 2 for review — December 13, 2026

This revision makes the [C4 input condition](#c4-ingress-and-short-circuit) explicit in the mapping and the [expectations table](#pre-run-expectations). The `mapping-1` profile and all six input and expectation pairs remain unchanged.

## Revision 3 for review — December 15, 2026

This revision separates the Case 3 checks from the deployment premise in C0/C1. It retains Revision 2's C4 input condition and C5's separate decision-only appraisal. The `mapping-1` profile, source pins and all six input and expectation pairs are unchanged.

## Revision 4 for review — December 16, 2026

This revision explains [why C2 has no supported claims](#why-c2-has-no-supported-claims) despite a successful Case 3 check. The `mapping-1` profile, source pins and all six input and expectation pairs are unchanged.

## Source premises and exact target

The source replay used the bundled verifier, externally selected A.1 keys, expected maker `gate-1`, expected executor `forge:agent-42-bot`, audience `observer-1`, nonce `dec-0003`, verification time `2026-10-15T09:11:00Z` and the supplied effect bytes e3. Appendix A.3 supplies no action bytes.

C0–C3 use the same V3-decision and V3-good pair. Under −12 §§3.2–3.4, the decision records a pre-action `ALLOW` signed by `gate-1` for the committed action. A.1 permits the outcome signer's distinct key to attest the expected executor id `forge:agent-42-bot`. The outcome's `decisionRef.sha256` matches the decision payload root and `requestedActionDigest` matches the decision's `parametersDigest`. The SHA-256 of `e3` matches `effectDigest.sha256`. These checks do not establish where the outcome signer stood (§3.6). The audience label `observer-1` does not establish placement either.

In C4 the pair (V3-decision with V3-bad) passes signature and structure checks and fails §3.4 step 4. Details and commands are in [SOURCE-CHECKS.md](SOURCE-CHECKS.md).

All cases appraise the proposed Git write with the committed arguments under **this exact decision**. This is an existential execution claim where execution is asserted. It does not distinguish repeated writes under one decision, prove exactly-once execution, or identify a unique physical occurrence. Neither the two files together nor an outcome id defines the action.

The local target representation is the prefix `dr-v3:sha256:` followed by lower-case SHA-256 of the UTF-8 compact JSON array below, with no whitespace or terminal newline. The strings compare exactly. There is no URL, case or Unicode normalization. The root and arguments commitment each encode the SHA-256 algorithm and its 32-byte digest. When building the target, derive the coordinates from the checked decision. Before merging findings compare all coordinates and the construction revision. A failed digest comparison leaves the finding scoped to this same top-level target, with a non-passing binding.

```json
["decision-scoped-action/1","sha256:6dbf32aa17c9f4bae17fe423e063ea472aa14f556a320383267e6cd2c43057f4","github.conversationComment","write","https://git.example/acme/widgets/pull/7","sha256:9165c850b7e03cd59578efa1769be74c5386cff5ce96df6b59e25d38ad6f88b4"]
```

The resulting digest is `4d1cc68ad8664f1254ba13cf27c768aa654bd56c8f8e3f2036983f6e7a41d1dd`. Decision and outcome ids, trace ids, timestamps, signer labels and DSSE keyid cannot replace these checks. The old −11 root would denote a different committed decision. [FIELDS.md](FIELDS.md) records the differences.

## Applied profile and trust contexts

`wexp-work/interop/gruszka-decision-receipts-v3-001/mapping-1` binds the rules in this document and the registry in [profiles.json](profiles.json). A normative change to the reviewed/frozen meaning needs a new revision. The input's `evaluated_at` is the simulated A.3 replay instant. The file and source-verifier checks were performed on November 29. Key use is limited to the archive's public test policy.

| Trust configuration suffix after `dr12-A1/` | Evidence for the single boundary | Minimum grounding and usable ceiling |
|---|---|---|
| `report-only` (C0) | Both receipts are in scope and pass the −12 checks. Without the controlled-write premise, the decision gate is the only accepted boundary, so the expected ceiling remains `intent`. | Attributed, intent |
| `decision-only` (C5) | Same gate reading and §3.2 checks, with only the decision receipt supplied. | Attributed, intent |
| `attributed` (C1, C3, C4) | A.1 permits the outcome signer's key to attest the expected executor id. **Deployment premise.** The context assumes that the signer acts as a trusted observer on the controlled Git write path and reports status and effect bytes after the write. A.1 alone does not establish this premise. | Attributed, execution only if the boundary also binds to the target |
| `attested` (C2) | Same good pair and deployment premise as C1. C2 requires attestation of the observer's placement and control for the single boundary finding shared by all bases. The corpus supplies no such attestation. | Assessed grounding attributed, boundary status unsupported, no usable ceiling |

`mapping:observer-at-controlled-write-boundary` is a basis reference to the explicit hypothetical premise above. It is not a third artifact, a hardware attestation, or a claim by the source author. Even in C1/C3 a signed report that fails the separate execution predicate or exact-target comparison cannot support execution. C0 makes the effect of removing the premise visible. Each context id identifies one row; C1, C3 and C4 deliberately share the same context and policy.

## Claim-independent discovery and findings

The domain comprises the selected −12 receipt(s), the named test policy and replay inputs, and the explicit context premise where present. A.5's other examples and the separately stored action file are outside the supplied evidence domain. V1-good is read solely to diagnose the bad reference. The profile selects findings independently of which claim is asserted.

| Role | Predicate, basis and disposition |
|---|---|
| Observation | The authenticated gate records a decision event concerning the exact committed action. That signed report is direct evidence for observation, even when the reported action's execution has no support. |
| Intent | The accepted maker signed a pre-action ALLOW naming the action type, method, URI and parameter commitment. For this digest-defined target the commitment binds the arguments at the level asserted. This profile makes no claim about the actual parameter bytes being checked or the decision maker's authority. The maker's `notChecked` statement applies to this finding. |
| Invocation | The material contains no separate report of crossing an invocation boundary. The profile leaves the invocation predicate unassessed, supplies no invocation aggregate, and records the capability as `not-evaluated`. No case asserts invocation. |
| Execution | In C0–C3 the −12 Case 3 check passes with both target links, accepted identities and keys, the outcome signer's `executed` report and a matching digest for the supplied effect bytes `e3`. C1–C3 additionally assume that the observer reports this status and these bytes from a controlled Git write boundary after the write. |
| PROV | Discovery runs in all cases. The decision's snapshot and evaluation references describe its inputs. The outcomes carry a digest of effect bytes. None is a provenance trail semantically validated for this execution. No PROV aggregate is supplied. |
| IV | Discovery runs in all cases. A candidate must report separate verification of this exact base and target. To support IV it would also need separate administrative control over verifier appointments, operational independence of the evidence source, and technical independence from the subject's signing/control path. The two receipts describe a decision and an outcome, and contain no report of such re-verification. The IV aggregate is absent. Distinct ids and public keys remain descriptive. |
| Counter-evidence and composition | No separately submitted counter-evidence. The single `not-supplied` entry has empty affected claims, bases, reasons and limitations. The bad link is a positive-evidence binding defect. The profile checks that this is one target, with no chain composition requested, so there is no current composition gap. No inference about other records follows. |

In C0 the execution finding binds to the target, but the missing deployment premise leaves its semantic validation `unsupported` (`L-no-execution-bridge`). C4 stops at the failed link. C5 uses the §3.2 decision checks to appraise `intent` at the gate, with no outcome or execution aggregate. Appendix A.3 gives the decision no result of its own. None of these cases establishes the truth, correctness or persistence of a reported effect.

For C3, the absence of an IV report after discovery yields `E_MISSING_REQUIRED_EVIDENCE`. A supplied IV candidate whose assessment was skipped would instead require its own scoped aggregate, a corresponding unperformed capability and `E_IV_NOT_EVALUATED`. A performed, failed independence assessment yields `E_INDEPENDENCE_NOT_ESTABLISHED`. Neither alternative describes the two-receipt input here.

### Why C2 has no supported claims

The same pair passes Decision Receipts −12 Case 3 in C1 and C2. The outcome signer reports `executed`. The check leaves the signer's position open (§3.6). Both contexts assume that the observer reports from the controlled Git write path after the write.

Core −02 §6 gives each input one aggregated boundary finding. Under §§7 and 8.1, **every base** needs that finding to be supported and bound to the same target in the same context, with a ceiling that admits the base. C1 accepts attribution under the deployment premise. Even its [support entry for intent](expectations/C1-attributed.json) includes the observer premise through the shared boundary finding.

In the [C2 input](inputs/C2-attested.json), `observation`, `intent` and `execution` each pass their own target-binding and semantic checks. The boundary also binds to the target. C2 additionally requires evidence attesting the observer's placement and control. The available grounding remains `attributed`, so the mapping records `boundary_finding.status=unsupported`. This leaves no usable ceiling and no supported base. The [C2 expectation](expectations/C2-attested.json) therefore records `downgrade`, an empty supported set, `boundary_ceiling=null` and `E_BOUNDARY_NOT_SUPPORTED` with no evaluation gap (§§8.2, 8.5 and 8.6).

C0 accepts the decision gate as its boundary and therefore retains `observation` and `intent` on the same pair. Switching to the gate for those two bases would change the context of C2.

### C4 ingress and short-circuit

The adapter for this case retains independently parseable, authenticated material after a safely evaluated source mismatch. Decision and outcome remain available, including their original digests and the outcome's independently selected public key. The literal executor id is permitted under that key by the pinned policy. Comparing that id and the two configured keys in the mapper is distinct from claiming the source verifier reached §3.4 step 5.
A complete, valid logical input exists for C4 exactly when both authenticated records are preserved with their original digests and the failed `decisionRef` comparison is carried into the input as the evaluated negative target binding.
When both conditions hold, the expected verdict is `downgrade` with no supported claim. If either condition fails, there is no C4 input and no C4 result.

In the [complete C4 input](inputs/C4-wrong-decision.json), `basis_refs` identify both records by their original envelope digests. The outcome's `decisionRef` names the V1-good payload root instead of the V3 decision payload root.
The boundary finding and execution aggregate both record `target_binding=unsupported` for the same V3 target. The boundary passes the attribution threshold (`status=supported`), but the failed binding leaves **no usable ceiling** despite the input value `ceiling_base=execution`.
The profile deliberately skips the subsequent execution semantic assessment after this failure (`semantic_validation=not-evaluated`). The [C4 expectation](expectations/C4-wrong-decision.json) records the binding reason once and a single structured gap for the skipped assessment.
There is no fallback to the decision's intent inside the pair appraisal. C5 is a new appraisal context for the same action with a separately justified decision-making boundary.

An adapter that returns only a Boolean source failure supplies no such input. It cannot form a complete, valid logical input, stops upstream and produces **no Core appraisal**. No Core verdict, including `reject`, is assigned.
An adapter that actually evaluates remaining semantics under separate premises must describe the work performed and may have a different gap. These readings are available for review in [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md).

## Pre-run expectations

All listed bases are bare claims. Braces indicate the entire supported set. The asserted claim's exact membership determines acceptance here because there is no blocking counter-evidence. The expected support relation in each nonempty case compares its maximal claim with the assertion.

| Case | Asserted | Verdict | Supported set / maximal claim | Usable ceiling | Reasons / gaps |
|---|---|---|---|---|---|
| C0 receipts only | execution | downgrade | {observation, intent} / intent (below) | intent | `E_BASE_EXCEEDS_BOUNDARY`, `E_EXACT_CLAIM_NOT_SUPPORTED` / none |
| C1 attributed | execution | accept | {observation, intent, execution} / execution (equal) | execution | none |
| C2 attested required | execution | downgrade | ∅ / none | unavailable | `E_BOUNDARY_NOT_SUPPORTED` / none |
| C3 IV | execution + IV | downgrade | {observation, intent, execution} / execution (below) | execution | `E_MISSING_REQUIRED_EVIDENCE` / none |
| C4 wrong decision | execution | downgrade (complete input only, otherwise no appraisal) | ∅ / none | unavailable | `E_EVIDENCE_NOT_BOUND` / `E_BASE_NOT_EVALUATED` |
| C5 decision alone | intent | accept | {observation, intent} / intent (equal) | intent | none |

**C2.** Case 3 passes, but the pair lacks the attestation required for the [boundary finding shared by all bases](#why-c2-has-no-supported-claims). Even the positive observation and intent findings therefore yield no supported claim in C2. C0 assesses the same pair at the decision gate separately.

All C4 result columns apply only to the [complete input](#c4-ingress-and-short-circuit). Without it there is no §8.5 object, so even the empty supported set, null ceiling and diagnostics do not apply.

The [six expected result files](expectations/) are full §8.5 objects. Their [paired inputs](inputs/) use the existing repository JSON harness. Unavailable is JSON null. For every supported claim the entry takes the union of its boundary and base basis references and limitations. No qualifiers pass in these cases. The output also retains the applicable inherited limitations, exact target, assertion, scope, context, all descriptive relations and the counter-evidence entry. In C2 and C4 the grounding remains attributed while the ceiling is null. The C4 gap carries the execution aggregate's basis and limitations and affects only the assertion. Unasserted, unexercised invocation creates no diagnostic here.

## Stable tokens and references

Basis and limitation atoms are ordered pairs of the profile id and the local string. Member references use an archive-relative path, `@sha256:` and the full digest of the exact −12 file. The sole non-file basis is the explicit deployment premise. Endpoint atoms use the role prefix and exact id or Ed25519 key in standard padded base64. No case folding, aliasing or URI rewriting is allowed. Set order is immaterial. Each descriptive relation compares all six Core §6.1 components.

| Relation | Direction and meaning |
|---|---|
| `declared-actor-id-distinct` | From the declared maker id to the declared executor id, literal strings differ. |
| `expected-public-key-distinct` | From the configured decision key to the configured outcome key, decoded public-key bytes differ. |
| `policy-permits-executor-attestation` | From the expected outcome key to the declared executor id, A.1 permits that key to attest this id. |

These are pair comparisons. C5 includes no outcome and emits no relations. Relation limitations are retained on the relevant relations. The following limitation atoms locate every constraint in the proposed fixture.

| Limitation (after `L-`) | Meaning |
|---|---|
| `test-keys`, `decision-scoped-not-unique-occurrence` | Test-only identity policy. Repeated writes under the same decision are indistinguishable. |
| `gate-report-only`, `recorded-decision-event` | The decision gate can evidence its reported decision. Observation concerns that recorded event. |
| `arguments-by-commitment`, `maker-notChecked-content` | A.3 supplied no action bytes. The maker disclaims judging truth of the approved text. |
| `observer-placement-assumed`, `boundary-control-unattested` | The execution boundary comes from the stated deployment premise and attribution. Control/placement lack independent attestation. |
| `executed-is-a-report`, `no-durable-effect`, `no-execution-bridge` | The outcome reports execution. The digest of e3 does not establish persistence. In C0 there is no premise associating the signer with the controlled write path. |
| `stopped-at-outcome-binding` | No subsequent execution semantics check for this target was performed in C4. |
| `labels-only`, `no-controller-assessment`, `permission-only` | Literal ids, unequal expected key bytes, and the test policy's permission are the exact descriptive facts. |
