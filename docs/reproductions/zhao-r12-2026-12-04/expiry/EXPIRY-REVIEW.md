# Directed check of the expiry disagreement in issue 821

## Result

The `statement-expired` reason for `vc1d2e16ca13eaeb3` is not supported at the verification time carried by the fixture in `agent-evidence-vectors` v0.39.0, commit `87eae0bddf217e242c1d85c25c6271c5725f819f`. The decoded expiry lies 82,800 seconds after that time.

This confirms the reported clock-direction discrepancy. Source inspection identifies a more specific cause than an inverted offset: the generator and checker use a numeric clock one day later than the fixture's text clock.

## Bytes and clocks

| Item | Value |
| --- | --- |
| Fixture file SHA-256 | `c1d2e16ca13eaeb331751de95f8320510600b051f6259954286ea91ef16b5d2b` |
| Fixture file size | 2603 bytes |
| Fixture `verificationTime` | `2026-09-09T12:00:00Z` |
| Parsed verification epoch | `1788955200` |
| Decoded protected header `[15][4]` (`exp`) | `1789038000` |
| Decoded expiry in UTC | `2026-09-10T11:00:00Z` |
| Expiry minus fixture clock | `82800` seconds |
| Generator/checker `NOW_EPOCH` | `1789041600` (`2026-09-10T12:00:00Z`) |
| Constant minus fixture clock | `86400` seconds |

The generator assigns `VERIFICATION_TIME = "2026-09-09T12:00:00Z"` and separately assigns `NOW_EPOCH = 1789041600`. It constructs the expiry using `NOW_EPOCH - ONE_HOUR`. The checker does evaluate expiry, but its `_statement_expired` function compares against its own `NOW_EPOCH`, not the fixture's parsed `verificationTime`. Consequently, the same expiry is one hour before the checker's clock and twenty-three hours after the fixture's clock.

The manifest and fixture embedded in the r12 wheel are byte-identical to the files fetched from the pinned source revision. Wheel SHA-256: `a385488f68b5a856e04b1bc7412d12e1ae4c63ec1bcd20c823ff459cfc1fe9d0`. See `wheel-source-comparison.json`. The generator, checker and fixture were also unchanged at the separately fetched current-main commit `12169cf1fb071325602a8d99f5a9a3294a7d6c01`; see `current-source-comparison.json`.

## Equality boundary

RFC 8392 Section 3.1.4 adopts RFC 7519 Section 4.1.4's expiry processing. With zero clock leeway, expiry applies when `verificationTime >= exp`, including equality. A general expiry witness should therefore use `exp <= verificationTime`; the strict `<` condition misses the equality boundary. An explicit permitted clock-leeway policy would need to be handled separately. This equality observation does not change the reported future-expiry discrepancy.

## Method and reproducibility

`check_expiry_bytes.py` uses a small standard-library CBOR decoder to read the outer COSE_Sign1, its protected-header bytes, and the CWT `exp` value. It parses the fixture's UTC time and compares the two integers. Source constants are read using Python's AST without importing or executing the generator or checker. All input SHA-256 pins are checked before any result is emitted.

Run from this directory after retrieving the pinned files under `sources/`:

```sh
python check_expiry_bytes.py > expiry-byte-report.json
```

The exact source URLs and retrieval digests are in `sources-receipts.json`. `check-execution.json` records the command outcome and one input-substitution control: adding a newline to a temporary copy of the fixture was refused before a report was emitted. The corpus files were not edited.

## Scope

This was a directed check after reading the reported discrepancy and manifest expectation. It was not blind. The script neither imports nor executes Zhao's reader or the corpus implementation. It does not verify statement signatures, receipt signatures, inclusion proofs, or the remaining conformance conditions. The result supports the absence of this particular expiry refusal at the fixture clock; it does not by itself establish a complete `valid` verdict.

## Suggested correction

Derive the numeric time from the same fixed textual time used in the generated fixtures, and have the checker evaluate each fixture's declared clock. Regenerate the corpus from source rather than editing a generated vector. Add checks that the textual and numeric clock representations agree and cover the expiry equality boundary under a stated leeway policy. No upstream files were modified for this report.

## Primary references

- [Pinned fixture](https://github.com/probityai/agent-evidence-vectors/blob/87eae0bddf217e242c1d85c25c6271c5725f819f/corpora/vectors-scitt-cose/statements/vc1d2e16ca13eaeb3.json)
- [Pinned manifest](https://github.com/probityai/agent-evidence-vectors/blob/87eae0bddf217e242c1d85c25c6271c5725f819f/corpora/vectors-scitt-cose/MANIFEST.json)
- [Pinned generator](https://github.com/probityai/agent-evidence-vectors/blob/87eae0bddf217e242c1d85c25c6271c5725f819f/corpora/vectors-scitt-cose/gen_vectors.py)
- [Pinned checker](https://github.com/probityai/agent-evidence-vectors/blob/87eae0bddf217e242c1d85c25c6271c5725f819f/corpora/vectors-scitt-cose/check_vectors.py)
- [Pinned profile, Section 6](https://github.com/probityai/agent-evidence-vectors/blob/87eae0bddf217e242c1d85c25c6271c5725f819f/profiles/scitt-cose.md#6-what-a-consumer-must-check)
- [RFC 8392, Section 3.1.4](https://www.rfc-editor.org/rfc/rfc8392.html#section-3.1.4)
- [RFC 7519, Section 4.1.4](https://www.rfc-editor.org/rfc/rfc7519.html#section-4.1.4)
- [Upstream issue 821](https://github.com/probityai/agent-evidence-vectors/issues/821)
