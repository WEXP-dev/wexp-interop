# RFC 9942 EID 9386 | Replaying the eight AEE examples

Two CDDL engines accepted seven of the eight original Transparent Statements under the published Figure 1. Both accepted all eight after changing only the inclusion path occurrence from + to *. The Figure 3 check on each proof's contents gave the same split. Two Receipt verifiers accepted all eight original Receipts and rejected both negative controls. See [results.txt](results.txt).

## What changes in each control

* TS1 through TS8 are byte slices from the [AEE -04 Appendix A.10 Bundle](https://www.ietf.org/archive/id/draft-thaha-scitt-agent-execution-evidence-04.html#appendix-A.10). The script checks the published digest before slicing. TS1 is 537 bytes at offset 3, counting from zero. One proof under 396 / -1 contains the encoded value [1, 0, []].
* SIZE changes byte 250 of TS1 (byte 253 of the Bundle) from 01 to 02. This changes only the unprotected size. The proof content becomes [2, 0, []]. Both proposed CDDL rules accept this shape. Verification fails because the path lacks a sibling. With no steps, sn stays at 1 in [RFC 9162 Section 2.1.3.2](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.3.2). The signature bytes and the registered entry are unchanged. This experiment does not establish that the signature authenticates tree size.
* EMPTY replaces the collection of proofs at 396 / -1 in the first Receipt with an empty array. Both Figure 1 variants reject it. No proof exists to supply to Figure 3.

The Figure 1 start rule is Signature_With_Receipt. The test follows the inclusion branch through tag 18, label 394, the Receipt and its encoded proof. The only change to each grammar is the occurrence indicator in [EID 9386](https://errata.rfc-editor.org/eid9386/). The original statement and proof bytes are supplied directly to each validator. For Receipt verification the registered entry uses an empty unprotected map and the public Ed25519 example key, as in [the AEE example builder](https://github.com/devinwarp/sijil-ietf/blob/a457decb4c2e76501d0ab141915cdaf5e53beb3d/vectors/test_bundle.py#L139-L157). The two verifiers must return the same detached root for each original. The checks cover these examples only. They do not evaluate issuer signatures, trust policy, consistency proofs, other VDSs or overall AEE conformance.

## Run

Use Python 3.12, Node.js 24 and Ruby 3.3 with development headers. Run in a fresh unpacked directory. The public inputs and dependencies are fetched separately. No private correspondence or signing material is needed.

```sh
set -eu
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
gem install cddl -v 0.12.14 --no-document
npm ci --ignore-scripts --no-audit --no-fund
curl -fsSL https://www.rfc-editor.org/rfc/rfc9942.html -o rfc9942.html
curl -fsSL https://raw.githubusercontent.com/devinwarp/sijil-ietf/a457decb4c2e76501d0ab141915cdaf5e53beb3d/vectors/complete-bundle.cbor -o complete-bundle.cbor
python extract.py rfc9942.html
python replay.py > actual.txt
diff -u results.txt actual.txt
```

If an HTML copy differs, copy the complete published code blocks of [Figure 1](https://www.rfc-editor.org/rfc/rfc9942.html#figure-1) and [Figure 3](https://www.rfc-editor.org/rfc/rfc9942.html#figure-3) to fig1.cddl and fig3.cddl without captions. The scripts check both normalized grammar fingerprints. Set CDDL to the executable path if the Ruby command is outside PATH.

The replay itself runs offline. Ruby cddl 0.12.14 and @cbortech/cbor 0.27.3 must agree on each schema decision. scitt-cose 0.6.0 and @sdxc/scitt 2026.12.14 check each Receipt separately. Any discrepancy stops the run. A successful run prints the matrix and produces no diff. The expected results are specific to the pinned example and versions.
