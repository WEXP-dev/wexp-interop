# AMEP PR 172 · Provared seal verification on Node 24.11.1

Mikhail Sergeev · 13 December 2026 (UTC) · Cross-specification composition review

**The unchecked-seal fix is confirmed.** In response to [Staford Titus Selvaraj's request](https://github.com/stafordtituss/amep/pull/172#issuecomment-7676710386), I ran [87ac113](https://github.com/stafordtituss/amep/commit/87ac1139cedfdd79adbca9501a8a3e7205cdaaf0) twice on the same Linux x64 Node 24.11.1 binary as in the [previous review](https://github.com/WEXP-dev/wexp-interop/tree/2a6ebe01c94b0985d895a33cda461dc6f615e545/docs/reviews/amep-resource-attribution-pr172-native-rerun). Both runs passed 80/80 with no skips and exit 0. The original Agent Receipts runner matched 3/3 fixed-map and 7/7 template cases in every run.

**A separate length check is needed.** The [proposed patch and regression test](optional/slh-length.patch) check the decoded SLH-DSA signature length before key import and strengthen the sample assertion. The patched checkout passed 81/81 on Node 24.11.1 and 26.13.1, one full run each. These results belong to the local patch only.

[Reproduction instructions](REPRODUCE.md) · [Source pins](sources.json) · [Run logs](run-logs.json) · [Offline checker](bin/verify.py)

## Unmodified upstream runs

Each result is per run. Each pair had identical test statuses. The previous column comes from the four completed runs at the parent commit. No historical run is counted again.

| Node | Bundled OpenSSL here | Previous pass / fail / skip | 87ac113 pass / fail / skip | Runs at 87ac113 |
|---|---|---|---|---|
| 24.11.1 | 3.5.4 | 79 / 1 / 0 | 80 / 0 / 0 | 2 |
| 26.13.1 | 3.5.9 | No baseline | 80 / 0 / 0 | 2 |
| 22.16.0 | 3.0.16 | 76 / 1 / 3 | 76 / 1 / 3 | 2 |

The maintainer reported OpenSSL 4.1.0 on Node 26.13.1. This Linux build used 3.5.9. On Node 22.16.0, ML-DSA-87 is unavailable. The sample still expects three verified countersignatures and observes zero. Three other tests skip. Both Node 22 runs exited 1.

All six clean runs checked the 1,545 tracked files and their Git modes against tree `fa44e6a6dcf1ebe2a0acca108541594abb8347d9` before installation and after execution. The original regression output matched the four historical logs byte for byte. The reference JS CLI test passed on the 785 root vectors. A separate [receipt check](probes/receipts.json) verified the three synthetic Ed25519 signatures and input identities. The external OpenSSL 3.5.5 CLI is separate from Node's bundled library.

## Verification, invalidity and trust

With the unchanged sample and expected keys, Node 24.11.1 can generate an SLH-DSA-SHA2-256s key but rejects the sample JWK with `ERR_INVALID_ARG_VALUE`. The [parent observation](probes/parent.json) shows `seal.ok=true` with no seal gap. The [fixed importer](probes/24.11.1-1.json) reports `size=9`, `ok=false`, an SLH-DSA entry in `notChecked`, a `seal` gap and no line problems. No import failure was induced in these runs. [Node 26](probes/26.13.1-1.json) verified all three original signatures. RFC 3161 timestamps remain unchecked by the profile.

[Provared section 3.9](https://github.com/provared/provared/blob/18510e5a168a2a24013427e6199abf5cfe6fbb41/spec/provared-format.md#L256-L276) requires an invalid result for an incorrect signature length regardless of algorithm availability. [The importer](https://github.com/stafordtituss/amep/blob/87ac1139cedfdd79adbca9501a8a3e7205cdaaf0/packages/conformance/src/profiles/provared.mjs#L125-L131) already checks Ed25519 and ML-DSA-87 lengths before JWK loading.

| Change to the sample | Node 24.11.1 on 87ac113 | Node 26.13.1 on 87ac113 |
|---|---|---|
| Flip a byte of SLH-DSA at 29,792 bytes | Unchecked, seal unused | Invalid signature |
| Shorten to 29,791 or extend to 29,793 bytes | Unchecked, seal unused, no intact_book cap | Invalid signature, intact_book cap |
| Flip a byte of Ed25519 or ML-DSA-87 | Invalid signature, SLH-DSA still unchecked | Invalid signature |
| Omit the expected seal keys with a seal present | trusted_seal_key cap | Same cap even though seal.ok is true |
| Supply an unexpected seal key set | Key mismatch, intact_book cap | Same |

For both wrong lengths on Node 24, actions at zero-based lines 2 and 4 remain `preserved`. The test-only change failed on the original implementation. With the proposed guard both lengths produce a line problem and an `intact_book` cap. The previously preserved actions become `unresolved` under I7. Correct-length SLH-DSA still stays unchecked on Node 24. The eight focused Provared tests passed on Node 24 and 26. The new test also passed on Node 22, where the focused group recorded four passes, one pre-existing failure and three skips.

When seal keys are omitted with a seal present, no action is preserved. Omitting the issuer key likewise limits the verdict. An explicitly different issuer key prevents packet construction. Signature verification, signer trust and the integrity of the supplied history answer separate questions.

## What the last verified seal covers

The [two synthetic seals](probes/public-pair.json) use different key sets. Seal A covers lines 0-2. Seal B covers lines 0-5 including A, with a link to its fingerprint. The [prefix and whole-book roots](probes/roots.txt) were also checked in Python. Both seals verify [natively on Node 26](probes/pair-26.13.1.json). [Node 24](probes/pair-24.11.1.json) leaves both unused and reports a seal gap.

In a [separate Node 26 simulation](probes/pair-selective.json), selectively refusing either SLH-DSA JWK left one verified seal and no book-level seal gap in either order. If only A verifies, action 5 remains preserved outside its coverage. If only B verifies, its root binds the bytes of A while A's own signature remains unchecked. Refusing both imports produced a seal gap. Both seals verified again after restoration.

In a native Node 26 run, removing the last action and B together left five lines. A still verified, with no seal gap or line problem. Supplying the original whole-book size and root detected both mismatches. Keeping B while removing the action caused a size mismatch even without that checkpoint.

In the original ten-line sample the seal covers nine preceding lines. Removing the last action and its seal leaves eight lines and a seal gap. The violation at index 8 disappears with the missing action. Comparing against the original ten-line size and root caps actions 2 and 4 and retains the violation at index 6. The tests use known reference values as API inputs. They do not establish how a recipient obtained or authenticated a current checkpoint. See [Provared section 10](https://github.com/provared/provared/blob/18510e5a168a2a24013427e6199abf5cfe6fbb41/spec/provared-format.md#L612-L630) and [section 21.5](https://github.com/provared/provared/blob/18510e5a168a2a24013427e6199abf5cfe6fbb41/spec/provared-format.md#L1496-L1529).

A useful reporting improvement would be to identify the last prefix covered by a verified seal under expected keys, any remaining suffix and the separate result of comparing a trusted checkpoint. The patch is limited to signature length and regression assertions.

## Scope and evidence

This adjacent review records an independent execution of the upstream implementation against public test data. No independently authored AMEP implementation, production deployment, WEXP conformance, external reproduction of this review or upstream acceptance of the patch is claimed. The observations are retrospective. The selective simulation is isolated from all native suite runs.

The [log store](run-logs.json) maps each path to the SHA-256 of its UTF-8 bytes and keeps identical content once. The four failing TAP logs replace the local directory prefix with `<work>`. [Projection records](log-projection.json) retain original and presented hashes. One copy of each identical pair of API outputs is retained. The [manifest](SHA256SUMS) covers this directory except itself. The checker reads the neighboring historical archive directly. It verifies consistency, without rerunning AMEP or authenticating execution time.

The patch uses Git blank-line context suppression. Applying it to the target yielded the same Git tree as the tested local change. The recorded six runs exclude subsequent packaging checks.

New explanatory prose follows the [collection license scope](../../../LICENSES/README.md). Original review scripts are offered under [MIT](../../../LICENSES/MIT.txt). The proposed changes to AMEP are supplied under [Apache-2.0](../../../LICENSES/Apache-2.0.txt) with the [upstream notice](optional/NOTICE). See the [sample attribution](https://github.com/stafordtituss/amep/blob/87ac1139cedfdd79adbca9501a8a3e7205cdaaf0/packages/conformance/test/fixtures/provared/NOTICE.md) to Pavel Izmaylov. Retained outputs and third-party materials keep their source terms.
