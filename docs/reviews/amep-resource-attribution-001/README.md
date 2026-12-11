# Agent Receipts to AMEP: resource attribution

This adjacent review preserves the resource-attribution packet prepared by Mikhail Sergeev on 3 December 2026 and the three signed synthetic Agent Receipts inputs it contains. This external description was prepared on 12 December 2026. The original archive is unchanged.

**Research track:** cross-specification composition, with a secondary evidence-appraisal question. The question is what a recipient can attribute to the original issuer when receiving only an importer-signed AMEP effect. This review is outside the experimental catalog: it supplies no WEXP Core or Coverage mapping, no WEXP engine execution and no independent external implementation.

## Read or download

- [Exact original ZIP](source-archive/AMEP-Agent-Receipts-Resource-Attribution-2026-12-03.zip), 425,307 bytes; SHA-256 `dbff3165a098e701be3dc1182c6100b782d8e2b2d17df0aedeb88149f87f5f85`.
- Three separately accessible [inputs](inputs/), identical to their members in that ZIP.
- [Reproduction instructions](REPRODUCE.md), [source pins](SOURCE-PINS.json), [publication scope](PUBLICATION-SCOPE.json), [license scope](LICENSE-SCOPE.md) and [package manifest](PACKAGE-MANIFEST.sha256).
- [Verification record](VERIFICATION.md) and its [machine-readable artifact check](VERIFICATION.json).

For citation or transfer, use the exact public commit containing this directory together with the archive SHA-256. A branch name can move.

## Three alternative inputs

| Input | Target in signed source | Bytes | SHA-256 of complete canonical signed object |
|---|---|---:|---|
| [no-target.json](inputs/no-target.json) | Absent | 904 | `d3456cd5474fe4def70b1c350ba18d435dd358cf1c83c0119f464798bfb4b525` |
| [host-commands.json](inputs/host-commands.json) | `host:commands` | 959 | `426d36d5cb268aa081f507e7fbbb8311510cc594207a11b77afe30b3e49cf3eb` |
| [host-batch.json](inputs/host-batch.json) | `host:batch` | 956 | `f240f589f94fd470c7da0d3ad41dbe6eac077fd4399c82c01764e7be4a97dadc` |

These are three alternative single-receipt histories sharing one receipt ID. They are not three events in one chain. They were reconstructed deterministically from the retained historical generator and the pinned public obsigna fixture. Their complete canonical signed objects, including proof values, match the hashes in the retained historical result. Their source signatures verify under the public fixture key. The original standalone JSON serialization was not retained; historical whitespace, member order and line endings are not claimed to have been recovered.

The original ephemeral importer key and its exact signed output bytes were also not retained. The December packet uses explicitly public deterministic test keys for its synthetic AMEP controls. These keys and the source fixture are test data and establish no production trust.

## What the preserved comparison shows

At the two pinned AMEP revisions, a fixed command tool map supplies `host:commands` for all three inputs. The full import report distinguishes the source targets; the standalone effect does not carry a complete-source digest or a verifiable reference to that report. The already available dynamic `{target.resource}` mapping distinguishes the targets. The open design question is how an exported effect preserves verifiable attribution of its resource to the issuer or to the importer.

The archived candidate `x-witnessing-agent-receipts-resource-v1` is a local experimental acceptance profile. It binds a digest of the complete canonical signed source receipt, including its proof, and checks the asserted mapping against that source. The native Agent Receipts `receiptHash` excludes the proof, so the two digest domains are not interchangeable. Native AMEP does not enforce the candidate's additional resource-binding rule merely because the extension is present.

The complete authority controls in the packet are synthetic. They stipulate grants, invocation, keys and operator relationships. Their results do not establish real execution, actual effects, independent observation, coverage of an action population or a deployed enforcement boundary.

## Historical results and later upstream change

| Item | What is preserved or checked here |
|---|---|
| Baseline report, prepared 3 December | Saved report records 39 passed checks and 0 failed checks. |
| Experimental candidate report, prepared 3 December | Saved report records 45 passed checks and 0 failed checks. |
| Publication preparation | Archive integrity, copied input identity, three source signatures and saved report counters checked; no baseline or candidate suite rerun. |
| External reproduction or independent implementation | Not established by this publication. |
| WEXP interoperability | No mapping or Core/Coverage engine run is included. |

The archive's labels `current` and `amep-current` refer to its **3 December pin**, `a92e9db995cf82a88bdfc03cec0d67cd095d2110`, not today's AMEP. Its historical baseline is `9c4f4a3f4804cbb58b36714f01c46fdd34e055bc`.

The archive also records a JSON-serialization/signing defect: undefined-valued members were signed in memory and then dropped when written as JSON. [AMEP PR 117](https://github.com/stafordtituss/amep/pull/117), merged on 7 December at [da4b2ed39308f95785ece072ac148bcd186e8cd6](https://github.com/stafordtituss/amep/commit/da4b2ed39308f95785ece072ac148bcd186e8cd6), drops absent members before signing imported effects for every profile. This corrects the transport defect described in the dated archive. It does not by itself add the candidate's full-source resource attribution. The old archive remains useful as a pinned regression record, not as a claim that this defect still affects current AMEP.

## Historical wording and publication limits

The ZIP contains a historical, author-prepared, unsent `COVER-NOTE.md`, including wording derived from correspondence. That draft is retained as part of the exact original package. It is not evidence of delivery, maintainer confirmation, endorsement, adoption or joint validation. Its description of the package as private and unpublished is a statement about its preparation on 3 December, not the status of this public carrier.

Raw correspondence, mail-delivery diagnostics and private preparation records are outside this public package. The public ZIP retains its technical files, historical draft and original notices. Publication preserves the source terms described in [LICENSE-SCOPE.md](LICENSE-SCOPE.md); it does not supply a blanket license for historical first-party additions.
