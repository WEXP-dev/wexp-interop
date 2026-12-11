# Reproduce the bounded checks

There are two different procedures: verify the preserved artifacts, or execute the historical packet. The publication preparation performed only the first. The saved 39/45 reports are historical evidence of the second.

## 1. Verify this carrier without executing the archived code

From this directory, first check the manifest:

```sh
sha256sum -c PACKAGE-MANIFEST.sha256
```

With Python 3.12 and `cryptography` 50.0.0 available, run:

```sh
python3 -B verify_artifacts.py
```

The verifier reads the ZIP without extracting or executing its scripts. It checks the archive digest and member integrity, the internal manifest, the nested historical archive, the three copied inputs, their full canonical signed-object hashes and Ed25519 source signatures, and the saved report counters. It also checks the external package manifest. Its JSON output can be compared with [VERIFICATION.json](VERIFICATION.json). See [VERIFICATION.md](VERIFICATION.md) for the actual preparation environment and limits.

The source-signature check uses only the public key. Its canonicalizer is deliberately restricted to the ASCII strings, integers, booleans, nulls, arrays and objects needed by these fixtures. It is not a general implementation of every Agent Receipts or JSON canonicalization case.

## 2. Execute the pinned historical packet

Use a fresh working directory outside this repository. Extract the entire [original ZIP](source-archive/AMEP-Agent-Receipts-Resource-Attribution-2026-12-03.zip), enter `AMEP-Agent-Receipts-Resource-Attribution-2026-12-03/`, read its README, then run:

```sh
node run.mjs
```

The packet declares Node.js 20 or later; its saved run used Node.js 24.22.3. It includes the required pinned AMEP source subsets and requires no npm install or downloads. The runner first checks its inventory and then runs the baseline and experimental candidate suites. It creates local package-resolution links and writes new outputs to `replay/`; the saved reports remain in `outputs/`. Use a separate extraction so that these runtime products cannot be confused with the published evidence.

An optional broader signature check supplied inside the original packet is:

```sh
python3 scripts/verify-signatures.py
```

That archived check additionally verifies candidate effect signatures and expected failures of the old serialized baseline effects. Neither archived command was run during this publication preparation.

If you execute them, report your runtime, the exact public carrier commit, archive digest, command, exit status and resulting output digests. A replay of this code is external reproduction only if the execution and its provenance support that description. It is not a separately written AMEP implementation.

## 3. Keep version and claim boundaries

The old serialization failure is expected at the archive's two AMEP pins. PR 117 fixed it later. A run against a later AMEP revision is a new procedure that needs new pins and explicit expectations; do not silently replace the vendored source and report it as the original replay.

[EXPECTED-DELTA.json](EXPECTED-DELTA.json) records that this carrier preparation adds no new experimental execution and changes no archived input or result bytes. A future WEXP study would additionally need an explicit mapping, pinned Core/Coverage contracts, frozen expectations and recorded engine execution.
