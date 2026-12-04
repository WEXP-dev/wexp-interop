#!/usr/bin/env python3
"""Record a bounded replay without changing the supplied kit or its expectations."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import shutil
import stat
import subprocess
import sys
from datetime import datetime, timezone
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
LAYERS = {
    "vectors": "out_vectors.json",
    "vectors-scitt-cose": "out_scitt.json",
    "vectors-admission": "out_admission.json",
    "vectors-admission-node": "out_admission_node.json",
}
RELATIONSHIP = (
    "External replay for Mikhail Sergeev, maintainer of WEXP check; "
    "Zhao previously contributed a replay there. Not an author of this kit."
)


def now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def command(argv, cwd, env, out, label):
    started = now()
    with (out / (label + ".stdout.log")).open("wb") as stdout, (out / (label + ".stderr.log")).open("wb") as stderr:
        proc = subprocess.run(argv, cwd=cwd, env=env, stdout=stdout, stderr=stderr)
    record = {"argv": argv, "cwd": str(cwd), "started_at": started,
              "finished_at": now(), "exit_code": proc.returncode,
              "stdout": label + ".stdout.log", "stderr": label + ".stderr.log"}
    save(out / (label + ".command.json"), record)
    return record


def hashes(kit):
    checks = []
    for line in (kit / "SHA256SUMS").read_text().splitlines():
        if not line.strip():
            continue
        expected, name = line.split(maxsplit=1)
        name = name.lstrip("*").strip()
        rel = PurePosixPath(name)
        if rel.is_absolute() or ".." in rel.parts:
            raise ValueError("unsafe checksum path: " + name)
        path = kit / name
        if path.is_symlink() or not path.is_file():
            raise ValueError("missing or symlink checksum input: " + name)
        actual = digest(path)
        checks.append({"path": name, "sha256": actual, "expected_sha256": expected,
                       "matches": actual == expected, "bytes": path.stat().st_size})
    return {"files": checks, "count": len(checks), "manifest_sha256": digest(kit / "SHA256SUMS"),
            "all_match": all(x["matches"] for x in checks)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--archive", type=Path, help="Use an already downloaded archive, verifying the same pin")
    args = ap.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source_path = HERE / "SOURCE.json"
    source = json.loads(source_path.read_text())
    shutil.copyfile(source_path, out / "SOURCE.json")
    archive = out / source["asset_name"]
    if args.archive:
        shutil.copyfile(args.archive, archive)
    else:
        with urllib.request.urlopen(source["asset_url"], timeout=90) as response, archive.open("wb") as target:
            shutil.copyfileobj(response, target)
    actual = {"bytes": archive.stat().st_size, "sha256": digest(archive),
              "source_url": source["asset_url"], "acquired_at": now()}
    save(out / "archive-identity.json", actual)
    if actual["bytes"] != source["asset_bytes"] or actual["sha256"] != source["asset_sha256"]:
        raise SystemExit("archive identity does not match SOURCE.json")
    with zipfile.ZipFile(archive) as z:
        names = set()
        for member in z.infolist():
            path = PurePosixPath(member.filename)
            if path.is_absolute() or ".." in path.parts or "\\" in member.filename:
                raise ValueError("unsafe archive path: " + member.filename)
            if stat.S_ISLNK(member.external_attr >> 16) or member.filename in names:
                raise ValueError("symlink or duplicate archive member: " + member.filename)
            names.add(member.filename)
        z.extractall(out)
    kit = out / "interop-kit-cose"
    before = hashes(kit)
    save(out / "input-hashes-before.json", before)
    if not before["all_match"]:
        raise SystemExit("kit checksum mismatch before execution")

    env = {k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TZ") if k in os.environ}
    env.update({"VENV": str(out / "venv"), "PY": sys.executable,
                "CLI": str(out / "venv" / "bin" / "agent-evidence-vectors"),
                "PIP_NO_INDEX": "1", "PIP_INDEX_URL": "http://127.0.0.1:9/simple",
                "PIP_DISABLE_PIP_VERSION_CHECK": "1"})
    for key in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "all_proxy"):
        env[key] = "http://127.0.0.1:9"
    environment = {"recorded_at": now(), "os": platform.platform(),
                   "python": platform.python_version(), "python_executable": sys.executable,
                   "node": subprocess.check_output(["node", "--version"], text=True).strip(),
                   "relationship_to_repo": RELATIONSHIP,
                   "runner_sha256": digest(Path(__file__).resolve()),
                   "source_sha256": digest(source_path),
                   "phase_environment": env, "network_namespace_isolation": False}
    save(out / "environment.json", environment)
    argv = ["bash", "run.sh"]
    tracer = shutil.which("strace")
    trace_capability = {"program_present": bool(tracer), "usable": False}
    if tracer:
        probe = subprocess.run([tracer, "-f", "-e", "trace=network", "-o", str(out / "trace-probe.trace"), "--", "true"],
                               capture_output=True, text=True, env=env)
        trace_capability.update({"usable": probe.returncode == 0, "probe_exit_code": probe.returncode,
                                 "probe_stderr": probe.stderr})
    save(out / "trace-capability.json", trace_capability)
    if trace_capability["usable"]:
        argv = [tracer, "-f", "-e", "trace=network", "-o", str(out / "network.trace"), "--"] + argv
    original = command(argv, kit, env, out, "original-run")
    original_reports = {}
    for suite, name in LAYERS.items():
        path = kit / name
        if path.exists():
            shutil.copyfile(path, out / ("original-" + name))
            original_reports[suite] = {"file": "original-" + name, "sha256": digest(path)}
    if (kit / "who.json").exists():
        shutil.copyfile(kit / "who.json", out / "who-original.json")
    after_original = {"recorded_at": now(), "original_exit": original["exit_code"],
                      "who_json_exists": (kit / "who.json").exists(),
                      "reports_snapshotted": original_reports,
                      "reports_present": {k: (kit / name).exists() for k, name in LAYERS.items()}}
    save(out / "after-original-command.json", after_original)

    py = str(out / "venv" / "bin" / "python")
    if not Path(py).exists():
        save(out / "RESULT.json", {"status": "bootstrap-failed", "original": original,
                                   "after_original_command": after_original})
        return 1
    verify = command([py, "verify_frozen.py", "--from-reports", "."], kit, env, out, "verify-frozen-separate")
    note = ("Unchanged r12 run.sh replayed with bundled wheels and PIP_NO_INDEX=1. "
            "Receipt and frozen comparison invoked separately after preserving the original command's outputs. "
            "Known expectations; no independent implementation or endorsement claimed.")
    receipt = command([py, "receipt.py", "--relationship", RELATIONSHIP,
                       "--note", note, "--out", str(out / "who.json")], kit, env, out, "receipt-separate")
    reports = {}
    for suite, name in LAYERS.items():
        path = kit / name
        if path.exists():
            shutil.copyfile(path, out / name)
            data = json.loads(path.read_text())
            totals = data.get("totals", {})
            reports[suite] = {"file": name, "sha256": digest(path), "totals": totals,
                              "expected_counts_match": all(totals.get(k) == v for k, v in source["expected_totals_from_author"][suite].items())}
    after = hashes(kit)
    save(out / "input-hashes-after.json", after)
    trace = out / "network.trace"
    network = {"traced": trace.exists(), "namespace_isolation": False,
               "package_index_disabled": True}
    if trace.exists():
        lines = trace.read_text(errors="replace").splitlines()
        ip_connect = [line for line in lines if "connect(" in line and ("AF_INET" in line or "AF_INET6" in line)]
        network.update({"trace_sha256": digest(trace), "trace_lines": len(lines),
                        "ip_connect_calls": ip_connect, "ip_connect_count": len(ip_connect)})
    save(out / "network-observation.json", network)
    original_reports_unchanged = len(original_reports) == 4 and all(
        reports.get(suite, {}).get("sha256") == record["sha256"]
        for suite, record in original_reports.items())
    matched = (len(reports) == 4 and all(x["expected_counts_match"] for x in reports.values())
               and original["exit_code"] == 0 and verify["exit_code"] == 0 and receipt["exit_code"] == 0
               and after["all_match"] and before == after and original_reports_unchanged)
    result = {"status": "expected-output-reproduced" if matched else "divergence-or-incomplete",
              "source_archive_sha256": actual["sha256"], "original_exit_code": original["exit_code"],
              "after_original_command": after_original, "separate_verify_exit_code": verify["exit_code"],
              "separate_receipt_exit_code": receipt["exit_code"], "input_hashes_unchanged": before == after,
              "original_reports_unchanged": original_reports_unchanged,
              "layers": reports, "network_observation": network,
              "scope": "Non-blind external replay of supplied readers on pinned fixtures; same operator for local and CI runs."}
    save(out / "RESULT.json", result)
    files = [p for p in out.iterdir() if p.is_file() and p.name != "FILE-MANIFEST.json"]
    save(out / "FILE-MANIFEST.json", [{"path": p.name, "sha256": digest(p), "bytes": p.stat().st_size} for p in sorted(files)])
    print(json.dumps(result, indent=2))
    return 0 if matched else 1


if __name__ == "__main__":
    raise SystemExit(main())
