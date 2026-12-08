# Geographic zone binding: differential appraisal review
Unilateral research preparation; not WEXP conformance or independent interop. 26 expected cases: 13 semantic, 10 synthetic Ed25519, 3 decimal controls. Equal parsed geometry does not identify exact source bytes. A verifier must derive geometry and digest from the same trusted policy bytes. See SOURCES.md and proposed-text.md. No real ZKP, TPM, MNO, certificate chain, commitment opening or general geographic engine. The frozen public composition was executed successfully on 2026-12-08; see REPLAY.md for evidence and limits.

## Reproduce
```sh
set -eu
python3 -m venv .venv
. .venv/bin/activate
python -m pip install cryptography==46.0.4
sha256sum -c VERIFIED.sha256
for n in 1 2; do
  (python appraiser.py && python extended_checks.py) > run-$n.txt
done
cmp run-1.txt run-2.txt
sha256sum -c VERIFIED.sha256
```
Do not use Python -O. Fixed public test seed, synthetic data only. See LICENSE-SCOPE.md.
