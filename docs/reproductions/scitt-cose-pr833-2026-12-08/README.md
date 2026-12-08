# SCITT/COSE clock correction and boundary replay

Study date: 8 December 2026. Record ID: `SCITT-COSE-CLOCK-FIX-20261208-001`.

**The clock contradiction reported in Issue 821 is corrected at the pinned PR 833 head. Zhao's unchanged reader matches all 28 corrected corpus members. A separate signed boundary control still shows that this reader accepts `exp == verificationTime`, contrary to the profile's zero-leeway expiry rule.** These are separate findings.

This is a directed, non-blind local evidence appraisal. It supplements the
[historical r12 record](https://github.com/WEXP-dev/wexp-interop/blob/8dcb8965355cb891072f232dd0371273939cafc1/docs/reproductions/zhao-r12-2026-12-04/README.md)
and its
[expiry review](https://github.com/WEXP-dev/wexp-interop/blob/8dcb8965355cb891072f232dd0371273939cafc1/docs/reproductions/zhao-r12-2026-12-04/expiry/EXPIRY-REVIEW.md).
The earlier results remain statements about their original bytes. This record
does not replace them or enter the completed WEXP interoperability catalog.
The historical directory has a separate
[dated follow-up pointer](../zhao-r12-2026-12-04/FOLLOWUP-2026-12-08.md);
its original README, manifest and saved evidence remain byte-for-byte intact.

## Question and exact inputs

Do the corrected fixture bytes support the intended temporal predicates at each
fixture's declared verification time, preserve the scenario correspondence, and
reproduce with the supplied reader? Does that agreement extend to equality at
the time boundaries?

| Input | Pinned commit | Role |
|---|---|---|
| agent-evidence-vectors v0.39.0 | `87eae0bddf217e242c1d85c25c6271c5725f819f` | Historical 27-member corpus |
| agent-evidence-vectors v0.40.0 | `67bf0158810bd224f50f9d6ee4689d8ea3ce2e6f` | Same 27 fixture bytes and manifest |
| agent-evidence-vectors pre-fix main snapshot | `ec9ff76cfdad65390be2d28eb57b45a0b7db9681` | 28 members, including odd-tree-right-edge |
| agent-evidence-vectors PR 833 | `f235c9ec06b0fd8f4bff1504e412e787865809ee` | Corrected 28-member corpus and upstream checks |
| lgd-passport reader | `0dc0f3213f2a611b9c35afa8ca796adfefa50281` | Unmodified `interop/scitt_cose_reader.py` by Xinghua Zhao |

The corrected manifest SHA-256 is
`91f04087d274640ff820e091af861dd4c75ae7ad61c57ed0ac627b1c7ba8244a`;
its `corpusDigest` is
`2930066c05045601b7a3702d3bd8c058ca798f7a82ecdae7dc99b04ae98f81dd`.
The reader file SHA-256 is
`0ffa222e2cf07a8136e9448fa1d62264b414239ec7fce043870d75f27be7b2a5`.
See [SOURCE-PINS.json](SOURCE-PINS.json) for direct source links and
[the per-file source inventory](evidence/analysis/source-pins.json).

These identifiers describe a PR checkout, not a released corrected version.
At the recorded GitHub check on 8 December 2026 at 19:25:13 UTC, PR 833 was open
and unmerged. Batch PR 855 had closed unmerged at 17:59:58 UTC; replacement
batch 862 did not list PR 833. This is historical integration status, not an
assertion that the status remains unchanged when this record is read.

## Relationship to the earlier investigation

The [original byte-level comment](https://github.com/probityai/agent-evidence-vectors/issues/821#issuecomment-7420521569)
identified a one-day offset shared by the generator and checker. It established
that the expired predicate was unsupported at the fixture's own clock; it did
not independently establish the whole input's validity or its inclusion proof.
[Zhao accepted that causal correction](https://github.com/probityai/agent-evidence-vectors/issues/821#issuecomment-7428545490),
and [Sankalp Gilda confirmed it](https://github.com/probityai/agent-evidence-vectors/issues/821#issuecomment-7522260072)
on 8 December at 15:44:24 UTC.

The historical r12 archive produced SCITT/COSE 26/27 in two environments of the
same operator. Its other reported counts, AEE 288/288 and Admission Python and
Node 22/22 each, are preserved with that archive's scope; those layers were not
rerun here. The old 26/27 is not relabelled 28/28, and two environments are not
counted as two independent external reproductions.

A [6 December directed check](https://github.com/probityai/agent-evidence-vectors/pull/833#issuecomment-7454892149)
already reported 27/27 using Zhao's reader against an earlier corrected PR head,
with 26 renamed IDs, one unchanged member and explicit equality/receipt-time
limitations. The [maintainer's response](https://github.com/probityai/agent-evidence-vectors/pull/833#issuecomment-7455287507)
recorded subsequent clarification of the profile and condition text. The
present check includes the added odd-tree-right-edge case and directly
exercises clean, newly signed equality controls.

Zhao's [8 December follow-up](https://github.com/probityai/agent-evidence-vectors/issues/821#issuecomment-7527916861)
described a future rerun after merge. The new local 28/28 result below is a run
of his implementation; it is not attributed to a new run performed by Zhao.

## What changed in the corpus

The separately written byte/time comparator decoded all 110 fixture files
across the four pinned snapshots and recovered a one-to-one mapping for all
28 members of the last two snapshots. Twenty-seven content-derived IDs changed;
`va145ee9bd51df5f8` remained byte-identical. The historical 27-member manifests
and fixtures are identical between v0.39.0 and v0.40.0, and those 27 fixture
files are unchanged in the pre-fix 28-member snapshot.

Expected verdicts, reason codes, permitted readings, per-case conditions,
citations and mapped parent relationships are preserved. The global
descriptions of conditions `sc-c-9` and `sc-c-10` were intentionally clarified.
The corrected corpus contains 7 accept, 17 reject and 4 indeterminate members.

The decoded wire changes are confined to 29 receipt `iat` values and their 29
signatures, plus the two statement temporal claims (`exp` and `nbf`) and their
two signatures. Every changed claim moves back 86,400 seconds. All 30 receipt
unprotected headers, including the proof bytes they carry, remain identical.
That byte equality does not independently validate every proof.

The comparator matched content after removing only temporal claim values and
signatures. A baseline/wrong-subject ambiguity was resolved by a separately
calculated root and Ed25519 checks on the four relevant old/new inputs. This
limited disambiguation is not a newly implemented full verifier. All 110
decoded CBOR objects round-tripped to their original bytes with map order
preserved. An intentionally noncanonical unprotected header remains in a
negative case; no claim that the whole corpus is canonical is made.

The full mapping, including parent IDs, file hashes, decoded times and changed
fields, is in [mapping.json](evidence/analysis/mapping.json); a compact
[CSV](evidence/analysis/mapping.csv) and the table below support direct lookup.
The odd-tree-right-edge old ID belongs to the 28-member pre-fix snapshot, not
to either earlier 27-member release. Changed IDs identify changed bytes; they
are scenario correspondences, not interchangeable byte identities.

## Time values and equality

Every exercised corpus member declares
`T = 2026-09-09T12:00:00Z = 1788955200`. The examined profile uses no clock-skew
leeway for these tests.

| Claim | Old value and offset from T | Corrected value and offset from T | Supported conclusion |
|---|---|---|---|
| Statement `exp` | `1789038000`, +82,800 s | `1788951600`, -3,600 s | The corrected member is expired at its declared time |
| Statement `nbf` | `1820577600`, +31,622,400 s (366 days) | `1820491200`, +31,536,000 s (365 days) | Both versions are not yet valid; the intended one-year offset is corrected |
| All present receipt `iat` claims | `1789041600`, +86,400 s | `1788955200`, equal to T | The corrected fixtures have no future-receipt-time conflict |

There are 30 receipts in the corrected corpus: 29 carry `iat` across 27
members, and one omits it. In the old 27-member corpus there were 29 receipts,
28 present `iat` values across 26 members and one omission. Receipt counts
must not be confused with member counts.

[Profile section 6](https://github.com/probityai/agent-evidence-vectors/blob/f235c9ec06b0fd8f4bff1504e412e787865809ee/profiles/scitt-cose.md)
and the CWT/JWT claim definitions in
[RFC 8392 section 3.1](https://www.rfc-editor.org/rfc/rfc8392.html#section-3.1)
and [RFC 7519 section 4.1](https://www.rfc-editor.org/rfc/rfc7519.html#section-4.1)
give the following zero-leeway predicates:

| Check | Failure condition | Equality |
|---|---|---|
| Statement expiry | `T >= exp` | Expired at `T == exp` |
| Statement not-before | `T < nbf` | Allowed at `T == nbf` |
| Receipt chronology in this corpus checker | `iat > T` | Consistent at `iat == T` |

The third row has a different scope. Generic CWT/JWT `iat` denotes issuance
time and does not by itself impose a universal future-`iat` rejection rule.
Profile section 7 leaves registration time outside the profile. The checker
therefore establishes coherence of these synthetic inputs, not a general
SCITT receipt-rejection policy or independently authenticated wall-clock time.
The checks cover integer-second claims and the declared `...Z` timestamp
format; support for every NumericDate or RFC 3339 representation is not tested.

## Executed checks

| Method | Observation | Saved evidence |
|---|---|---|
| Separate byte/time audit | 110 source fixtures decoded; 28 mapped; 27 renamed; one unchanged; all content IDs match fixture hashes | [audit.json](evidence/analysis/audit.json), [execution.json](evidence/analysis/execution.json) |
| Unmodified upstream corpus checker | 28 members passed | [upstream summary](evidence/upstream/summary.json) |
| Focused upstream temporal and epoch-literal tests | 37 passed | [upstream evidence](evidence/upstream/) |
| Two isolated clean generations | 30 files per run, identical to the committed outputs and to each other | [upstream summary](evidence/upstream/summary.json) |
| Unchanged pinned Zhao reader through upstream harness | 28 executed, 28 passed, 0 failed; 17/17 rejection-code matches; no reason-parity mismatch, suite refusal or unexercised member | [complete harness report](evidence/reader/corrected-harness-report.json) |

The added odd-tree-right-edge case exercises tree size 7, leaf index 5 and
three siblings. It is included in the 28/28 result. The four indeterminate
matches mean compatibility with permitted readings, not resolution of those
ambiguities. The harness's `conform` field has its documented finite-corpus
meaning; it is not a general conformance certificate.

The runtime was Linux x86_64 with Python 3.12.16, cbor2 5.9.0, pycose 1.1.0,
cryptography 50.0.0 and pytest 9.2.0. The final focused tests disabled automatic
loading of unrelated pytest plugins. An initial generation attempt failed
because the temporary copy omitted the empty output directory; the setup was
corrected and the initial attempt retained. An earlier pytest run's plugin
warning is likewise retained. These setup observations are separate from
upstream source defects. The pinned upstream worktree remained unchanged.

## Additional signed boundary controls

Nine local diagnostic inputs were created with the already published fixture
test keys. They are not upstream corpus members. Verification time stayed
fixed. Statement signatures, registered entry bytes, single-leaf roots and
receipt signatures were regenerated. All six `exp`/`nbf` controls carry
receipt `iat = T`; the three `iat` controls have no statement `exp` or `nbf`.
This removes the future-receipt-time confound at expiry equality.

The [plan](evidence/reader/boundary-plan.json) was written before running
the reader and checker on these inputs, after source inspection and knowledge
of the expected issue. It was not a blind experiment or an independent
preregistration. The [saved inputs](evidence/reader/boundary-inputs/) and
[full observations](evidence/reader/boundary-results.json) identify each
new signed object by SHA-256.

| Claim value | Expected statement-time result | Reader result |
|---|---|---|
| `exp = T - 1` | `invalid / statement-expired` | Matches |
| `exp = T` | `invalid / statement-expired` | **`valid`: mismatch** |
| `exp = T + 1` | `valid` | Matches |
| `nbf = T - 1` | `valid` | Matches |
| `nbf = T` | `valid` | Matches |
| `nbf = T + 1` | `invalid / statement-not-yet-valid` | Matches |

The reader matches **5 of 6 statement-time expectations**. Its source uses
`T > exp`, while the corrected checker and profile use `T >= exp`. The frozen
28-member corpus contains no expiry-equality member, so 28/28 does not expose
this remaining boundary defect.

For `iat = T - 1`, `iat = T` and `iat = T + 1`, the reader returns `valid` in
all three cases; it does not enforce a receipt-time check. The upstream
checker reports a chronology conflict only for `iat = T + 1`. These are three
separate receipt-time observations, not an additional set of universal
profile-conformance failures. No aggregate "8/9 SCITT conformance" is claimed.

The builder's signature self-checks share its signature-input construction;
they are not an independent cryptographic implementation. The separate
checker and pinned reader consume the resulting encoded objects. The original
upstream expiry-equality test moves the clock and filters the resulting
receipt-`iat` finding; the new signed controls test the reader without that
particular confound.

## What remains valid and what needs a new check

| Earlier conclusion | Disposition |
|---|---|
| The original expired predicate contradicted the original fixture clock | Preserved for the old hashes; corrected at the pinned PR head |
| A shared generator/checker premise caused agreement on the wrong clock | Preserved as the identified cause, supported by the code change and author acknowledgements |
| Historical r12 SCITT 26/27 and the other layer counts | Preserved with their archive and environment scope; not rewritten |
| A corrected 27-member replay matched the supplied reader | Preserved as the earlier directed result; extended here by a separate 28-member replay |
| All scenario expectations survive the ID migration | Confirmed for the 28 mapped members, with the stated global text clarification |
| A successful finite-corpus replay establishes all temporal boundaries | Unsupported; the clean `exp == T` control demonstrates the remaining gap |
| Zhao himself has reproduced the final corrected 28-member corpus | Not established by this work; requires his separately identified run |
| A future merged or released corpus has the same bytes | Requires verification of that exact commit/release and its digests |
| A repaired reader handles equality correctly | Requires a new reader pin and rerunning the six controls and relevant corpus |
| Current behavior of the r12 AEE/Admission layers | Not evaluated here; requires separate executions if an updated claim is needed |

## Provenance, scope and reuse

The local analysis scripts and runs were prepared and executed by an AI
assistant at Mikhail Sergeev's request. This record does not claim a separate
manual rerun by Mikhail Sergeev, a new run performed by Xinghua Zhao, or a new
independently developed external reader. Prior reports, expectations and
implementations were available. Internal review within the same session does
not create another independent external participant.

The byte/time comparator did not import or execute the upstream generator,
checker or Zhao reader. The external-reader replay reused Zhao's pinned
implementation unchanged. The upstream checks exercised the project's own
checker and tests. These methods and their limitations are reported separately.

The result concerns pinned synthetic inputs, decoded predicates and observed
implementation outputs. It does not establish deployed-service behavior,
trusted real-world registration time, source independence, observation
completeness, non-equivocation, truth of AEE observations, or WEXP Core/Coverage
conformance and interoperability. No author agreement with this new record or
endorsement of Witnessability is implied by earlier upstream acknowledgements.

The methodological observation is bounded: a generator and checker can agree
because they share a mistaken premise, and full agreement on a finite corpus
can coexist with a defect on an unrepresented boundary. Independent derivation
of the verification instant and explicit boundary pairs help test those two
failure modes; this study is not validation of a whole evidence framework.

Read [RESULT.json](RESULT.json) for the machine-readable scope,
[REPRODUCE.md](REPRODUCE.md) for rerun instructions, and
[LICENSE-SCOPE.md](LICENSE-SCOPE.md) for attribution and reuse. Retain these
saved outputs as historical observations; a new execution belongs in a new
output directory with its own pins, environment, timestamps and hashes.

## Complete old-to-new ID mapping

| Old ID | Corrected ID | Kind | Expected code or reading family |
|---|---|---|---|
| `v0636cd5206c6a98c` | `v8c69cad086d75110` | reject | `inclusion-proof-absent` |
| `v0fa72e24c8012749` | `ve53ee4ad8ae6add4` | accept | `valid` |
| `v11816a7dc863a687` | `vb597197fe839c601` | accept | `valid` |
| `v13df07bd26f63dae` | `vb3ac8275e26acd4f` | accept | `valid` |
| `v1c44afeeeec6013c` | `vc5d48b7e4b46aa09` | reject | `algorithm-deprecated` |
| `v209ac6253e0be7dd` | `vf468a8351c554358` | accept | `valid (added after v0.40.0)` |
| `v2c7975eac1701b6c` | `v2453f5d3874e67eb` | reject | `inclusion-proof-unapplicable` |
| `v2cade3228c1da11a` | `vbb94f6b4a1ef6ad8` | reject | `cwt-claims-absent` |
| `v3283077e1d1b5d8c` | `v2882ed105002be6d` | indeterminate | `receipt-carries-no-inclusion-proof-type` |
| `v38bad1bbcbdbdf3d` | `vbb78b42e8fd4951a` | accept | `valid` |
| `v41d9bfda6adac0af` | `v535d8c48a6ca2454` | accept | `valid` |
| `v4b65541710f581c3` | `vf5d98f6f693fa412` | reject | `receipt-vds-absent` |
| `v5d470e62bc419824` | `v4e2a5ef173cb4151` | reject | `observer-position-not-critical` |
| `v71d601cc7c6464a1` | `v49c7465a9620d71d` | indeterminate | `payload-format-undeclared` |
| `v7ee2786688bfdb79` | `v9f584e38cad2a470` | indeterminate | `two-roots-at-one-tree-size` |
| `v8819ae608ecb37ff` | `va91b90f7f6e3cdfb` | reject | `receipt-algorithm-mismatch` |
| `v8de7afebda214319` | `v8147254c0dd7be34` | reject | `cwt-claims-duplicated` |
| `va145ee9bd51df5f8` | `va145ee9bd51df5f8` | indeterminate | `registration-time-not-carried` |
| `va6a19109d269c858` | `v67653217de557cfb` | reject | `receipt-subject-mismatch` |
| `vacced92411f5ac61` | `v14d9149df97767ec` | reject | `algorithm-mismatch` |
| `vad7cde281e84a54b` | `vc4bd31284bd34361` | reject | `subject-digest-mismatch` |
| `vb93d431e43fe61e2` | `v1f530825c049b5c6` | reject | `issuer-identity-mismatch` |
| `vc1d2e16ca13eaeb3` | `vdd64a0d5c4f5a14a` | reject | `statement-expired` |
| `vc73a5ea351b6a6af` | `vea4375c1a0f44bdc` | reject | `receipt-vds-unregistered` |
| `vc8520277aa73cf0a` | `v52ba32fbd5ce07a1` | reject | `statement-not-yet-valid` |
| `vecb11244fd522443` | `v73734de23f3e36e2` | reject | `critical-parameter-unprotected` |
| `vf9463fb9663b49d5` | `v139c7c9da64f5f2d` | accept | `valid` |
| `vfd2e3344cb6eefa6` | `v6553f106e080e984` | reject | `critical-parameter-unprocessable` |
