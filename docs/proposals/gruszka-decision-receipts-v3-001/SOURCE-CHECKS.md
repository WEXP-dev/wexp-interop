# V3 source checks

## Evidence retained from November 24–25

[The November 24 report](history/integrity-11.json) is the original byte-for-byte record (SHA-256 `925308b5c6a49ea9ced6e478c43233947b56ce10036592e1d23cf7a93ede5400`). It records the −11 archive and all 1,430 manifest entries, the three V3 envelope digests in −11 Figure 3 and the checks then performed. At that date no package verifier, signature verification or Core appraisal had run in this preparation. The attribution and questions in [issue 43](https://github.com/WEXP-dev/interop-test-lab/issues/43) concern −11.

| Earlier material used for this revision | SHA-256 |
|---|---|
| Nov 25 mapping note | `a0e3499799caa2056b1e9c4cd786193d889de968fdb09bc0bd3cee6edc637e7c` |
| Four-case plan | `4b48427dce792ceb255cceb98c761a5ed587c04ee5fde18339ac7cea490b5e1f` |
| INPUT-CANDIDATES.md | `a1470df8465e15a9d3d152c6f2fd0b33e89409968ae05213c3473b0bfa3fc77a` |
| Planning fragments (JSON) | `fb3bf6ec631758af711a7ed1e1cc2182b93e073232789766196788c1b7b0b6f0` |

The four groups, decision-scoped target coordinates and descriptive relation vocabulary come from these materials. The two earlier repository patches concerned proposal tooling and an AER-1 follow-up. The only commit for this proposal on the inspected PR branch is the scaffold at `2fd1e213f6fe5fbd5161953e589df92a63bf47e1`.

## November 29 comparison

[SOURCE-PINS.json](SOURCE-PINS.json) separates the active draft and archive from the historical versions. Both archived IETF texts, the Core text and XML, and both A.5 archives were downloaded. Every regular file except the manifest itself was listed once and matched. Both sets of three envelope digests and signed-payload roots, key labels, signatures, complete predicates, source command arguments and the exhaustive decoded leaf diff are in [SOURCE-COMPARISON.json](SOURCE-COMPARISON.json). V1-good is included as a reference for the wrong binding.

| Source | Bytes | SHA-256 | Manifest entries checked |
|---|---:|---|---:|
| Decision Receipts −11 TXT | 184834 | `b37fab5601af97c23108afb1bb1043dc5902960cda64803296ace5c258038ac5` | — |
| Decision Receipts −12 TXT | 158339 | `12482dd20ff0ba7203685a98520af322872e92fe337ed000359b1a3a5bb96499` | — |
| −11 A.5 archive | 368979 | `1e413b5b5885627a4c072752d3c753846f052e2038434d720bf09de8b48e225d` | 1430 |
| −12 A.5 archive | 383886 | `baedffe6afc20c48ee8430ba57e76e73ac0d904cfde4a74ed416c979160c64d0` | 1434 |

To reproduce the comparison, save both URLs in `test_archives` as local files and pass them in revision order. The script reads tar members without extracting or executing them. It checks the archive pins before examining their members.

```sh
python3 verify_sources.py /path/to/11.tar.gz /path/to/12.tar.gz
```

### Source verifier replay

The Go verifier from **each archive** was built with Go 1.24.7 on Linux/amd64 and run offline against that same revision. The two distinct V3 pair invocations are the exact `verifier.argv` entries for V3-good and V3-bad in `inputs.json`. V3-decision repeats the good pair's argv. Section 3.2 was also tested on the −12 decision alone for C5, as an additional mapping check. The `proofbundle` commands, the rest of the archive's test cases and both Core appraisers are outside this replay.

| Revision | Input | Exit | Source result observed |
|---|---|---:|---|
| −11 | V3-decision + good | 0 | PASS bound to the −11 V3 decision payload root |
| −11 | V3-decision + bad | 1 | FAIL outcome step 4, −11 V1-good root in decisionRef |
| −12 | V3-decision + good | 0 | PASS bound to the −12 V3 decision payload root |
| −12 | V3-decision + bad | 1 | FAIL outcome step 4, −12 V1-good root in decisionRef |
| −12 | V3-decision alone, §3.2 | 0 | PASS content root `6dbf32aa17c9f4bae17fe423e063ea472aa14f556a320383267e6cd2c43057f4` |

After checking the archives above, extract each into its own directory. From the corresponding archive root, the following commands reproduce the two pair checks. Go refers to the Go programming language toolchain. A.3 defines the semantic failure step. The observed exit code here belongs to the bundled Go verifier.

```sh
(cd verifier && CGO_ENABLED=0 GOPROXY=off GOTOOLCHAIN=local go build -buildvcs=false -trimpath -o ../adrverify .)
python3 - <<'PY'
import json
import subprocess
from pathlib import Path

vectors = {v["name"]: v for v in json.loads(Path("inputs.json").read_bytes())["vectors"]}
for name, code, prefix in [("V3-good", 0, "PASS bound to decision"),
                           ("V3-bad", 1, "FAIL outcome step 4:")]:
    result = subprocess.run(["./adrverify", *vectors[name]["verifier"]["argv"]],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(name, result.returncode, result.stdout.strip())
    if result.returncode != code or not result.stdout.startswith(prefix):
        raise SystemExit(1)
PY
```

Additional −12 decision-only check, from its archive root:

```sh
./adrverify decision -policy vectors/trust-policy.json \
  -pub 'TWfs75IN1In3CNI8TnyIOUHgtwilOPGcRFQLJ670CJc=' -signer gate-1 \
  -aud observer-1 -nonce dec-0003 -t 2026-10-15T09:11:00Z vectors/v3-decision.dsse.json
```

Independent recomputation in this revision covers byte digests, leaf comparisons and bindings. Source-procedure verdicts above come from replaying the publisher's implementation. The exact historical files used by the external participant for their own recomputation remain an author-review question.

## December 2 external confirmation — recorded December 9

The source author [confirmed the historical file identity](https://github.com/WEXP-dev/interop-test-lab/issues/43#issuecomment-7357232742):
the November 23 recomputation used the same −11 archive, manifest and 1,430 entries
recorded above. The reply also confirms the −12 comparison at proposal head
`e5f609e9f4d9ab0ebcddbccacbf33dd8d897cea3`, the changed decision and V1 roots,
the target digest and the checked source-step readings. It answers the historical
question left open at the end of the November 29 record.

This later confirmation does not change the historical bytes, add a new source
verifier or Core run here, or establish observer placement and boundary control.
The retained −12 scope and the review before freeze are recorded in
[OPEN-QUESTIONS.md](OPEN-QUESTIONS.md).
