# SPDX-License-Identifier: MIT
# Copyright (c) 2026 WEXP-dev collection contributors
"""Read-only verification of this preserved artifact carrier.

Run with Python 3 and cryptography installed. No archived code is imported,
extracted or executed. This file's MIT license does not relicense the archive.
The limited canonicalizer below supports these fixtures, not general RFC 8785.
Success is deterministic JSON on stdout; failure is JSON on stderr and exit 1.
"""

import base64
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import zipfile


ARCHIVE_NAME = "AMEP-Agent-Receipts-Resource-Attribution-2026-12-03.zip"
ARCHIVE_PATH = "source-archive/" + ARCHIVE_NAME
ARCHIVE_ROOT = ARCHIVE_NAME[:-4] + "/"
ARCHIVE_SHA256 = "dbff3165a098e701be3dc1182c6100b782d8e2b2d17df0aedeb88149f87f5f85"
ARCHIVE_BYTES = 425307
NESTED_PATH = "historical/witnessing-amep-resource-transfer-001.zip"
NESTED_SHA256 = "25fe375fda11f9f937f08fe5081fe8c13eec733c0792ab036c9b8436b6f48e49"
NESTED_MEMBERS = {"README.md", "probe.mjs", "result.json", "native-run.json", "native-run.txt"}
FIXTURE_PATH = "vendor/obsigna/cross-sdk-tests/v040_vectors.json"
FIXTURE_SHA256 = "0553610b3257dd758f0c95fa98910302e7f460a5c6b9c741b1a58a2b34b7f4dd"
FIXTURE_COMMIT = "7c5a02ccabfb4092bb4c2ec7bbcfcd677565c22f"
PUBLIC_KEY_PATH = "test-keys/source-issuer.test-only.public.pem"
PUBLIC_KEY_SHA256 = "624e98becceecb2208dd6bb0d800579ce6b8290ca633dda4ef0231a639e7e547"
INPUTS = (
    ("no-target", 904, "d3456cd5474fe4def70b1c350ba18d435dd358cf1c83c0119f464798bfb4b525", None),
    ("host-commands", 959, "426d36d5cb268aa081f507e7fbbb8311510cc594207a11b77afe30b3e49cf3eb", "host:commands"),
    ("host-batch", 956, "f240f589f94fd470c7da0d3ad41dbe6eac077fd4399c82c01764e7be4a97dadc", "host:batch"),
)
PACKAGE_MANIFEST = "PACKAGE-MANIFEST.sha256"
REQUIRED_FILES = {
    "README.md", "REPRODUCE.md", "VERIFICATION.md", "VERIFICATION.json",
    "LICENSE-SCOPE.md", "SOURCE-PINS.json", "PUBLICATION-SCOPE.json",
    "EXPECTED-DELTA.json", "verify_artifacts.py", ARCHIVE_PATH,
    *("inputs/" + name + ".json" for name, _, _, _ in INPUTS),
}


class VerificationError(Exception):
    """A bounded verification failure, without local absolute paths."""


def require(condition, message):
    if not condition:
        raise VerificationError(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def safe_name(name):
    p = PurePosixPath(name)
    require(bool(name) and not p.is_absolute() and "\\" not in name
            and all(part not in ("", ".", "..") for part in name.split("/")),
            "Unsafe relative artifact name")
    return name


def pairs_without_duplicates(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON object key")
        result[key] = value
    return result


def reject_constant(_):
    raise VerificationError("Non-finite JSON number")


def load_json(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=pairs_without_duplicates,
                      parse_constant=reject_constant)


def validate_canonical_domain(value):
    if value is None or type(value) is bool:
        return
    if type(value) is int:
        require(abs(value) <= 2**53 - 1, "Integer outside the supported safe range")
    elif type(value) is str:
        require(value.isascii(), "Non-ASCII string outside the supported canonical domain")
    elif type(value) is list:
        for item in value:
            validate_canonical_domain(item)
    elif type(value) is dict:
        for key, item in value.items():
            require(type(key) is str, "Non-string JSON object key")
            validate_canonical_domain(key)
            validate_canonical_domain(item)
    else:
        raise VerificationError("Unsupported value in the limited canonical domain")


def canonical(value):
    validate_canonical_domain(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def parse_sums(data):
    entries = {}
    for line in data.decode("utf-8").splitlines():
        require(bool(line), "Blank checksum-manifest entry")
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        require(match is not None, "Malformed checksum-manifest entry")
        digest, name = match.groups()
        safe_name(name)
        require(name not in entries, "Duplicate checksum-manifest entry")
        entries[name] = digest
    return entries


def zip_payload(data, root, expected_count):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        members = archive.infolist()
        require(len(members) == expected_count, "Unexpected ZIP member count")
        require(len({item.filename for item in members}) == len(members),
                "Duplicate ZIP member")
        for item in members:
            require(not item.is_dir() and item.filename.startswith(root),
                    "Unexpected ZIP member path")
            safe_name(item.filename[len(root):])
            require((item.external_attr >> 16) & 0o170000 != 0o120000,
                    "Symlink ZIP member")
        require(archive.testzip() is None, "ZIP CRC failure")
        return {item.filename[len(root):]: archive.read(item) for item in members}


def package_files(case_dir):
    result = set()
    for directory, dirs, files in os.walk(case_dir, followlinks=False):
        for name in dirs + files:
            require(not (Path(directory) / name).is_symlink(),
                    "Symlink in public carrier")
        for name in files:
            path = Path(directory) / name
            require(path.is_file(), "Non-regular carrier file")
            result.add(path.relative_to(case_dir).as_posix())
    return result


def verify_package_manifest(case_dir):
    files = package_files(case_dir)
    require(PACKAGE_MANIFEST in files, "Final package manifest is required")
    require(REQUIRED_FILES <= files, "Required final carrier files are missing")
    entries = parse_sums((case_dir / PACKAGE_MANIFEST).read_bytes())
    require(set(entries) == files - {PACKAGE_MANIFEST},
            "Package manifest must cover every case file except itself")
    for name, digest in entries.items():
        require(sha256((case_dir / name).read_bytes()) == digest,
                "Package checksum mismatch: " + name)
    # Do not emit the manifest or saved-report digest: either would create a
    # self-reference when this output is saved as VERIFICATION.json.
    return {"path": PACKAGE_MANIFEST, "entries": len(entries),
            "coverage": "all case files except this manifest", "status": "PASS"}


def saved_report(data, passed_field, failed_field, count):
    report = load_json(data)
    checks = report["checks"]
    require(type(report[passed_field]) is int and report[passed_field] == count,
            "Unexpected saved passed counter")
    require(type(report[failed_field]) is int and report[failed_field] == 0,
            "Unexpected saved failed counter")
    require(type(checks) is list and len(checks) == count,
            "Saved check list disagrees with its counter")
    require(all(check.get("status") == "PASS" for check in checks),
            "Non-PASS status in a saved check list")
    require(len({check["id"] for check in checks}) == count,
            "Duplicate saved check identifiers")
    if "total" in report:
        require(type(report["total"]) is int and report["total"] == count,
                "Unexpected saved total counter")
    if "status" in report:
        require(report["status"] == "PASS", "Unexpected saved suite status")
    return {"reported_passed": count, "reported_failed": 0,
            "check_list_length": len(checks), "saved_PASS_statuses": count}


def verify(case_dir):
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    package_manifest = verify_package_manifest(case_dir)
    original = (case_dir / ARCHIVE_PATH).read_bytes()
    require(len(original) == ARCHIVE_BYTES and sha256(original) == ARCHIVE_SHA256,
            "Original archive identity mismatch")
    payload = zip_payload(original, ARCHIVE_ROOT, 127)
    sums = parse_sums(payload["SHA256SUMS.txt"])
    require(len(sums) == 126 and set(sums) == set(payload) - {"SHA256SUMS.txt"},
            "Archive checksum manifest does not cover its 126 other files")
    for name, digest in sums.items():
        require(sha256(payload[name]) == digest, "Archive checksum mismatch: " + name)

    nested_data = payload[NESTED_PATH]
    require(len(nested_data) == 7444 and sha256(nested_data) == NESTED_SHA256,
            "Nested historical archive identity mismatch")
    nested = zip_payload(nested_data, "", 5)
    require(set(nested) == NESTED_MEMBERS, "Unexpected nested archive inventory")
    require(all(data == payload["historical/" + name] for name, data in nested.items()),
            "Nested historical files disagree with their archive copies")

    fixture_data = payload[FIXTURE_PATH]
    public_pem = payload[PUBLIC_KEY_PATH]
    require(len(fixture_data) == 5700 and sha256(fixture_data) == FIXTURE_SHA256,
            "Pinned public fixture identity mismatch")
    require(len(public_pem) == 113 and sha256(public_pem) == PUBLIC_KEY_SHA256,
            "Pinned public PEM identity mismatch")
    fixture = load_json(fixture_data)
    require(fixture["keys"]["publicKey"].encode("ascii") == public_pem,
            "Public PEM differs from the pinned fixture public key")
    public_key = serialization.load_pem_public_key(public_pem)
    require(isinstance(public_key, Ed25519PublicKey), "Source key is not Ed25519")
    # The fixture also contains a published test private key. It is not loaded
    # as a key, used for signing, or included in this report.

    historical_cases = load_json(payload["historical/result.json"])["cases"]
    require(len(historical_cases) == 3, "Unexpected historical case count")
    history = {case["signed_source_target"]: case["source_hash"]
               for case in historical_cases}
    require(len(history) == 3, "Duplicate historical target cases")
    input_reports = []
    receipt_ids = set()
    for name, size, digest, target in INPUTS:
        relative = "inputs/" + name + ".json"
        data = (case_dir / relative).read_bytes()
        require(data == payload[relative], "Copied input differs from archive: " + relative)
        require(len(data) == size and sha256(data) == digest,
                "Input identity mismatch: " + relative)
        receipt = load_json(data)
        require(canonical(receipt) == data, "Input is not the supported canonical JSON: " + relative)
        require(history.get(target) == digest, "Historical full-record hash mismatch: " + relative)
        action = receipt["credentialSubject"]["action"]
        actual_target = action.get("target", {}).get("resource")
        require(actual_target == target and (target is not None or "target" not in action),
                "Unexpected signed source target: " + relative)
        if target is None:
            require(receipt == fixture["idempotencyKeyReceipt"]["receipt"],
                    "No-target input differs from pinned fixture receipt")
        proof = receipt["proof"]
        require(proof["type"] == "Ed25519Signature2020", "Unexpected source proof type")
        signature_text = proof["proofValue"]
        require(type(signature_text) is str and re.fullmatch(r"u[A-Za-z0-9_-]{86}", signature_text),
                "Unsupported source signature encoding")
        signature = base64.b64decode(signature_text[1:] + "==", altchars=b"-_", validate=True)
        require(len(signature) == 64, "Unexpected Ed25519 signature length")
        require("u" + base64.urlsafe_b64encode(signature).decode("ascii").rstrip("=") == signature_text,
                "Non-canonical source signature encoding")
        unsigned = {key: value for key, value in receipt.items() if key != "proof"}
        try:
            public_key.verify(signature, canonical(unsigned))
        except InvalidSignature as error:
            raise VerificationError("Invalid source signature: " + relative) from error
        receipt_ids.add(receipt["id"])
        input_reports.append({"path": relative, "bytes": size, "sha256": digest,
                              "archive_equality": "PASS", "canonical_full_record_hash": "PASS",
                              "historical_hash_match": "PASS", "source_signature": "PASS"})
    require(len(receipt_ids) == 1, "Inputs no longer share one alternative-history receipt ID")

    baseline = saved_report(payload["outputs/baseline/test-results.json"],
                            "checks_passed", "checks_failed", 39)
    candidate = saved_report(payload["outputs/candidate/test-report.json"],
                             "passed", "failed", 45)
    return {
        "schema": "wexp-interop-preserved-artifact-verification/1",
        "status": "PASS",
        "archive": {"path": ARCHIVE_PATH, "bytes": ARCHIVE_BYTES, "sha256": ARCHIVE_SHA256,
                    "members": len(payload), "crc": "PASS", "internal_sha256_entries": len(sums)},
        "nested_historical_archive": {"path": NESTED_PATH, "bytes": len(nested_data),
                                      "sha256": NESTED_SHA256, "members": len(nested),
                                      "crc": "PASS", "historical_copy_equality": "PASS"},
        "source_key": {"fixture_path": FIXTURE_PATH, "fixture_commit": FIXTURE_COMMIT,
                       "fixture_sha256": FIXTURE_SHA256, "public_pem_path": PUBLIC_KEY_PATH,
                       "public_pem_sha256": PUBLIC_KEY_SHA256, "fixture_public_key_match": "PASS",
                       "private_keys_used": 0},
        "inputs": input_reports,
        "source_signature_scope": "Ed25519 over limited canonical JSON with top-level proof removed",
        "canonical_domain": "ASCII strings; safe integers; booleans; null; arrays; string-keyed objects",
        "saved_reports": {"baseline": baseline, "candidate": candidate},
        "package_manifest": package_manifest,
        "archived_suite_executions": 0,
        "independent_protocol_implementation": False,
        "wexp_mapping_checked": False,
        "wexp_engine_executions": 0,
        "limits": [
            "Saved 39/45 suite counters and statuses are inspected, not regenerated.",
            "No archived code is executed; no general AMEP or Agent Receipts implementation is tested.",
            "Fixture-key signatures do not establish real execution, truthful observation or operator independence.",
            "Checksums do not establish a trusted timestamp, authorship, maintainer endorsement or adoption.",
        ],
    }


def main():
    try:
        require(len(sys.argv) == 1, "This verifier takes no command-line arguments")
        report = verify(Path(__file__).resolve().parent)
    except VerificationError as error:
        failure = {"status": "FAIL", "error": str(error)}
    except ImportError:
        failure = {"status": "FAIL", "error": "Required dependency unavailable: cryptography"}
    except (OSError, ValueError, KeyError, TypeError, AttributeError, zipfile.BadZipFile) as error:
        # Exception messages may contain local paths or untrusted data.
        failure = {"status": "FAIL", "error": "Artifact could not be validated",
                   "error_type": type(error).__name__}
    else:
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0
    print(json.dumps(failure, indent=2, sort_keys=True), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
