# Review and fresh replay of wexp-check PR #7

Reviewed revision: `94db3b501c49c0e17d159a41c83c4a40ea067227`.

Review date: 4 December 2026. The fresh replay completed at 17:59 UTC on Linux x86_64 with Python 3.12.16. The current upstream default-branch checkout used for policy and diff review was `fd3470854d09f88a4145af5ca890475735d17176`.

## Disposition

The two issues raised in the [21 November review](https://github.com/WEXP-dev/wexp-check/pull/7#issuecomment-7057779998) are resolved in the reviewed revision. No further change is requested for those issues. This is a technical review result; no public review, comment or merge was performed by this review task.

The metadata now states the working directory and separates the commands reported as originally run from the instructions for a future replay. The explicit checkout added to the replay instructions is identified as an added instruction. The source description correctly distinguishes module-relative paths in `comparison.json` from absolute paths printed to stdout.

## Fresh replay

The six strings in `commands_for_a_replay` were extracted unchanged into `replay-commands.sh` and executed with `bash -e` from a clean directory. `/tmp/wexp-replay` and `/tmp/wexp-replay-out.json` did not exist before execution. No packages were installed, and none of the supplied commands or pins was changed.

| Repository | Actual checked-out revision |
| --- | --- |
| WEXP-dev/wexp-check | `cfe458b5f90c0a95ad1723b7a0dbba1b8d834fae` |
| WEXP-dev/wexp-ref | `56289024c9ee748111f1f1d4f42728ffe04d8d69` |
| WEXP-dev/wexp-vectors | `edd67056873502a2c3cecf5dd2b8db71271c2f57` |

| Check | Observed result |
| --- | --- |
| Unit tests | 37 tests, OK |
| WEXP-CORE-02-VECTORS-001 | 89/89 against expected and 89/89 against wexp-ref |
| WEXP-CORE-02-VECTORS-002 | 35/35 against expected and 35/35 against wexp-ref |
| Comparison driver | Exit 0 with `--baseline comparison.json` |
| Entire `sets` object | Identical to Zhao's saved report and to the repository baseline |
| New report versus Zhao's report | Only the top-level `python` value differs: 3.12.16 versus 3.12.11 |

The saved absolute import paths point into the two prescribed engine checkouts. The new report records the same relative engine paths as Zhao's report.

## Saved-file integrity

| File at the reviewed PR revision | Bytes | SHA-256 |
| --- | ---: | --- |
| `README.md` | 3336 | `f7d8e9475ed30d48b092d9b735e2d96e79b9b631b1cc5a9c2607ba8373a0363c` |
| `RUN-METADATA.json` | 5737 | `938c4b309ed0e069f4dbed326ac837bd9f4bafd01010070e4814fed3cf82fd15` |
| `comparison.json` | 20046 | `eaa7775c714f1b4fbc6b120b8b4fb5501a146d6b7030ffca60738a52741bdbe4` |

The README and comparison file match the sizes and hashes declared in the metadata. `comparison.json` is byte-identical to its version before the correction commit. Only README and metadata changed in that correction commit. The complete PR adds the three record files and changes no appraiser code, corpus or expectation.

## Scope

This is a fresh maintainer-side replay of the published implementations and public expectations. It establishes present reproducibility of the specified replay instructions. It does not independently establish what happened on 19 November, create a new independent implementation, or make wexp-check and wexp-ref independent of their common operator.

No GitHub Actions run, SCITT registration or negative-control run was performed for this historical replay. The existing documented controls were not re-executed because the outstanding review concerned the record and the replay instructions, with no implementation change.

## Repository instructions inspected

The current upstream tree contained no `AGENTS.md`, `CONTRIBUTING` or separate governance/AI-contribution policy. The review inspected `README.md`, `REPRODUCE.md`, `.github/ISSUE_TEMPLATE/replay-note.yml`, `.github/workflows/replay.yml` and `.github/workflows/reproduce.yml`. `git diff --check origin/main...review-pr7` completed successfully.

## Evidence files

- `pre-run-review.json`: recorded pins, environment and historical-file integrity before the replay.
- `replay-commands.sh`: exact six commands extracted from the metadata.
- `replay.stdout.log` and `replay.stderr.log`: unedited command output.
- `replay-exit.json`: observed exit code and completion time.
- `replayed-comparison.json`: unedited comparison output from this replay.
- `review-result.json`: machine-readable checks and limits.
- `evidence-manifest.json`: byte lengths and SHA-256 values of the saved evidence.

Source: [PR #7](https://github.com/WEXP-dev/wexp-check/pull/7), [correction commit](https://github.com/WEXP-dev/wexp-check/commit/94db3b501c49c0e17d159a41c83c4a40ea067227), [Zhao's explanation](https://github.com/WEXP-dev/wexp-check/pull/7#issuecomment-7119959290).
