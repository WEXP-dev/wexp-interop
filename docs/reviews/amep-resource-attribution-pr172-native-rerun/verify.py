#!/usr/bin/env python3
"""Verify retained evidence, not a new execution. MIT."""
import hashlib
import json
import re
import tarfile
from pathlib import Path

root = Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()
for line in (root / "PACKAGE-MANIFEST.sha256").read_text().splitlines():
    digest, name = line.split("  ", 1)
    assert sha((root / name).read_bytes()) == digest, name
pins = json.loads((root / "SOURCE-PINS.json").read_text())
archive = root / "observed-logs.tar.xz"
assert sha(archive.read_bytes()) == pins["observed_logs_sha256"]
with tarfile.open(archive, "r:xz") as tar:
    members = tar.getmembers()
    assert len(members) == 30 and all(m.isfile() for m in members)
    assert len({m.name for m in members}) == len(members)
    data = {m.name: tar.extractfile(m).read() for m in members}
provenance = json.loads(data.pop("LOG-PROVENANCE.json"))
assert set(data) == set(provenance["files"]) and len(data) == 29
assert provenance["source_manifest_sha256"] == pins["source_manifest_sha256"]
assert provenance["private_package_sha256"] == pins["retained_local_results_zip_sha256"]
for name, info in provenance["files"].items():
    assert sha(data[name]) == info["published_sha256"] and len(data[name]) == info["size"]
    if not info["path_projection"]:
        assert info["original_sha256"] == info["published_sha256"]
assert sum(bool(x["path_projection"]) for x in provenance["files"].values()) == 5
reference = data["regression-1.log"]
for prefix, version, passed, skipped in [("node22/", "22.16.0", 76, 3), ("", "24.11.1", 79, 0)]:
    rows = []
    for i in (1, 2):
        assert data[f"{prefix}regression-{i}.log"] == reference
        assert data[f"{prefix}exit-{i}.txt"].strip() == b"1"
        log = data[f"{prefix}conformance-{i}.log"].decode()
        counts = {k: int(v) for k, v in re.findall(r"^# (tests|suites|pass|fail|cancelled|skipped|todo) (\d+)$", log, re.M)}
        assert counts == {"tests":80,"suites":11,"pass":passed,"fail":1,"cancelled":0,"skipped":skipped,"todo":0}
        rows.append([l.strip() for l in log.splitlines() if re.match(r"^\s*(?:not )?ok \d+ - ", l)])
        assert "not ok 1 - the sample book passes the format's own checks, with the format's own fingerprints and counts" in rows[-1]
        assert "ok 1 - the reference JavaScript verifier agrees on every vector" in rows[-1]
        assert data[f"{prefix}signatures-{i}.log"] == data["signatures-1.log"]
    assert rows[0] == rows[1]
    print(f"Node {version}: two identical status sets; {passed} pass, 1 fail, {skipped} skip")
assert len(re.findall(rb"^ok\s+\S+\s+\{", reference, re.M)) == 10
assert b"3/3 as expected (fixed map)" in reference and b"7/7 as expected (templates)" in reference
assert b"ERR_INVALID_ARG_VALUE" in data["slh-dsa-capability.log"]
assert b"ERR_CRYPTO_JWK_UNSUPPORTED_KEY_TYPE" in data["slh-dsa-capability.log"]
assert json.loads(data["root-vector-suite.json"])["sha256"] == pins["root_vectors_sha256"]
print("PASS: 29 retained members; four regression logs identical; 10/10 each. No implementation run.")
