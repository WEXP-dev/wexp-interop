# RFC 9942 EID 9386 repeat plan

Recorded 2026-12-15T12:47:01.370Z before runs 01 and 02. The archived expected matrix and prior results were already known. The two runs test repeatability on one host using the same installed dependencies. Neither constitutes an independent external reproduction.

## Question and scope

Can the inner inclusion path contain zero hashes without permitting an empty outer proof collection? Test the [proposed edit in EID 9386](https://errata.rfc-editor.org/eid9386/) against the published grammars in [Figure 1](https://www.rfc-editor.org/rfc/rfc9942.html#figure-1) and [Figure 3](https://www.rfc-editor.org/rfc/rfc9942.html#figure-3). Change only the inner path occurrence from `+` to `*` once in each grammar. Keep the outer collection under 396 / −1 nonempty.

Validate each complete Transparent Statement using `Signature_With_Receipt` and its proof contents separately where present. Check the Receipt signature over the reconstructed root using the example Ed25519 public key. This exercise excludes issuer signatures, trust policy, authentication of tree size or position, consistency proofs, other VDSs and overall AEE conformance. It makes no decision on the disposition of the erratum.

## Inputs and versions

Use a fresh extraction of [EID9386-replay.zip](../source-archive/EID9386-replay.zip) for each execution. Verify the eight members against the [extracted files](../replay/README.md). Copy the same cached public inputs into each clean working directory. The [RFC Editor HTML](https://www.rfc-editor.org/rfc/rfc9942.html) supplies both CDDL blocks. The 7,626-byte [Bundle](https://github.com/devinwarp/sijil-ietf/blob/a457decb4c2e76501d0ab141915cdaf5e53beb3d/vectors/complete-bundle.cbor) corresponds to [AEE draft -04, Appendix A.10](https://www.ietf.org/archive/id/draft-thaha-scitt-agent-execution-evidence-04.html#appendix-A.10). The source revision for the fixture is `a457decb4c2e76501d0ab141915cdaf5e53beb3d`.

| Input | SHA-256 |
| --- | --- |
| EID9386-replay.zip | `7cf5e42943203481e415ba91a702ebc39eb9722ab216900141bfad8e3de25913` |
| rfc9942.html | `006aabe22d7fe665e8f0c53510f5fc34cc4963897c49eb60e9823e8c39262471` |
| complete-bundle.cbor | `51bc26aa687da306e4cd3d441f9cb7db276e1ca24bded5f3dd205e44b27fd159` |
| Figure 1 as extracted | `29d6d715d6526fc3b33be1919e3580a595aa489c774affd1524dc013adae6d3b` |
| Figure 1 with proposed edit | `9ee45ae4380ee73ebf8d472566e269ddbb6b84a3d0b794716e23f883e9d5a6af` |
| Figure 3 as extracted | `65dc481b95bf0e74d2bf9a001ced3b6f6cd9b2fc49950d6870d927bf579002e1` |
| Figure 3 with proposed edit | `7f809b25eb3e0484c91bbdc74646de1d941c982c145cd71a272ed70aadf99ed5` |
| Expected results.txt | `3e40e7807616d35796bd6d66243938eab877b2a6791f14197936ff01a599b5b1` |

These digests cover exact bytes. The extractor also checks the two grammar fingerprints after stripping comments and whitespace. A change to HTML outside the grammar may change the HTML digest without affecting either CDDL block.

Use Python 3.12.16, cbor2 5.9.0, cryptography 50.0.0, scitt-cose 0.6.0, Node.js 24.24.0, @cbortech/cbor 0.27.3, @sdxc/scitt 2026.12.14, Ruby 3.3.14 and cddl 0.12.14. See the archived [Python requirements](../replay/requirements.txt) and [npm lockfile](../replay/package-lock.json).

## Expected outcomes

| Case | Figure 1 published → proposed | Figure 3 published → proposed | Receipt |
| --- | --- | --- | --- |
| TS1, one proof containing `[1, 0, []]` | reject → accept | reject → accept | accept |
| TS2 through TS8 | accept → accept | accept → accept | accept |
| SIZE, TS1 with `[2, 0, []]` | reject → accept | reject → accept | reject |
| EMPTY, TS1 with no proof in the outer array | reject → reject | no proof to test | reject |

The SIZE control changes byte 250 of TS1, byte 253 of the Bundle, from `01` to `02` using zero-based offsets. An empty path cannot reach the two-leaf root under [RFC 9162 §2.1.3.2](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.3.2). The EMPTY control changes the outer array, which is distinct from the path inside a proof.

## Procedure and acceptance criteria

After staging dependencies and inputs, run the following commands in each working directory.

```sh
python3 extract.py rfc9942.html
python3 replay.py > actual.txt
diff -u results.txt actual.txt
```

Require all three commands to return zero, 38 decisions per CDDL engine to agree (20 for Figure 1 and 18 for Figure 3), and both Receipt verifiers to agree on all ten decisions and all eight accepted roots. Require each output to match the [expected matrix](../replay/results.txt) and the two outputs to match byte for byte. Report any discrepancy.

Record UTC times, dependency versions, input digests, command exits and Ruby validator exits in each log. The CDDL launcher records the selected schema and input digests and passes through the validator's output and exit code. Ruby exit 1 counts as a rejection only when the archived runner finds the validation failure diagnostic. Preserve the unmodified matrix from each run as `run-01.txt` or `run-02.txt`.
