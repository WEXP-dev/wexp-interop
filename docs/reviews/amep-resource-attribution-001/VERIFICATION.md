# Verification scope

Preparation date: 12 December 2026 (Europe/Moscow).

The publication checks preserve and inspect existing evidence. They do not run the archived AMEP baseline, candidate suite or either WEXP engine. The new [artifact verifier](verify_artifacts.py) is a read-only integrity and source-signature utility, not an AMEP evaluator or an independent protocol implementation.

## Artifact checks

The exact command from this directory is:

```sh
python3 -B verify_artifacts.py
```

[VERIFICATION.json](VERIFICATION.json) records the resulting bounded check. The preparation environment used Python 3.12.16 and `cryptography` 50.0.0. The script reports only deterministic artifact properties; this note supplies the runtime context separately.

The checks cover the 425,307-byte original archive, all 127 ZIP members, all 126 internal SHA-256 entries, the five members of the nested historical archive, and equality between the three external input files and their archive members. All three source signatures are checked under the pinned public fixture key. The full canonical signed-object hashes, including proof, are compared with the retained historical result. This does not recover missing historical formatting or the old ephemeral importer key.

The saved report structures contain 39 baseline checks and 45 candidate checks, with all corresponding saved outcomes passing. Those counts are inspected, not regenerated. The original scripts are not executed by this utility.

## Collection checks

From the repository root, the collection checks are:

```sh
python3 -B scripts/catalog.py --check
python3 -B scripts/verify_collection.py
```

The GitHub Actions workflow runs the repository's pinned verification dependencies and its existing collection controls on the exact PR/event commit. Its run identity and conclusion are recorded by GitHub. These checks validate collection structure and the checks they execute; they do not turn this adjacent review into a cataloged WEXP interoperability experiment.

## Interpretation limits

Checksums establish byte consistency, not a trusted timestamp or authorship. Valid source signatures establish the tested cryptographic relationship under the public fixture key, not real execution or truthful observation. The synthetic authority context stipulates operator relationships. No real TEE, production key, completeness argument, Coverage population or Core appraisal is established here.

The historical draft in the archive and the saved reports retain their dated wording. The external README supplies the current interpretation, including the later upstream fix for the serialization defect. Publication, maintainer review, external reproduction and independent implementation remain separate states.
