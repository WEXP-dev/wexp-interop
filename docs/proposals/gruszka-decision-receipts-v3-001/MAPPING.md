# Decision Receipts −12 to WEXP Core −02

**Revision 1 for review, November 29, 2026.** This replaces the empty −11 scaffold in PR #28. The November 25 four-case plan supplies C1–C4. C0 measures what the good pair supports using only the decision gate as the accepted boundary. C5 isolates the decision as proposed in the discussion. All six cases use this proposal's existing directory and profile registry. The expected results were derived from Core §§4, 6–8 and 12 before any Core appraiser run. They remain open to revision before freeze.

## Source premises and exact target

The source replay used the bundled verifier, externally selected A.1 keys, expected maker `gate-1`, expected executor `forge:agent-42-bot`, audience `observer-1`, nonce `dec-0003`, verification time `2026-10-15T09:11:00Z` and the supplied effect bytes e3. Appendix A.3 supplies no action bytes. A good pair passes the ordered Case 3 procedure. A bad pair passes signature and structure checks and fails §3.4 step 4. Details and commands are in [SOURCE-CHECKS.md](SOURCE-CHECKS.md).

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
| `report-only` (C0) | Authenticated decision and test policy identify the decision-making gate. The good outcome is also in the material domain. This context accepts the gate's signed decision report as evidence at its decision-making boundary. | Attributed, intent |
| `decision-only` (C5) | Same gate reading and §3.2 checks, with only the decision receipt supplied. | Attributed, intent |
| `attributed` (C1, C3, C4) | **Hypothetical deployment premise:** for this test operation the trusted observer reports executed status and effect bytes from a controlled Git-write boundary after the write. A.1 permits its key to speak for the expected executor. A.1 alone does not establish the deployment premise. | Attributed, execution only if the boundary also binds to the target |
| `attested` (C2) | Same good pair and deployment premise as C1. This context additionally requires evidence attesting the observer's placement and control. The corpus supplies none. | Assessed grounding attributed, boundary status unsupported, no usable ceiling |

`mapping:observer-at-controlled-write-boundary` is a basis reference to the explicit hypothetical premise above. It is not a third artifact, a hardware attestation, or a claim by the source author. Even in C1/C3 a signed report that fails the separate execution predicate or exact-target comparison cannot support execution. C0 makes the effect of removing the premise visible. Each context id identifies one row; C1, C3 and C4 deliberately share the same context and policy.

## Claim-independent discovery and findings

The domain comprises the selected −12 receipt(s), the named test policy and replay inputs, and the explicit context premise where present. A.5's other examples and the separately stored action file are outside the supplied evidence domain. V1-good is read solely to diagnose the bad reference. The profile selects findings independently of which claim is asserted.

| Role | Predicate, basis and disposition |
|---|---|
| Observation | The authenticated gate records a decision event concerning the exact committed action. That signed report is direct evidence for observation, even when the reported action's execution has no support. |
| Intent | The accepted maker signed a pre-action ALLOW naming the action type, method, URI and parameter commitment. For this digest-defined target the commitment binds the arguments at the level asserted. This profile makes no claim about the actual parameter bytes being checked or the decision maker's authority. The maker's `notChecked` statement applies to this finding. |
| Invocation | The material contains no separate report of crossing an invocation boundary. The profile leaves the invocation predicate unassessed, supplies no invocation aggregate, and records the capability as `not-evaluated`. No case asserts invocation. |
| Execution | C1–C3 require a passed Case 3 check, both target links, accepted source identity, executed status, the check against e3 and the explicit controlled-boundary premise. A.3 checks no action bytes. C0 tests the controlled-boundary requirement and fails it. C4 stops semantic assessment at the failed link. C5's decision-only domain yields no candidate execution aggregate. There is no claim about durable effect, truth or correctness. |
| PROV | Discovery runs in all cases. The decision's snapshot and evaluation references describe its inputs. The outcomes carry a digest of effect bytes. None is a provenance trail semantically validated for this execution. No PROV aggregate is supplied. |
| IV | Discovery runs in all cases. A candidate must report separate verification of this exact base and target. To support IV it would also need separate administrative control over verifier appointments, operational independence of the evidence source, and technical independence from the subject's signing/control path. The two receipts describe a decision and an outcome, and contain no report of such re-verification. The IV aggregate is absent. Distinct ids and public keys remain descriptive. |
| Counter-evidence and composition | No separately submitted counter-evidence. The single `not-supplied` entry has empty affected claims, bases, reasons and limitations. The bad link is a positive-evidence binding defect. The profile checks that this is one target, with no chain composition requested, so there is no current composition gap. No inference about other records follows. |

For C3, absence after discovery yields `E_MISSING_REQUIRED_EVIDENCE`. A supplied IV candidate whose assessment was skipped would instead require its own scoped aggregate, a corresponding unperformed capability and `E_IV_NOT_EVALUATED`. A performed, failed independence assessment yields `E_INDEPENDENCE_NOT_ESTABLISHED`. Neither alternative describes the two-receipt input here.

### C4 ingress and short-circuit

The adapter for this case retains independently parseable, authenticated material after a safely evaluated source mismatch. Decision and outcome remain available, including their original digests and the outcome's independently selected public key. The literal executor id is permitted under that key by the pinned policy. Comparing that id and the two configured keys in the mapper is distinct from claiming the source verifier reached §3.4 step 5.

The boundary's attribution threshold passes in this context. Its separate `target_binding` fails because the outcome names V1-good. Thus `status=supported` and an input ceiling of execution describe the threshold only in combination with the explicitly failed binding. There is **no usable ceiling** in the result. The execution aggregate also fails binding. The profile deliberately skips the subsequent execution semantic assessment after this failure (`semantic_validation=not-evaluated`). The binding reason is emitted once and the unperformed assessment supplies a structured gap. There is no fallback to the decision's intent inside the pair appraisal. C5 is a new appraisal context for the same action with a separately justified decision-making boundary.

An adapter that exposes only a Boolean source failure and cannot form a complete, valid logical input stops upstream and produces **no Core appraisal**. It would supply neither a fabricated Core reject nor the C4 result. An adapter that actually evaluates remaining semantics under separate premises must describe the work performed and may have a different gap. These readings are available for review in [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md).

## Pre-run expectations

All listed bases are bare claims. Braces indicate the entire supported set. The asserted claim's exact membership determines acceptance here because there is no blocking counter-evidence. The expected support relation in each nonempty case compares its maximal claim with the assertion.

| Case | Asserted | Verdict | Supported set / maximal claim | Usable ceiling | Reasons / gaps |
|---|---|---|---|---|---|
| C0 receipts only | execution | downgrade | {observation, intent} / intent (below) | intent | `E_BASE_EXCEEDS_BOUNDARY`, `E_EXACT_CLAIM_NOT_SUPPORTED` / none |
| C1 attributed | execution | accept | {observation, intent, execution} / execution (equal) | execution | none |
| C2 attested required | execution | downgrade | ∅ / none | unavailable | `E_BOUNDARY_NOT_SUPPORTED` / none |
| C3 IV | execution + IV | downgrade | {observation, intent, execution} / execution (below) | execution | `E_MISSING_REQUIRED_EVIDENCE` / none |
| C4 wrong decision | execution | downgrade | ∅ / none | unavailable | `E_EVIDENCE_NOT_BOUND` / `E_BASE_NOT_EVALUATED` |
| C5 decision alone | intent | accept | {observation, intent} / intent (equal) | intent | none |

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
