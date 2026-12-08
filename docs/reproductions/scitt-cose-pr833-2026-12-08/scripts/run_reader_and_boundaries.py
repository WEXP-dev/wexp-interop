#!/usr/bin/env python3
"""Directed local replay and signed, out-of-corpus time-boundary controls.

The supplied Zhao reader is unchanged. Boundary fixtures are newly generated
diagnostics using published fixture test keys; they are not upstream vectors.
The builder does not import the corpus generator. The corpus checker is loaded
only after fixture construction to measure its own response as a subject.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import platform
import shlex
import subprocess
import sys

import cbor2
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

PIN = "f235c9ec06b0fd8f4bff1504e412e787865809ee"
READER_SHA256 = "0ffa222e2cf07a8136e9448fa1d62264b414239ec7fce043870d75f27be7b2a5"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def sig_input(protected: bytes, payload: bytes) -> bytes:
    return cbor2.dumps(["Signature1", protected, b"", payload], canonical=True)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def run_command(argv: list[str], output: Path, name: str, cwd: Path) -> subprocess.CompletedProcess:
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    done = subprocess.run(argv, cwd=cwd, text=True, capture_output=True, timeout=120)
    (output / f"{name}.stdout.log").write_text(done.stdout)
    (output / f"{name}.stderr.log").write_text(done.stderr)
    write_json(output / f"{name}.command.json", {
        "argv": argv, "cwd": str(cwd), "started_at": started,
        "finished_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "exit_code": done.returncode,
    })
    return done


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--reader", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    repo, reader, output = args.repo.resolve(), args.reader.resolve(), args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    assert digest(reader) == READER_SHA256
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    assert head == PIN
    corpus = repo / "corpora/vectors-scitt-cose"
    manifest = json.loads((corpus / "MANIFEST.json").read_text())
    write_json(output / "environment.json", {
        "python": sys.version, "platform": platform.platform(), "corpus_commit": head,
        "reader_commit": "0dc0f3213f2a611b9c35afa8ca796adfefa50281",
        "reader_sha256": digest(reader), "manifest_sha256": digest(corpus / "MANIFEST.json"),
        "harness_sha256": digest(repo / "packaging/run_vectors.py"),
        "packages": {name: importlib.metadata.version(name) for name in ["cbor2", "cryptography", "pycose", "pytest"]},
        "relationship": "Directed verification after inspecting known expectations and prior collaborative reports; one operator, non-blind; supplied reader unchanged.",
        "network": "No network isolation is asserted. Reviewed reader makes local file/crypto computations.",
    })
    command = [sys.executable, str(repo / "packaging/run_vectors.py"), "--corpus", "vectors-scitt-cose",
               "--verifier", shlex.join([sys.executable, str(reader)]),
               "--report", str(output / "corrected-harness-report.json")]
    done = run_command(command, output, "corrected-harness", repo)
    assert done.returncode == 0, done.stderr + done.stdout

    base_entry = next(e for e in manifest["vectors"] if e["id"] == "vb597197fe839c601")
    base = json.loads((corpus / base_entry["file"]).read_text())
    instant = int(dt.datetime.fromisoformat(base["verificationTime"].replace("Z", "+00:00")).timestamp())
    issuer_key = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(
        "5343495454414545636f6e666f726d616e63656973737565727365656430303031"[:64]))
    service_key = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(
        "5343495454414545636f6e666f726d616e63657473736572766963657365656430"[:64]))
    assert issuer_key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex() == base["trust"]["issuers"][0]["key"]["x"]
    assert service_key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex() == base["trust"]["transparencyServices"][0]["key"]["x"]
    old_outer = cbor2.loads(bytes.fromhex(base["transparentStatement"]))
    assert old_outer.tag == 18
    base_protected, base_uhdr, payload, _ = old_outer.value
    base_header = cbor2.loads(base_protected)
    source_receipt = cbor2.loads(base_uhdr[394][0])
    receipt_header = cbor2.loads(source_receipt.value[0])
    cases = []
    for field, claim in [("exp", 4), ("nbf", 5), ("iat", 6)]:
        for offset, relation in [(-1, "before"), (0, "equal"), (1, "after")]:
            doc = copy.deepcopy(base)
            phdr = copy.deepcopy(base_header)
            if field != "iat":
                phdr[15][claim] = instant + offset
            protected = cbor2.dumps(phdr, canonical=True)
            signature = issuer_key.sign(sig_input(protected, payload))
            bare = cbor2.dumps(cbor2.CBORTag(18, [protected, {}, payload, signature]), canonical=True)
            root = hashlib.sha256(b"\x00" + bare).digest()
            rheader = copy.deepcopy(receipt_header)
            rheader[15][6] = instant + offset if field == "iat" else instant
            rprotected = cbor2.dumps(rheader, canonical=True)
            rsig = service_key.sign(sig_input(rprotected, root))
            proof = cbor2.dumps([1, 0, []], canonical=True)
            receipt = cbor2.dumps(cbor2.CBORTag(18, [rprotected, {396: {-1: [proof]}}, None, rsig]), canonical=True)
            doc["transparentStatement"] = cbor2.dumps(cbor2.CBORTag(18, [protected, {394: [receipt]}, payload, signature]), canonical=True).hex()
            case_id = f"diagnostic-{field}-{relation}"
            path = output / "boundary-inputs" / f"{case_id}.json"
            write_json(path, doc)
            # Independent low-level crypto check of this constructed single-leaf case.
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(base["trust"]["issuers"][0]["key"]["x"])).verify(signature, sig_input(protected, payload))
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(base["trust"]["transparencyServices"][0]["key"]["x"])).verify(rsig, sig_input(rprotected, root))
            expected_code = "statement-expired" if field == "exp" and offset <= 0 else (
                "statement-not-yet-valid" if field == "nbf" and offset > 0 else None)
            expected = {"verdict": "invalid" if expected_code else "valid", "codes": [expected_code] if expected_code else []}
            cases.append({
                "id": case_id, "field": field, "claim_minus_verification_seconds": offset,
                "verification_epoch": instant, "claim_value": instant + offset,
                "file": str(path.relative_to(output)), "file_sha256": digest(path),
                "expected_profile_time_verdict": expected,
                "expected_receipt_chronology_consistent": not (field == "iat" and offset > 0),
                "statement_signature_valid": True, "receipt_signature_over_recomputed_single_leaf_root_valid": True,
                "construction": "Fresh local diagnostic generated with published fixture test keys; both signatures and single-leaf receipt regenerated; fixed verificationTime; not an upstream corpus member.",
            })
    # Expectations are written before executing either reader or corpus checker.
    write_json(output / "boundary-plan.json", {"base_vector_id": base_entry["id"], "base_file_sha256": digest(corpus / base_entry["file"]), "clock_leeway_seconds": 0, "cases": cases})
    checker = load_module("directed_scitt_checker", corpus / "check_vectors.py")
    results = []
    for case in cases:
        path = output / case["file"]
        done = run_command([sys.executable, str(reader), str(path)], output, case["id"], repo)
        actual = json.loads(done.stdout.strip().splitlines()[-1])
        expected = case["expected_profile_time_verdict"]
        entry = {"id": case["id"], "kind": "reject" if expected["codes"] else "accept", "expected": expected}
        checker.FAILURES.clear()
        read = checker.read_vector(entry, json.loads(path.read_text()))
        assert read is not None
        assert read.signature_ok
        checker.check_clock(read, expected["codes"])
        clock_failures = list(checker.FAILURES)
        checker.FAILURES.clear()
        checker.check_encoding(read)
        if entry["kind"] == "reject":
            checker.check_reject(read, expected)
        else:
            checker.check_accept(read)
        structural_failures = list(checker.FAILURES)
        checker.FAILURES.clear()
        assert structural_failures == [], (case["id"], structural_failures)
        assert bool(clock_failures) != case["expected_receipt_chronology_consistent"], (case["id"], clock_failures)
        results.append({**case, "reader_exit_code": done.returncode, "reader_result": actual,
            "reader_matches_profile_time_expectation": actual["verdict"] == expected["verdict"] and actual["codes"] == expected["codes"],
            "checker_clock_failures": clock_failures, "checker_other_failures": structural_failures})
    mismatches = [r["id"] for r in results if not r["reader_matches_profile_time_expectation"]]
    assert mismatches == ["diagnostic-exp-equal"], mismatches
    write_json(output / "boundary-results.json", {"cases": results, "reader_profile_time_mismatches": mismatches,
        "checker_chronology_expected_diagnostics": [r["id"] for r in results if r["checker_clock_failures"]],
        "scope": "Nine signed out-of-corpus controls. iat future is corpus chronology inconsistency, not a normative profile rejection inferred from RFC7519 alone."})
    print(json.dumps({"corrected_harness_exit": 0, "boundary_cases": len(results), "reader_mismatches": mismatches,
        "expected_future_iat_diagnostic": [r["id"] for r in results if r["checker_clock_failures"]]}, indent=2))


if __name__ == "__main__":
    main()
