"""Recompute the V3 byte comparison from the two pinned gzip archives.

Usage: python3 verify_sources.py ARCHIVE_11 ARCHIVE_12
Only data are read. No verifier or appraiser is invoked.
"""
import argparse
import base64
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile

HERE = Path(__file__).resolve().parent
VECTORS = {"V3-decision": "v3-decision", "V3-good": "v3-outcome-good",
           "V3-bad": "v3-outcome-bad", "V1-good": "v1-approval-good"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def size_hash(data):
    return {"bytes": len(data), "sha256": digest(data)}


def archive_files(path, pin):
    raw = path.read_bytes()
    require(size_hash(raw) == {k: pin[k] for k in ("bytes", "sha256")}, "archive pin")
    files, seen = {}, set()
    root = pin["url"].split("/")[-1].removesuffix(".tar.gz")
    with tarfile.open(path, "r:gz") as archive:
        for member in archive:
            name = PurePosixPath(member.name)
            require(name.parts and name.parts[0] == root and ".." not in name.parts
                    and name not in seen, f"path: {name}")
            seen.add(name)
            if member.isdir():
                continue
            require(member.isfile(), f"member type: {name}")
            files[str(name.relative_to(root))] = archive.extractfile(member).read()
    manifest = files["MANIFEST.sha256"]
    declared = {}
    for line in manifest.decode().splitlines():
        checksum, name = line.split("  ", 1)
        name = str(PurePosixPath(name))
        require(name not in declared, f"duplicate manifest entry: {name}")
        declared[name] = checksum
    require(declared == {p: digest(b) for p, b in files.items() if p != "MANIFEST.sha256"},
            "manifest coverage or digest")
    return files, {"entries_verified": len(declared), **size_hash(manifest)}


def decode(data):
    return base64.b64decode(data, validate=True)


def inspect(files, name):
    path = "vectors/" + VECTORS[name] + ".dsse.json"
    raw = files[path]
    env = json.loads(raw)
    payload = decode(env["payload"])
    statement = json.loads(payload)
    # These particular predicates have ASCII keys/strings, bools and no numbers.
    # Compact sorted JSON therefore gives their JCS bytes, not a general JCS implementation.
    pred = json.dumps(statement["predicate"], separators=(",", ":"), sort_keys=True).encode()
    require(pred.isascii() and b"\\" not in pred and digest(pred) == statement["subject"][0]["digest"]["sha256"],
            f"predicate digest: {name}")
    sig, = env["signatures"]
    return {"member": path, "envelope": size_hash(raw), "payload": size_hash(payload),
            "signature_base64": sig["sig"], "keyid": sig["keyid"], "payloadType": env["payloadType"],
            "statement_type": statement["_type"], "predicateType": statement["predicateType"],
            "subject": statement["subject"], "predicate": statement["predicate"]}, statement


def leaves(value, pointer=""):
    if isinstance(value, (dict, list)):
        items = value.items() if isinstance(value, dict) else enumerate(value)
        for key, child in items:
            yield from leaves(child, f"{pointer}/{key}")
    else:
        yield pointer, value


def comparison(paths, pins):
    revisions, statements = {}, {}
    for rev, path in zip(("11", "12"), paths):
        files, manifest = archive_files(path, pins[rev])
        receipts, statements[rev] = {}, {}
        for name in VECTORS:
            receipts[name], statements[rev][name] = inspect(files, name)
        decision = receipts["V3-decision"]
        for name, bound in (("V3-good", "V3-decision"), ("V3-bad", "V1-good")):
            pred = receipts[name]["predicate"]
            require(pred["decisionRef"]["sha256"] == receipts[bound]["payload"]["sha256"], name)
            require(pred["requestedActionDigest"] == decision["predicate"]["proposedAction"]["parametersDigest"], name)
            require(pred["effectDigest"]["sha256"] == digest(files["vectors/v3-effect.json"]), name)
        related = ["vectors/v3-action.json", "vectors/v3-effect.json", "vectors/trust-policy.json", "inputs.json"]
        args = {v["name"]: v["verifier"]["argv"] for v in json.loads(files["inputs.json"])["vectors"]
                if v["name"] in {"V3-decision", "V3-good", "V3-bad"}}
        require(args["V3-decision"] == args["V3-good"], "pair identity")
        revisions[rev] = {"manifest": manifest, "receipts": receipts, "package_verifier_argv": args,
                          "other_files": {n: size_hash(files[n]) for n in related}}
    changes = {}
    for name in VECTORS:
        old, new = (dict(leaves(statements[r][name])) for r in ("11", "12"))
        require(old.keys() == new.keys(), f"shape changed: {name}")
        changes[name] = {p: {"11": old[p], "12": new[p]} for p in sorted(old) if old[p] != new[p]}
    return {"revisions": revisions, "decoded_statement_leaf_changes": changes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path, nargs=2)
    args = parser.parse_args()
    pins = json.loads((HERE / "SOURCE-PINS.json").read_bytes())["test_archives"]
    actual = comparison(args.archives, pins)
    require(actual == json.loads((HERE / "SOURCE-COMPARISON.json").read_bytes()), "source report differs")
    print("Both archive pins, all manifest entries, the selected bytes and their field-level comparison match.")
