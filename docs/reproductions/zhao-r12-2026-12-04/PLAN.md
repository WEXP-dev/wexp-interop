# External replay of Zhao's interop kit r12

This preparation pins the exact published archive before executing it. The
expected counts come from the author's public results and are already known.
This is a non-blind external replay of the supplied implementations.

The source is [the r12 release](https://github.com/zhaoxinghua09-cell/lgd-passport/releases/tag/v2026.12.04-interop-cose),
following [the request in WEXP check PR 7](https://github.com/WEXP-dev/wexp-check/pull/7#issuecomment-7416654057).
`SOURCE.json` identifies the archive, its digest and the author's expected counts.

## Procedure

1. Fetch the pinned archive, verify its SHA-256 and size, reject unsafe ZIP paths
   and symlinks, and check every entry of its internal `SHA256SUMS`.
2. From a fresh work directory and virtual environment, run the unchanged
   `bash run.sh`. Package installation is restricted to the bundled wheels by
   `PIP_NO_INDEX=1`; HTTP proxy variables point to a closed local port. These
   settings are process configuration, not a network namespace or proof of
   system-wide network isolation. Where available, trace network syscalls.
3. Preserve the command, stdout, stderr, exit status, reports and the observed
   presence or absence of `who.json` immediately after the original command.
4. Run `verify_frozen.py --from-reports .` as a separately recorded command.
   Create `who.json` separately with `receipt.py`, declaring the relationship
   to the project and the conditions. Do not describe these extra commands as
   output of the original one-command runner.
5. Compare saved totals and the author's frozen per-case digests, and verify
   that the kit's input file hashes remain unchanged.

`replay.py` records these phases. A run creates a new directory and refuses to
overwrite an existing one. The source commit, invocation and all retained
outputs identify each execution. Run it with:

```sh
python3 docs/reproductions/zhao-r12-2026-12-04/replay.py --output /tmp/zhao-r12-new-run
```

The dedicated workflow runs this procedure on this preparation branch and
uploads its records. Downloading the archive and preparing the CI runtime need
network access; the reader/installation phase is separately configured as above.

## Interpretation and related work

The operator acts for Mikhail Sergeev, maintainer of WEXP check. Zhao previously
contributed a replay record there. The operator did not author this kit. This
relationship is disclosed rather than described as absence of all prior contact.
The workflow and local execution are under the same operator's control.

The result concerns only the pinned kit and its declared corpora. It does not
establish independent implementation authorship, blind validation, correctness
of a whole specification, real-world action execution, or WEXP interoperability.
The known 26/27 result preserves a disputed expected answer; it is not 27/27.

A separate byte-level check will examine `vc1d2e16ca13eaeb3` and its own
verification time. Its scope will be the expiry predicate, not whole-statement
validity. The historical WEXP check PR 7 instruction review will have its own
record; it is not a further external replay of this new kit.

This record is outside the completed WEXP experimental-package catalog. It
adds no mapping profile and does not alter historical packages or expectations.
