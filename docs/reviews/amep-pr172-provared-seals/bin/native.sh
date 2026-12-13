#!/usr/bin/env bash
# Usage: bash native.sh FRESH_CHECKOUT_DIR NEW_RESULTS_DIR VERSION [LOCAL_REPO_OR_URL]
set -eu
scripts="$(cd "$(dirname "$0")" && pwd)"
fix=87ac1139cedfdd79adbca9501a8a3e7205cdaaf0
tree=fa44e6a6dcf1ebe2a0acca108541594abb8347d9
dest=$1
mkdir "$2"
out="$(cd "$2" && pwd)"
test "$(node -p process.versions.node)" = "$3"
case "$3" in
 24.11.1) test "$(sha256sum "$(command -v node)" | cut -d' ' -f1)" = 5796fd9700e83170bc7ddfdf7f18858c794a9f91cb39dd6f9e95060b292f2563 ;;
 22.16.0|26.13.1) ;;
 *) exit 2;;
esac
for cmd in git node openssl jq xxd shasum npm python3; do command -v "$cmd" >/dev/null; done
{
  date -u +%FT%TZ
  uname -sm
  node -p 'process.version+" bundled OpenSSL "+process.versions.openssl'
  echo "node_sha256 $(sha256sum "$(command -v node)" | cut -d' ' -f1)"
  echo "npm $(npm --version)"
  openssl version
  jq --version
  (xxd --help 2>&1 || true) | head -1
  git --version
} > "$out/environment.txt"
git clone -q --no-checkout "${4:-https://github.com/stafordtituss/amep.git}" "$dest"
cd "$dest"
git checkout -q --detach "$fix" || { git fetch origin "$fix"; git checkout -q --detach "$fix"; }
python3 -B "$scripts/tree.py" "$fix" "$tree" > "$out/before.json"
npm --prefix packages/conformance ci --offline --ignore-scripts --no-audit --no-fund > "$out/install.log" 2>&1
reg=0
node interop/agent-receipts/resource-attribution/run.mjs > "$out/regression.log" 2>&1 || reg=$?
echo "$reg" > "$out/regression-exit.txt"
status=0
(cd packages/conformance && OPENSSL="$(command -v openssl)" node --test --test-reporter=tap test/conformance.test.mjs test/observed-effect.test.mjs test/pipelock.test.mjs) > "$out/conformance.log" 2>&1 || status=$?
echo "$status" > "$out/exit.txt"
python3 -B "$scripts/tree.py" "$fix" "$tree" > "$out/after.json"
cmp "$out/before.json" "$out/after.json"
date -u +%FT%TZ > "$out/finished.txt"
tail -9 "$out/conformance.log"
test "$reg" = 0 && test "$status" = 0
