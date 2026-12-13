# Reproduce the Provared seal review

Run the commands from this directory in a full checkout of wexp-interop. The read-only check uses the neighboring historical archive.

## Check the delivered evidence offline

Run from this directory with Python 3. Use a separate directory for new outputs.

```bash
python3 -B bin/verify.py
```

This checks hashes, TAP totals, all status lines in the paired native suite runs, the change against four historical runs, the recorded API observations and the separate patch controls. It checks consistency of the supplied evidence. It cannot authenticate when or by whom the logs were generated. There are no upstream binaries, repository mirrors or private test keys in this kit.

## Repeat the primary run

Use Bash on Linux x86_64. For a fresh setup, use a new temporary path. The setup below targets Debian 13 with Git 2.47.3, jq 1.7, Python 3, shasum, curl, dpkg-deb, tar and xz available under the normal system paths. It downloads pinned Node archives and three Debian packages to a new directory, checks SHA-256 and unpacks without installing system software. Network access is needed for those downloads and for the Git repository. Package installation for AMEP itself is offline. Use a path without spaces. The setup uses the npm 10.9.2 CLI bundled with Node 22 under the selected Node executable.

```bash
set -e
kit="$PWD"
work=$(mktemp -d)
bash "$kit/bin/setup.sh" "$work/tools" --also26
git clone --no-checkout https://github.com/stafordtituss/amep.git "$work/upstream"
git -C "$work/upstream" fetch origin 87ac1139cedfdd79adbca9501a8a3e7205cdaaf0
git -C "$work/upstream" checkout --detach 87ac1139cedfdd79adbca9501a8a3e7205cdaaf0
(
  source "$work/tools/use-env" 24.11.1
  for n in 1 2; do
    dir="24.11.1-$n"
    bash "$kit/bin/native.sh" "$work/$dir" "$work/out-$dir" 24.11.1 "$work/upstream"
    echo "996d8135b8a4173ae6f42704e8d63e9dadf4181cef382ba9305d60c1a9638569  $work/out-$dir/regression.log" | sha256sum -c -
    node "$kit/bin/books.mjs" "$work/$dir" > "$work/$dir.json"
    cmp "$work/$dir.json" "$kit/probes/24.11.1-1.json"
  done
  node "$kit/bin/pair.mjs" "$work/24.11.1-1" "$kit/probes/public-pair.json" > "$work/pair24.json"
  cmp "$work/pair24.json" "$kit/probes/pair-24.11.1.json"
)
echo "$work"
```

To run only on Node 24, omit `--also26`. If the matching tools are already installed, use a clean PATH instead of setup and activation. The 24.11.1 runner deliberately checks the Linux binary SHA-256 recorded in the earlier review. `native.sh` always uses a new detached checkout. It checks every tracked blob and Git mode before installation and after the suite. TAP timings vary. Compare test statuses, not entire TAP files.

## Additional controls

These commands reuse the variables from above. The two calls to `pair.mjs` below use the same signed data. Only the explicit `--selective` process induces a JWK load failure for individual SLH keys. It restores the crypto function and checks both seals again. The standard suite runs in other processes without this intervention. Use new directory names to repeat.

```bash
(
  source "$work/tools/use-env" 26.13.1
  bash "$kit/bin/native.sh" "$work/26.13.1-1" "$work/out-26.13.1-1" 26.13.1 "$work/upstream"
  node "$kit/bin/books.mjs" "$work/26.13.1-1" > "$work/26.13.1-1.json"
  node "$kit/bin/pair.mjs" "$work/26.13.1-1" "$kit/probes/public-pair.json" > "$work/pair26.json"
  node "$kit/bin/pair.mjs" "$work/26.13.1-1" "$kit/probes/public-pair.json" --selective > "$work/selective.json"
  cmp "$work/pair26.json" "$kit/probes/pair-26.13.1.json"
  cmp "$work/selective.json" "$kit/probes/pair-selective.json"
)
(
  source "$work/tools/use-env" 22.16.0
  status=0
  bash "$kit/bin/native.sh" "$work/22.16.0-1" "$work/out-22.16.0-1" 22.16.0 "$work/upstream" || status=$?
  test "$status" = 1
  test "$(cat "$work/out-22.16.0-1/exit.txt")" = 1
  tail -9 "$work/out-22.16.0-1/conformance.log"
  node "$kit/bin/books.mjs" "$work/22.16.0-1" > "$work/22.16.0-1.json"
)
(
  source "$work/tools/use-env" 24.11.1
  git clone -q --no-checkout "$work/upstream" "$work/parent"
  cd "$work/parent"
  git checkout -q --detach 1c2be1da6f21fccd8d7c0949043a72c30bd0813a
  npm --prefix packages/conformance ci --offline --ignore-scripts --no-audit --no-fund
  node "$kit/bin/books.mjs" "$PWD" > "$work/parent.json"
  cmp "$work/parent.json" "$kit/probes/parent.json"
)
python3 -B bin/roots.py "$work/24.11.1-1" probes/public-pair.json
```

The retained pair consists of two synthetic signed entries, with separate recorder keys, assembled around unchanged lines 0–4 of the upstream sample. The script `bin/make-pair.mjs` under Node 26 can generate a new pair using the checkout as its only argument. Its output is randomized. Use the included pair for byte-for-byte replay. The Python root check independently computes the two whole-book roots, the covered prefix roots and the link between seals.

For a separate Ed25519 check use a Python environment with `cryptography` (50.0.0 here). The serialization check is limited to these three objects. It is not a general JCS implementation.

```bash
python3 -B bin/imports.py "$work/24.11.1-1" "$work"/out-*/regression.log
```

## Optional patch in a separate checkout

The patch changes one production line and its tests. To reproduce the failing control, apply only the test diff with `git apply --include=packages/conformance/test/conformance.test.mjs` in another clean copy and run the test matching `a wrong-length SLH-DSA` under Node 24. The test-only run failed at the first missing problem. The following commands test the complete patch. For the additional focused Node 22 check, use the same test-name filter on Node 22.16.0. It exits 1 because the sample countersignature count still fails.

```bash
(
  source "$work/tools/use-env" 24.11.1
  git clone -q --no-checkout "$work/upstream" "$work/optional"
  cd "$work/optional"
  git checkout -q --detach 87ac1139cedfdd79adbca9501a8a3e7205cdaaf0
  git apply --check "$kit/optional/slh-length.patch"
  git apply "$kit/optional/slh-length.patch"
  npm --prefix packages/conformance ci --offline --ignore-scripts --no-audit --no-fund
  cd packages/conformance
  for version in 24.11.1 26.13.1; do
    source "$work/tools/use-env" "$version"
    OPENSSL="$(command -v openssl)" node --test --test-reporter=tap --test-name-pattern='import-book: Provared' test/conformance.test.mjs
    OPENSSL="$(command -v openssl)" node --test --test-reporter=tap test/conformance.test.mjs test/observed-effect.test.mjs test/pipelock.test.mjs
  done
)
```
