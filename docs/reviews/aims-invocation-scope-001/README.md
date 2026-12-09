# AIMS invocation scope: external semantic reading

Record: AIMS-INVOCATION-SCOPE-001 / aims-scope-reader-1

Record date: 9 December 2026

Primary track: evidence appraisal. This record is outside the experimental catalog.

## Result and attribution

**External semantic review: Songbo Bu (Shanghai Guan An Information Technology Co., Ltd.).**

Songbo Bu returned a semantic reading of seven synthetic report pairs before the coordinator's expected answers were disclosed. All five scored result fields matched for every pair: **7/7 pairs and 35/35 values**. The seven explanatory reasons were reviewed separately for consistency with the supplied facts; no expected reason text was committed, so the reasons are not included in the 35 exact matches.

On 9 December 2026, Songbo reported checking the disclosed expectations against his original reader pack and confirming the match across all seven pairs. That subsequent statement records his reported confirmation. It is not an additional reader implementation or a separately supplied execution trace. The accompanying artifact checks separately verify the available challenge and reveal digests and the exact field comparisons.

## Question and supplied premises

The exercise asks what two supplied reports establish about invocation references, final-event references, and final claims. It separates delivery count, the identity of the allocating application, the local invocation ID, the allocation period, and the final result.

The reader pack supplies these premises:

- Each invocation has a stable call ID that is not assigned to another invocation within the same application and allocation period. A local ID may recur in another application or period.
- Each invocation has one immutable final event. Event labels are local to the invocation; the protected outcome field that varies is `result`.
- Each report points to accepted origin evidence that binds its protected call ID, final-event label and result to the application that originally allocated the call ID. The reporter may be a forwarding party.
- Origin contexts supply the signing-key/application binding and the allocation period when known. A JSON `null` period means the period is undetermined.

These are premises for interpretation, not facts established by cryptographic verification in this exercise. Allocation period refers to the scope of ID allocation; it is not a substitute name for delivery time, a record timestamp, or an agent-identifier lifetime.

## Procedure and qualification of independence

Mikhail Sergeev prepared the additional reader cases and fixed the expected result file. The original reader ZIP contained exactly four files: `README.md`, `challenge.json`, `commitment.json`, and `response-template.json`. It did not contain the expected result file. The commitment records SHA-256 over the exact private UTF-8 `reveal.json` bytes, including a 32-byte random salt and the trailing LF. The same reveal was disclosed after the first response.

The recorded sequence is: reader pack supplied on 6 December; first response returned on 7 December; expected results disclosed later on 7 December; confirmation against the original pack received on 9 December. The seven additional challenge pairs are distinct from the earlier examples that motivated the scope question.

The expected answers for this pack were withheld at the time of the recorded first response. The reviewer was already familiar with the scope question and the prior discussion. Absence of prior access to the withheld answers was not independently attested. The supported description is therefore **external semantic reading with withheld expected answers**.

The original response describes semantic reading and reports Python 3.12.1 for response-structure and challenge-checksum checks. It does not report an independently authored semantic evaluator. The current artifact comparison preserves that distinction.

## Seven-pair results

The five scored fields are `raw_reports`, `resolved_invocation_refs`, `invocation_refs_in_pair`, `final_event_refs_in_pair`, and `final_claims`. A resolved invocation reference has an identified allocating application, allocation period and local call ID. The exact-count columns count references represented in the supplied pair; they do not count independently observed real-world executions.

| Case | Reports | Resolved invocation refs | Exact invocation refs | Exact final-event refs | Final claims | Interpretation |
|---|---:|---:|---:|---:|---|---|
| `Q-2230201711` | 2 | 1 | 1 | 1 | conflict | One scoped invocation and final event; accepted versus denied. |
| `Q-344d7c01c0` | 2 | 1 | 1 | 1 | consistent | Different keys bound to the same application and period; matching ok claims. |
| `Q-d441bc583a` | 2 | 1 | 1 | 1 | consistent | Two accepted origin contexts identify one scoped invocation/event; matching accepted claims. |
| `Q-315e74583d` | 2 | 2 | 2 | 2 | consistent | Same local labels reused in two established, different allocation periods. |
| `Q-fd048bbb37` | 2 | 1 | 1 | 1 | consistent | Two reporters forward the same established originating claim. |
| `Q-fba9072058` | 2 | 2 | 2 | 2 | consistent | Same local labels used by different allocating applications. |
| `Q-36c6ce9ebd` | 2 | 1 | null | null | unresolved | One allocation period is unknown; both protected results are ok. |

There are five `consistent` cases, one `conflict` case and one `unresolved` case. Every pair contains two report entries. These are 35 related field comparisons over seven constructed pairs, not 35 independent experiments.

### Unknown allocation period

In `Q-36c6ce9ebd`, one full invocation reference is established, so `resolved_invocation_refs` is 1. The second report has the same allocating application and local call/event labels, but its allocation period is unknown.

Two interpretations remain compatible with the supplied facts:

1. The unknown period is the known period: the reports refer to one invocation and one final event.
2. The unknown period differs: the reports refer to two invocations and two final events.

Both protected `ok` results can coexist in either interpretation. The missing fact concerns correspondence between the reported events. The exact total invocation and event counts remain JSON `null`, and `final_claims` remains `unresolved` under the reader-pack comparison rules. This is not an established conflict between the result values. A count of one resolved reference must not be substituted for an exact total count of one.

### Conflicting result with resolved identity

In `Q-2230201711`, the application, allocation period, local invocation ID and final event are identified. The protected results `accepted` and `denied` conflict for that one event. Both exact reference counts remain 1. Conflict in the claim content does not erase an established reference identity.

## Relation to the proposed Section 11 example

The proposed insertion illustrates the difference between two deliveries of one completion and two reported invocations with identical inputs. Comparison uses the application that allocated the invocation ID and its allocation period. A change of signing key or forwarding reporter is not sufficient, by itself, to create a new invocation identity. Matching local labels in different established scopes remain distinct references.

The unknown-period case supplies the central qualification: identical local IDs and final results do not establish common event identity when the allocation scope is incomplete. This is an informative example under explicit premises. It adds no mandatory data format, no global uniqueness requirement, and no new normative keyword to AIMS. The accompanying patch changes only the end of Section 11 relative to the existing PR head.

## Limits of the result

The exercise did not test signature verification, actual key continuity, transport behavior, real executions, external effects, population completeness, or independent acquisition of observations. It did not establish AIMS or WEXP Core/Coverage implementation conformance. Source evidence and application bindings were supplied as accepted facts.

The observed agreement supports the interpretation of these seven pairs under the supplied premises. It does not validate every possible identity-allocation scheme or every deployment. Affiliation in the attribution identifies the reviewer; no organizational endorsement is claimed.

## Disclosure scope

Permission received on 9 December covers Songbo's original response JSON, the seven-pair results and his explanation of the missing-period case, with the attribution above. The response JSON is preserved byte for byte, including its original `reader` value. This record and the accompanying package do not reproduce the private correspondence or the earlier, separate seed attachment. The reader pack, commitment and reveal are the coordinator's supporting materials.

## Artifacts and reproducibility

The companion package includes the original reader ZIP, its four extracted members, the original response JSON, the disclosed reveal, the field-by-field comparison, and `verify_artifacts.py`. Run `python3 verify_artifacts.py` from this directory to check digests, ZIP membership, case identity, result types and exact field agreement. This utility compares artifacts and answers; it does not calculate semantic answers from the cases.

| Artifact | SHA-256 |
|---|---|
| `aims-scope-reader-pack.zip` | `b2bc739badcab6ce41843675bb85bd0502a850ff670ca3f9c06437be18406da3` |
| `reader-pack/challenge.json` | `02f7984250de64bae7873ef6c12212829d37294b55835777d6e88ce8eac1f34d` |
| `reader-pack/commitment.json` | `12ed601c77099faf8a1208f8e74cdea975739741d4a99ab3b021ba858c93d22f` |
| `reveal.json` | `8f38d361e5743a39f2c56f17e681a4d7948236912b64fecf6f573b60fcce6acd` |
| `AIMS_Scope_Blind_Response.json` | `e641e0b1338e1ba9a443c363086de7cb7f6457b3a70603418a4f1058f6b4ffca` |

## Public context

- [PR #188](https://github.com/ietf-wg-wimse/draft-ietf-wimse-aims/pull/188).
- [Original invocation/redelivery example, 5 December](https://github.com/ietf-wg-wimse/draft-ietf-wimse-aims/pull/188#issuecomment-7437646317).
- [Allocating-application and allocation-period clarification, 7 December](https://github.com/ietf-wg-wimse/draft-ietf-wimse-aims/pull/188#issuecomment-7476220380).
- [AIMS -01, Section 11](https://datatracker.ietf.org/doc/html/draft-ietf-wimse-aims-01#section-11).

Patch basis: PR head `e52344bef9253469cb8d1305b1c8270877436225`, file `draft-ietf-wimse-aims.md`, Git blob `d0131e9fd6411c8a5e6382de7ae21ea4ecc60028`.

## Package scope

The preserved artifacts and public source revisions are pinned in [SOURCES.json](SOURCES.json). [EXPECTED-DELTA.json](EXPECTED-DELTA.json) freezes the unchanged inputs and answers before the packaged artifact check. [VERIFICATION.md](VERIFICATION.md) records the command and its limited scope. [LICENSE-SCOPE.md](LICENSE-SCOPE.md) identifies the permission and license boundaries. [VERIFIED.sha256](VERIFIED.sha256) lists the exact package files.
