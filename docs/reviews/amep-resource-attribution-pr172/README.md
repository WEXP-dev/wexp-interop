# AMEP PR #172: importer attribution follow-up

This supplement preserves bounded checks performed on 12 December 2026 against [AMEP PR #172](https://github.com/stafordtituss/amep/pull/172) at commit `bc6ff6c06f7bb4caa7d14bceaa2e9e4aea8c4b23`. It is a follow-up to the resource-attribution review and its [three published inputs](https://github.com/WEXP-dev/wexp-interop/tree/008fcb830f276595243e8b68009ec37a6905dfc4/docs/reviews/amep-resource-attribution-001).

The new checks execute the author's unchanged JavaScript importer and verifier. They do not constitute an independently authored AMEP implementation, a WEXP mapping or engine run, evidence of real execution, or proof of independent observation. This is publication of retained results; copying them into this supplement is not another run.

## Results

The [author regression output](observed-author-regression.txt) records **3/3 matching results**. All three copied PR inputs match the pinned WEXP input bytes and Git blob identities; [input-integrity.json](input-integrity.json) records their complete hashes. The fixed map imports the missing-target and matching-target receipts as `host:commands` with `resource_from: map`, and refuses the conflicting `host:batch` target.

The [minimal reproduction output](observed-malformed-template.json) records one additional origin-classification defect:

| Map value for the unchanged `host-batch` receipt | Observed import result |
|---|---|
| `host:commands` | Refused because the fixed value conflicts with the signed target |
| `host:commands{` | Imported unchanged with `resource_from: record` |

The second value contains no recognized placeholder. The importer classifies any value containing an opening brace as non-fixed, while its `fill()` routine substitutes only supported complete placeholders. The observed literal therefore gets a record-origin label and bypasses the fixed-map conflict guard. The proposed desired behavior is separate: reject malformed templates, or classify a value with no record substitution as map-derived and apply the fixed-map conflict rule. No authorization outcome is asserted for the malformed resource.

[probe-results.json](probe-results.json) preserves 12 additional predicted observations, including that defect. This is not a count of 12 successful correctness or conformance tests. The probes also show:

- The direct `{target.resource}` template imports either signed target with `resource_from: record`; an absent target prevents import.
- The valid `{issuer.id}` template produces `did:agent:test` with `record` while the issuer's target remains `host:batch`. The flag describes the mapping method, not by itself an issuer assertion of the resulting target.
- Full canonical receipt hashes include `proof` and differ from the profile's proof-excluding `receiptHash`. Changing only proof metadata can preserve the current source signature check while changing the full-object hash. Canonical object identity is distinct from original serialized JSON bytes and from authentication of every proof metadata member.
- A synthetic importer signature survives JSON serialization and parsing and protects the source digest field against an unsigned change. A newly valid signature over a false or missing extension digest can still receive native `preserved`; a separate comparison with the supplied source detects the mismatch or missing reference.
- A different valid receipt with the same receipt ID fails the original full-source digest comparison. The native verifier does not receive that separately supplied receipt in these probes.

The last two observations identify the scope of the current extension. They are not a claim that the native evaluator violates an existing requirement to appraise `source_sha256`. A consumer asserting verified issuer-resource attribution still needs the source receipt, a full canonical digest comparison, the appropriate issuer-key and signature checks, and an accepted mapping and policy.

## Reproduce

Use a fresh working directory containing copies of the scripts and `probe-expectations.json`. Keep the published snapshot unchanged. With Node.js and Git available:

```sh
git clone --no-checkout https://github.com/stafordtituss/amep.git upstream
git -C upstream checkout --detach bc6ff6c06f7bb4caa7d14bceaa2e9e4aea8c4b23
npm --prefix upstream/packages/conformance ci --ignore-scripts --offline --no-audit --no-fund
node upstream/interop/agent-receipts/resource-attribution/run.mjs
node repro-malformed-template.mjs
node probe.mjs
```

The conformance package depends on the local `file:../js` package. The recorded runtime was Node.js 24.24.0 and npm 11.21.3. The minimal script checks the exact checkout commit. The larger probe writes new `probe-results.json` and `probe-artifacts/` files in its working copy. It generates fresh ephemeral synthetic keys, so signature bytes will differ between runs; the checked relationships remain the same. No source-receipt private key is needed.

## Evidence, keys and publication scope

The scripts, input-integrity record, retained observations, synthetic public keys and signed packets are exact copies from the completed local check. The predictions in `probe-expectations.json` were inspection-derived and recorded before the supplemental execution; they were not publicly preregistered and the run was not blind. Commit `689e4374c163c4e025f2db68e6929c17ee7d706d` separately records the author's three-case expectations before the implementation commit in Git history; that ordering does not independently prove when any earlier local execution occurred.

The three source inputs are canonical reconstructions matching the historical complete-object hashes, as documented by the original public review. The original standalone JSON formatting was not retained. This supplement does not rewrite that historical record or its December 3 archive.

The downstream fixtures use newly generated in-memory keys and explicitly stipulated issuer, actor and observer roles/operators. [The retained key set](probe-artifacts/public-keys.json) contains public entries only. Private signing material was not saved. [The signed cases](probe-artifacts/signed-cases.json) are synthetic, are not production credentials, and establish no production trust. They include intentionally invalid or insufficient variants for review.

The broader private conformance diagnostics are outside this selected supplement; no fresh complete 80/80 run is claimed here. Raw correspondence, drafts, private workflow records, local paths, environment snapshots, caches and upstream source checkouts are excluded. See [source pins](SOURCE-PINS.json), [publication scope](PUBLICATION-SCOPE.json), [license scope](LICENSE-SCOPE.md) and [file hashes](PACKAGE-MANIFEST.sha256).
