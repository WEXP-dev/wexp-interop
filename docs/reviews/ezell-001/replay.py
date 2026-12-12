# SPDX-License-Identifier: MIT
"""Check the selected inputs, then replay trusted study code in a new directory."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "source-archive" / "EZELL-001-v0.2.0.zip"
SHA = "2a9b60f0cf1a6e499b578f6fc423b9e54b017f0ab5bfda51065ae573511a3707"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def replay(tmp, live):
    for row in (ROOT / "PACKAGE-MANIFEST.sha256").read_text().splitlines():
        h, path = row.split("  ", 1)
        check(digest((ROOT / path).read_bytes()) == h, path)
    check(digest(ARCHIVE.read_bytes()) == SHA, "archive mismatch")
    with zipfile.ZipFile(ARCHIVE) as z:
        check(z.testzip() is None, "bad member CRC")
        check(z.read("public/edits.en.md") == (ROOT / "PROPOSED-EDITS.md").read_bytes(),
              "edit copy mismatch")
        z.extractall(tmp)
    python = [sys.executable, "-B"]
    subprocess.run(python + ["verify.py"], cwd=tmp, check=True)
    if live:
        for name in ("fresh-1", "fresh-2"):
            subprocess.run(python + ["public/http_lab.py", name], cwd=tmp, check=True)
            report = subprocess.check_output(python + ["public/assess.py", name], cwd=tmp)
            audit = json.loads(report)["audit"]
            expected = json.loads((tmp / "findings/round1.json").read_bytes())["audit"]
            check(audit["equal_bytes"] and audit["c2_visible_sha256"] ==
                  expected["c2_visible_sha256"], "C2 view mismatch")
            print(name, audit["c2_visible_sha256"], "C2 matched")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--http", action="store_true", help="also run two fresh local rounds")
    with TemporaryDirectory() as directory:
        replay(Path(directory), p.parse_args().http)
