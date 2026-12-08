# Reproduce the PR 833 byte, clock and reader checks

This procedure reproduces a directed local study of the SCITT/COSE corpus at
`f235c9ec06b0fd8f4bff1504e412e787865809ee`. It separates three measurements:

1. A separately written byte/time audit and old-to-new identifier mapping.
2. A replay of Zhao's unchanged pinned reader, followed by nine newly signed
   diagnostic inputs around `exp`, `nbf` and receipt `iat`.
3. The upstream corpus checker, its focused tests, and two clean generations.

The saved result is an execution record from 8 December 2026. Reproduction
creates a new run; it does not replace the saved logs or make the study blind.

## Preserved files and representations

[The evidence inventory](evidence/FILE-MANIFEST.json) identifies the selected
files by path, byte count and SHA-256. Every listed file is a byte-for-byte copy
of the executed script or saved local output. No normalized output is presented
as an original. The English column names and CRLF line endings of
[the mapping CSV](evidence/analysis/mapping.csv) are preserved.

| Material | Contents |
|---|---|
| [Byte audit](evidence/analysis/audit.json) | Clock arithmetic, source counts, allowed byte changes, mapping and preservation checks. |
| [Full mapping](evidence/analysis/mapping.json) | All old/new IDs, fixture hashes, time values, changed fields and proof-byte comparisons. |
| [Audit execution receipt](evidence/analysis/execution.json) | Original command, output names, exit status, script hash and generated artifact hashes. |
| [Original generated source pins](evidence/analysis/source-pins.json) | Exact source and fixture identities emitted by the audit; retained because the execution receipt hashes this file. |
| [Reader report](evidence/reader/corrected-harness-report.json) | Full harness output for the 28-member corrected corpus. |
| [Boundary plan](evidence/reader/boundary-plan.json) and [results](evidence/reader/boundary-results.json) | Nine signed, out-of-corpus controls; expectations were written before the supplied reader and upstream checker were executed on them. |
| `evidence/reader/boundary-inputs/` | The nine exact diagnostic inputs, signed with the published fixture test keys. They are not added upstream corpus members. |
| [Upstream summary](evidence/upstream/summary.json) | Checker/test commands and two generations, with a digest for each generated output. |
| `evidence/upstream/initial-attempt/` | Earlier setup failure and the first test output, retained rather than overwritten. |
| `scripts/` | Exact scripts used for the final recorded audit, reader/boundary run and upstream checks. |

Absolute `/workspace/...`, `/tmp/...` and runtime paths in saved logs identify
the historical execution environment. They are retained as data and are not
instructions to access those locations. New executions will record different
paths and timestamps. Public upstream sources are retrieved by commit below;
the original corpus fixtures and Zhao's implementation are not vendored here.

To verify the selected preserved files, run this from the directory containing
this document:

```sh
python3 - <<'PY'
from pathlib import Path
import hashlib, json
root = Path.cwd()
manifest = json.loads((root / 'evidence/FILE-MANIFEST.json').read_text())
for item in manifest['files']:
    data = (root / item['path']).read_bytes()
    assert len(data) == item['bytes'], item['path']
    assert hashlib.sha256(data).hexdigest() == item['sha256'], item['path']
print(f"Verified {len(manifest['files'])} preserved files")
PY
```

This checks file preservation, not whether the reported observations are true.

## Source and environment identities

| Source role | Pinned revision |
|---|---|
| Historical v0.39.0 corpus | `87eae0bddf217e242c1d85c25c6271c5725f819f` |
| Historical v0.40.0 corpus | `67bf0158810bd224f50f9d6ee4689d8ea3ce2e6f` |
| Uncorrected 28-member main snapshot | `ec9ff76cfdad65390be2d28eb57b45a0b7db9681` |
| Corrected PR 833 snapshot | `f235c9ec06b0fd8f4bff1504e412e787865809ee` |
| Zhao reader, `zhaoxinghua09-cell/lgd-passport` | `0dc0f3213f2a611b9c35afa8ca796adfefa50281` |

The recorded runtime was Python 3.12.16 with `cbor2==5.9.0`,
`cryptography==50.0.0`, `pycose==1.1.0` and `pytest==9.2.0`.
The [reader environment](evidence/reader/environment.json) and
[upstream environment](evidence/upstream/environment.json) preserve the actual
versions and platform. These direct dependency pins are not a complete
transitive dependency lock. In particular, preserve `cbor2<6`: the source
documents a pycose compatibility issue with cbor2 6.

The exact scripts retain their original workspace-relative assumptions.
Stage them in a fresh directory as shown below instead of editing the scripts
to make them run in this publication directory. The clone named
`agent-evidence-vectors`, the detached worktree named `pr833`, and the staged
`evidence/` paths are intentional.

## Prepare a fresh workspace

Run from the directory containing this document. Use Python 3.12.16 when
matching the recorded interpreter exactly. Fetching public sources and
installing dependencies require network access; the study asserts no network
isolation for its original run.

```sh
SCITT_RECORD_ROOT="$PWD"
SCITT_REPLAY_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/scitt-cose-pr833.XXXXXX")"
export SCITT_RECORD_ROOT SCITT_REPLAY_ROOT

python3.12 -m venv "$SCITT_REPLAY_ROOT/venv"
"$SCITT_REPLAY_ROOT/venv/bin/python" -m pip install \
  cbor2==5.9.0 cryptography==50.0.0 pycose==1.1.0 pytest==9.2.0

git clone https://github.com/probityai/agent-evidence-vectors.git \
  "$SCITT_REPLAY_ROOT/agent-evidence-vectors"
git -C "$SCITT_REPLAY_ROOT/agent-evidence-vectors" fetch origin \
  87eae0bddf217e242c1d85c25c6271c5725f819f \
  67bf0158810bd224f50f9d6ee4689d8ea3ce2e6f \
  ec9ff76cfdad65390be2d28eb57b45a0b7db9681 \
  f235c9ec06b0fd8f4bff1504e412e787865809ee
git -C "$SCITT_REPLAY_ROOT/agent-evidence-vectors" worktree add --detach \
  "$SCITT_REPLAY_ROOT/pr833" f235c9ec06b0fd8f4bff1504e412e787865809ee

git clone --no-checkout https://github.com/zhaoxinghua09-cell/lgd-passport.git \
  "$SCITT_REPLAY_ROOT/lgd-passport-source"
git -C "$SCITT_REPLAY_ROOT/lgd-passport-source" fetch origin \
  0dc0f3213f2a611b9c35afa8ca796adfefa50281

mkdir -p "$SCITT_REPLAY_ROOT/evidence/analysis" \
  "$SCITT_REPLAY_ROOT/evidence/prior" \
  "$SCITT_REPLAY_ROOT/evidence/runs/upstream"
git -C "$SCITT_REPLAY_ROOT/lgd-passport-source" show \
  0dc0f3213f2a611b9c35afa8ca796adfefa50281:interop/scitt_cose_reader.py \
  > "$SCITT_REPLAY_ROOT/evidence/prior/scitt_cose_reader.py"

cp "$SCITT_RECORD_ROOT/scripts/audit_corpus.py" \
  "$SCITT_REPLAY_ROOT/evidence/analysis/"
cp "$SCITT_RECORD_ROOT/scripts/run_reader_and_boundaries.py" \
  "$SCITT_REPLAY_ROOT/evidence/analysis/"
cp "$SCITT_RECORD_ROOT/scripts/run_upstream_checks.py" \
  "$SCITT_REPLAY_ROOT/evidence/runs/upstream/"
```

The reader script's SHA-256 must be
`0ffa222e2cf07a8136e9448fa1d62264b414239ec7fce043870d75f27be7b2a5`.
The reader/boundary runner enforces that hash and the corrected corpus commit.
The audit reads all four revisions through Git object IDs rather than the
clone's current working tree.

## Run the three measurements

### A. Byte/time audit and identifier mapping

```sh
"$SCITT_REPLAY_ROOT/venv/bin/python" \
  "$SCITT_REPLAY_ROOT/evidence/analysis/audit_corpus.py" \
  > "$SCITT_REPLAY_ROOT/evidence/analysis/audit.stdout.json"
```

The script materializes the pinned inputs under the new workspace's
`evidence/inputs/`, reconstructs a 28-pair mapping from normalized decoded
content, checks every allowed change, and writes the audit, JSON/CSV mapping
and source-pin output. It does not import the upstream generator/checker or
Zhao's reader. One normalized collision is resolved with a separately coded
Merkle-root calculation and the cryptography Ed25519 primitive. That limited
cryptographic discrimination is not a complete signature or proof audit.

Compare the new `audit.json`, `mapping.json`, `mapping.csv` and
`source-pins.json` with the corresponding files in `evidence/analysis/` here.
The recorded `execution.json` is historical metadata, not an artifact emitted
by the audit script; record a new invocation separately if publishing a replay.

### B. Unchanged reader and nine signed boundary controls

```sh
"$SCITT_REPLAY_ROOT/venv/bin/python" \
  "$SCITT_REPLAY_ROOT/evidence/analysis/run_reader_and_boundaries.py" \
  --repo "$SCITT_REPLAY_ROOT/pr833" \
  --reader "$SCITT_REPLAY_ROOT/evidence/prior/scitt_cose_reader.py" \
  --output "$SCITT_REPLAY_ROOT/evidence/runs/reader"
```

This invokes the pinned upstream harness with Zhao's unmodified reader. It then
constructs nine fresh diagnostic statements from the corpus base input using
the published test keys. It keeps `verificationTime` fixed, sets each target
claim to one second before, equal to, or one second after it, re-signs the
statement and receipt, and creates a valid single-leaf inclusion proof. The
non-target receipt time remains consistent. Thus the expiry-equality control
does not depend on moving the verification clock before an unchanged receipt's
registration time.

The diagnostic construction imports no upstream generator. Expectations are
saved before the supplied reader and upstream checker run on those inputs;
they are not a preregistered or blind external expectation set. The corpus
checker is then loaded as a subject of measurement.

The recorded result is 28/28 on the official corrected corpus and one
profile-time mismatch among the nine diagnostics: `diagnostic-exp-equal`.
Zhao's pinned reader uses `T > exp`, so it accepts equality. The corrected
profile and checker require refusal at `T >= exp`. The reader handles the
`nbf` equality direction correctly.

The future-`iat` diagnostic is reported separately. It violates the corpus
checker's receipt-chronology rule, while `iat == T` is consistent. This study
does not invent a universal profile rejection merely from the presence of a
future `iat`. The missing-`iat` indeterminate member remains an intentional
profile boundary. None of the nine diagnostics is an official corpus member.

### C. Upstream checks and two clean generations

```sh
"$SCITT_REPLAY_ROOT/venv/bin/python" \
  "$SCITT_REPLAY_ROOT/evidence/runs/upstream/run_upstream_checks.py"
```

The exact orchestrator runs the upstream checker with `--json` and pytest on
`corpora/vectors-scitt-cose/tests` plus `tests/test_epoch_literals.py`. It sets
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` only for pytest, excluding unrelated plugins.
It also generates the corpus twice in separate temporary directories that
contain the generator, its digest helper, the root predicate manifest and an
empty `statements/` directory. It compares all 30 emitted files against the
pinned commit and against each other. It records a clean worktree before and
after the run.

The saved outcome is 37 passing tests, a successful 28-member checker, and two
byte-identical generations of 28 vector files plus `MANIFEST.json` and
`INDEX.md`. The resulting corpus digest is
`2930066c05045601b7a3702d3bd8c058ca798f7a82ecdae7dc99b04ae98f81dd`.
This is a focused run, not the repository's complete CI or release pipeline.

The first generation attempt omitted the empty `statements/` directory from
the reviewer's scratch layout and stopped before writing files. The corrected
layout above resolves that setup error without changing upstream source.
The first pytest run passed all 37 tests but autoloaded a system anyio plugin
that emitted a pytest API deprecation warning. The final focused run excluded
external plugin autoload and passed without warnings. Original records of
both setup outcomes are retained under `evidence/upstream/initial-attempt/`.

## Compare results without rewriting history

Fixture bytes, diagnostic input hashes, mapped IDs, claim values, expected
codes, observed verdicts and generated-file hashes are the comparison targets.
New command records, environment paths, timestamps and temporary directory
names will differ. Preserve those new records as a separate run instead of
editing the old ones to appear current. The supplied reader is an external
implementation, but this execution is a directed same-operator replay of it.
It does not establish a fresh author-performed Zhao run, blind independence,
production SCITT registration, global CWT conformance, source observation
truth, or log completeness.
