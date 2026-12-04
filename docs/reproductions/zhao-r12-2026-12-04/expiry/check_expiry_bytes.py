#!/usr/bin/env python3
"""Decode the cited fixture and compare its expiry with its declared clock.

This uses Python's standard library only. It does not import Zhao's reader,
the corpus generator, its checker, cbor2, or a COSE verifier. It is a narrow
byte/clock consistency check, not a full conformance or signature check.
"""

from __future__ import annotations

import argparse
import ast
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import struct


PINNED_INPUT_SHA256 = {
    "corpora/vectors-scitt-cose/MANIFEST.json": "86a22a1118aaf041d01fb0b3c99d4d307827d3b0803dc4d56e0face04bc770bb",
    "corpora/vectors-scitt-cose/statements/vc1d2e16ca13eaeb3.json": "c1d2e16ca13eaeb331751de95f8320510600b051f6259954286ea91ef16b5d2b",
    "corpora/vectors-scitt-cose/gen_vectors.py": "37624579d7b190a25bc908c01c5fc246c67c679b8f880bf7fddb5d0c97af95c2",
    "corpora/vectors-scitt-cose/check_vectors.py": "454e2206e7e2a8565275ec7482039c6503b9c1fdd48ce3ff9a64592c3d9f6dab",
    "profiles/scitt-cose.md": "2f4782173a701286bb388fc08dab1e3a9819f238b6745a88160fdd53f4789284",
}


@dataclass(frozen=True)
class Tag:
    number: int
    value: object


class Decoder:
    """Definite-length CBOR subset sufficient for the published inputs."""

    def __init__(self, data: bytes):
        self.data = data
        self.offset = 0

    def take(self, n: int) -> bytes:
        end = self.offset + n
        if end > len(self.data):
            raise ValueError("truncated CBOR")
        result = self.data[self.offset:end]
        self.offset = end
        return result

    def argument(self, ai: int) -> int:
        if ai < 24:
            return ai
        if ai in (24, 25, 26, 27):
            return int.from_bytes(self.take(1 << (ai - 24)), "big")
        raise ValueError("unsupported CBOR argument or indefinite length")

    def read(self) -> object:
        initial = self.take(1)[0]
        major, ai = initial >> 5, initial & 31
        if major == 7:
            if ai in (20, 21, 22):
                return {20: False, 21: True, 22: None}[ai]
            if ai in (25, 26, 27):
                return struct.unpack({25: ">e", 26: ">f", 27: ">d"}[ai],
                                     self.take(1 << (ai - 24)))[0]
            raise ValueError("unsupported CBOR simple value")
        value = self.argument(ai)
        if major == 0:
            return value
        if major == 1:
            return -1 - value
        if major in (2, 3):
            raw = self.take(value)
            return raw if major == 2 else raw.decode("utf-8")
        if major == 4:
            return [self.read() for _ in range(value)]
        if major == 5:
            result = {}
            for _ in range(value):
                key = self.read()
                if key in result:
                    raise ValueError("duplicate CBOR map key")
                result[key] = self.read()
            return result
        if major == 6:
            return Tag(value, self.read())
        raise ValueError("unsupported CBOR major type")


def decode(data: bytes) -> object:
    reader = Decoder(data)
    result = reader.read()
    if reader.offset != len(data):
        raise ValueError("trailing CBOR bytes")
    return result


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def utc(epoch: int) -> str:
    return datetime.fromtimestamp(epoch, timezone.utc).isoformat().replace("+00:00", "Z")


def integer_constant(path: Path, name: str) -> int:
    """Read a literal assignment without importing or executing the source."""
    tree = ast.parse(path.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign):
            if any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
                value = ast.literal_eval(node.value)
                if type(value) is not int:
                    raise ValueError("expected an integer source constant")
                return value
    raise ValueError(f"constant not found: {name}")


def file_record(path: Path, base: Path) -> dict:
    raw = path.read_bytes()
    return {"path": path.relative_to(base).as_posix(), "bytes": len(raw), "sha256": sha(raw)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, default=Path(__file__).parent / "sources")
    args = parser.parse_args()
    sources = args.sources.resolve()
    case_id = "vc1d2e16ca13eaeb3"
    for relative, expected_digest in PINNED_INPUT_SHA256.items():
        if sha((sources / relative).read_bytes()) != expected_digest:
            raise ValueError(f"pinned input digest mismatch: {relative}")
    corpus = sources / "corpora/vectors-scitt-cose"
    manifest_path = corpus / "MANIFEST.json"
    manifest = json.loads(manifest_path.read_text())
    entry = next(item for item in manifest["vectors"] if item["id"] == case_id)
    fixture_path = corpus / entry["file"]
    fixture = json.loads(fixture_path.read_text())
    statement = bytes.fromhex(fixture["transparentStatement"])
    tagged = decode(statement)
    if not isinstance(tagged, Tag) or tagged.number != 18:
        raise ValueError("expected tagged COSE_Sign1")
    cose = tagged.value
    if not isinstance(cose, list) or len(cose) != 4 or not isinstance(cose[0], bytes):
        raise ValueError("invalid COSE_Sign1 shape")
    protected = decode(cose[0])
    claims = protected[15]
    expiry = claims[4]
    if type(expiry) is not int:
        raise ValueError("the cited fixture must have an integer exp")
    moment = datetime.fromisoformat(fixture["verificationTime"].replace("Z", "+00:00"))
    if moment.tzinfo is None:
        raise ValueError("verificationTime must include a timezone")
    verification_epoch = int(moment.timestamp())
    generator = corpus / "gen_vectors.py"
    checker = corpus / "check_vectors.py"
    generator_clock = integer_constant(generator, "NOW_EPOCH")
    checker_clock = integer_constant(checker, "NOW_EPOCH")
    references = [
        "https://www.rfc-editor.org/rfc/rfc8392.html#section-3.1.4",
        "https://www.rfc-editor.org/rfc/rfc7519.html#section-4.1.4",
        "https://github.com/probityai/agent-evidence-vectors/blob/87eae0bddf217e242c1d85c25c6271c5725f819f/profiles/scitt-cose.md#6-what-a-consumer-must-check",
    ]
    output = {
        "scope": "directed-byte-and-clock-consistency-check",
        "repository": "probityai/agent-evidence-vectors",
        "repository_commit": "87eae0bddf217e242c1d85c25c6271c5725f819f",
        "release": "v0.39.0",
        "python": platform.python_version(),
        "script_sha256": sha(Path(__file__).read_bytes()),
        "inputs": [file_record(p, sources) for p in
                   (manifest_path, fixture_path, generator, checker,
                    sources / "profiles/scitt-cose.md")],
        "case_id": case_id,
        "input_digest_pins_verified": True,
        "manifest_expected": entry["expected"],
        "decoded": {
            "cose_tag": tagged.number,
            "transparent_statement_bytes": len(statement),
            "transparent_statement_sha256": sha(statement),
            "protected_header_bytes": len(cose[0]),
            "protected_header_sha256": sha(cose[0]),
            "protected_exp_label_path": [15, 4],
            "exp_epoch": expiry,
            "exp_utc": utc(expiry),
            "verification_time_text": fixture["verificationTime"],
            "verification_time_epoch": verification_epoch,
            "expiry_minus_verification_seconds": expiry - verification_epoch,
        },
        "zero_leeway_expiry_evaluation": {
            "rule": "expired when verification_time >= exp",
            "expired_at_fixture_clock": verification_epoch >= expiry,
            "manifest_expired_reason_supported": verification_epoch >= expiry,
        },
        "source_clock_diagnostic": {
            "generator_now_epoch": generator_clock,
            "checker_now_epoch": checker_clock,
            "checker_clock_utc": utc(checker_clock),
            "checker_minus_fixture_seconds": checker_clock - verification_epoch,
            "generator_one_hour": integer_constant(generator, "ONE_HOUR"),
            "expiry_equals_generator_clock_minus_one_hour": expiry == generator_clock - integer_constant(generator, "ONE_HOUR"),
            "checker_exp_lt_constant": expiry < checker_clock,
            "expiry_lt_fixture_clock": expiry < verification_epoch,
        },
        "boundary_arithmetic_no_clock_leeway": [
            {"clock_minus_exp_seconds": offset, "expired": expiry + offset >= expiry}
            for offset in (-1, 0, 1)
        ],
        "conclusion": "The fixture's declared verificationTime does not support its expected statement-expired reason. The generator and checker use a numeric clock one day later than the fixture's clock.",
        "full_statement_conformance": "not_evaluated",
        "limits": [
            "The issue and expected result were known before this check; this is not blind validation.",
            "No Zhao reader, corpus generator or corpus checker was executed or imported by this script.",
            "Statement signatures, receipt signatures, inclusion proofs, trust policy and other refusal grounds were not evaluated.",
            "This result does not establish the entire statement's valid verdict.",
            "Boundary arithmetic uses zero clock leeway; an explicit leeway policy is a separate input.",
        ],
        "references": references,
    }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
