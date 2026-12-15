# RFC 9942 erratum 9386 · Inclusion in a one-leaf tree

**One proof with an empty path is enough for a one-leaf tree.** The published CDDL excludes that proof. In the eight public examples tested here, the change proposed in [EID 9386](https://errata.rfc-editor.org/eid9386/) admits exactly one additional original statement. The outer collection still has to contain a proof. As of 15 December 2026, the erratum’s status was **Reported**. Its disposition is up to the IETF.

[Replay ZIP](source-archive/EID9386-replay.zip) · [Readable source and setup](replay/README.md) · [Input digests and test plan](runs/pre-run-plan.md) · [Checksums](SHA256SUMS)

## What the two checks establish

[RFC 9162 §2.1.3.1](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.3.1) defines an empty path for the only leaf. With size 1 and index 0, [§2.1.3.2](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.3.2) takes no path steps. The candidate root is SHA-256 of the byte `00` followed by the registered entry. For TS1 this gives `b5d95632307fd9e2e1824663f5d4e27726833d15b89a588b0731dfba254cb0b9`. The Receipt signature still has to verify over that root.

[RFC 9942 §4.3, Figure 1](https://www.rfc-editor.org/rfc/rfc9942.html#figure-1) and [§5.2, Figure 3](https://www.rfc-editor.org/rfc/rfc9942.html#figure-3) both require at least one hash. Change only the inner occurrence from `[+ bstr]` to `[* bstr]` in each. The outer array under label 396, key −1 retains its `+`. Consistency proofs are unchanged.

Following the [COSE discussion](https://mailarchive.ietf.org/arch/msg/cose/RzLNOmS8uiTHUcd6CYwKSpuUpuo/), we checked each complete Transparent Statement starting at `Signature_With_Receipt` in Figure 1. This exercises the inclusion branch through the nested Receipt and encoded proof. We also checked the bytes inside the proof byte string against Figure 3 separately.

| Input | Figure 1, published → proposed | Figure 3, published → proposed | Receipt verification |
| --- | --- | --- | --- |
| TS1, one proof containing `[1, 0, []]` | Reject → accept | Reject → accept | Pass |
| TS2–TS8, original nonempty paths | Accept → accept | Accept → accept | Pass |
| SIZE, one proof containing `[2, 0, []]` | Reject → accept | Reject → accept | Fail |
| EMPTY, no proof in the outer array | Reject → reject | No proof to check | Fail |

**Why SIZE matters.** At zero-based offset 250 of TS1 (253 in the Bundle), changing `01` to `02` changes the proof contents from `83010080` to `83020080`. The entry and signature bytes stay the same. Both encodings fit the proposed CDDL. For size 2 the path lacks a sibling, so the RFC 9162 algorithm cannot complete. This control distinguishes a permitted encoding from a valid proof. It does not establish that the signature authenticates the tree size.

## Reproduce the result

The fixture is the [AEE -04 Appendix A.10 Bundle](https://www.ietf.org/archive/id/draft-thaha-scitt-agent-execution-evidence-04.html#appendix-A.10) pinned to [sijil-ietf at a457decb](https://github.com/devinwarp/sijil-ietf/blob/a457decb4c2e76501d0ab141915cdaf5e53beb3d/vectors/complete-bundle.cbor). The [example builder](https://github.com/devinwarp/sijil-ietf/blob/a457decb4c2e76501d0ab141915cdaf5e53beb3d/vectors/test_bundle.py#L139-L157) supplies the entry construction and public test key. The runner verifies the Bundle digest, the original statement slices and both normalized CDDL fingerprints.

1. In a checkout of this directory, run `sha256sum -c SHA256SUMS` or `shasum -a 256 -c SHA256SUMS`. The ZIP alone is 7,830 bytes. Its SHA-256 is `7cf5e42943203481e415ba91a702ebc39eb9722ab216900141bfad8e3de25913`.
2. Unpack the ZIP into a clean directory or copy [replay/](replay/) there. The eight files match byte for byte. Follow the [setup and run commands](replay/README.md#run) there. Setup fetches the public inputs and dependencies. The check itself runs offline.
3. Require a zero exit from extraction, replay and comparison with [results.txt](replay/results.txt). See the [plan](runs/pre-run-plan.md) for the exact inputs, expectations and failure criteria.

Ruby cddl 0.12.14 and @cbortech/cbor 0.27.3 each accepted **7/8 → 8/8** originals for each figure. They agreed on all 38 schema decisions per run. The two Receipt verifiers, scitt-cose 0.6.0 and @sdxc/scitt 2026.12.14, agreed on all ten decisions and the eight original roots.

| Local run, 15 December 2026 UTC | Extract / replay / diff exits | Output |
| --- | --- | --- |
| [01, log and environment](runs/run-01.log) | 0 / 0 / 0 | [Matrix 01](runs/run-01.txt) |
| [02, log and environment](runs/run-02.log) | 0 / 0 / 0 | [Matrix 02](runs/run-02.txt) |

The plan preceded these two runs. The expected matrix was already known. Each run used a fresh extraction on the same host with the same dependencies. Both outputs match the expected bytes. External reproduction and independent review by the authors have not been performed for this study. The comparison uses two tools for each check and a shared harness. Independence of their implementation histories was not assessed.

This [cross-specification review](../../RESEARCH-TRACKS.md) covers the inclusion examples above. Issuer signatures, trust policy, other proof types, other data structures and overall protocol conformance are outside scope. No endorsement by the working group, authors or implementers is implied. See [license and source scope](LICENSE-SCOPE.md).
