# AMEP PR #172: full native rerun at 1c2be1d

This separate cross-specification composition review preserves the completed 12 December 2026 local replay of the upstream Agent Receipts importer regression and the entire 80-test conformance package. It follows the [original review](https://github.com/WEXP-dev/wexp-interop/tree/15bce03af72e91e13c08714a066dbe93a5273e1e/docs/reviews/amep-resource-attribution-pr172) and does not alter it. The upstream target is [AMEP PR #172, commit 1c2be1d](https://github.com/stafordtituss/amep/commit/1c2be1da6f21fccd8d7c0949043a72c30bd0813a). Attribution: Mikhail Sergeev.

## Observations

| Runtime | Completed runs | Fixed map | Templates | Conformance per run |
|---|---:|---:|---:|---|
| Node 22.16.0 | 2 | 3/3 | 7/7 | 76 pass, 1 fail, 3 skip |
| Node 24.11.1 | 2 | 3/3 | 7/7 | 79 pass, 1 fail, 0 skip |

The four original runner outputs are byte-identical. Within each runtime the two completed conformance runs have identical per-test statuses; each exits 1. The reference JavaScript CLI test passed on the root suite of 785 vectors (202 positive and 583 must-reject). This is not a claim about all other AMEP suites. The three source signatures were separately verified with Python cryptography and all three canonical signed objects matched the retained inputs. The original runner's ten rows were also compared separately against the pinned expected files. The seven additional expected rows were committed at d996f1536e651f3d81395289930250a17baf5c14, before the implementation change in Git history; this is not evidence of the time of all local execution.

The malformed-template defect identified in the prior review is resolved in the tested path: malformed braces are refused, a conflicting fixed map is refused, direct target templates preserve the named target, and the issuer template records the actual substituted field. The README at the reviewed head explains mapping method versus issuer target, canonical object versus original serialized bytes, and the recipient's source-validation obligations. No remaining objection is raised on those scoped review points.

## Runtime boundary

The sole failure is the Provared sample-book test (packages/conformance/test/conformance.test.mjs:287). In Node 24.11.1 with bundled OpenSSL 3.5.4, loading the fixture's AKP JWK with alg SLH-DSA-SHA2-256s returns ERR_INVALID_ARG_VALUE; the accepted algorithms listed are ML-DSA-44/65/87. The capability probe generates an SLH-DSA key but its JWK export returns ERR_CRYPTO_JWK_UNSUPPORTED_KEY_TYPE. ML-DSA-87 generation and JWK round trip work. The test reports an additional notChecked entry for the seal. This establishes a limitation of the tested runtime, not an invalid seal signature. Node 22 lacks the ML-DSA-87 capability and skips three additional Provared tests. The profile, failing test file and fixture are unchanged between bc6ff6c and 1c2be1d (see source pins). The maintainer reported 80/80; that result has not been reproduced here. The exact successful runtime/build is an open question. The unrelated failure is retained, not waived or counted as passing.

## Reproduce

Use a fresh working directory for each run. Node >=20 is declared by the package; the recorded Node 24 build does not support the required SLH-DSA JWK import. Use the exact runtime under investigation, npm, OpenSSL 3, jq and xxd; the recorded Linux x86_64 environment used npm 10.9.2, system OpenSSL 3.5.5, jq 1.7 and BusyBox 1.37.0 xxd. The only package dependency is the local file:../js package. Select the intended Node on PATH before running. No upstream source, tests or verifier are patched.

```sh
git clone --no-checkout https://github.com/stafordtituss/amep.git upstream
git -C upstream checkout --detach 1c2be1da6f21fccd8d7c0949043a72c30bd0813a
git -C upstream rev-parse HEAD HEAD^{tree}
cd upstream
npm --prefix packages/conformance ci --offline --ignore-scripts --no-audit --no-fund
node interop/agent-receipts/resource-attribution/run.mjs > ../regression.log 2>&1
cd packages/conformance
OPENSSL="$(command -v openssl)" node --test --test-reporter=tap test/conformance.test.mjs test/observed-effect.test.mjs test/pipelock.test.mjs > ../../../conformance.log 2>&1
printf '%s\n' "$?" > ../../../exit.txt
```

The actual source ZIP's complete 1,545-file tree was reconstructed against GitHub's pinned tree, restoring the three executable modes from Git metadata; every tracked file and mode was checked again after each of the four completed runs. See [SOURCE-PINS.json](SOURCE-PINS.json). The original archive is obtained separately from upstream, not vendored here. The separate interrupted invocation is recorded but not counted as a completed run.

## Retained evidence and verification

[observed-logs.tar.xz](observed-logs.tar.xz) contains 29 retained technical log/metadata files and LOG-PROVENANCE.json. The five affected files are public representations with two local absolute path patterns replaced (scratch-tree prefix and Node 24 binary path); test text, timings, outcomes and exit codes are unchanged. Other members preserve their original bytes. Both original and projected SHA-256 hashes are recorded per member. The original complete local archive and source manifest are separately retained; neither is republished. The new public carrier is not another execution.

```sh
python3 -B verify.py
tar -xJf observed-logs.tar.xz -C /path/to/empty-directory
```

The verifier checks the retained archive and member hashes, all four test summaries and status equality, and the regression outputs. It does not run AMEP or independently authenticate the historic execution. No independent AMEP implementation, blind test, WEXP mapping/conformance, production execution, independent observation, standardization or maintainer endorsement is claimed. This adjacent review is outside the experimental catalog. See [license scope](LICENSE-SCOPE.md) and [file hashes](PACKAGE-MANIFEST.sha256).
