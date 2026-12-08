#!/usr/bin/env python3
"""Run focused, unmodified upstream checks and two clean SCITT/COSE generations."""
from __future__ import annotations
import concurrent.futures
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

WORKSPACE = Path(__file__).resolve().parents[3]
REPO = WORKSPACE / "pr833"
OUTPUT = Path(__file__).resolve().parent
PYTHON = str(WORKSPACE / "venv/bin/python")
CORPUS = Path("corpora/vectors-scitt-cose")
PIN = "f235c9ec06b0fd8f4bff1504e412e787865809ee"

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run(name: str, command: list[str], cwd: Path, environment_overrides: dict | None = None) -> dict:
    started = datetime.now(timezone.utc).isoformat()
    env = os.environ.copy()
    env.update(environment_overrides or {})
    proc = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True)
    (OUTPUT / (name + ".stdout")).write_text(proc.stdout)
    (OUTPUT / (name + ".stderr")).write_text(proc.stderr)
    result = {"name": name, "command": command, "cwd": str(cwd), "started_at": started,
              "finished_at": datetime.now(timezone.utc).isoformat(), "exit_code": proc.returncode,
              "environment_overrides": environment_overrides or {}}
    (OUTPUT / (name + ".command.json")).write_text(json.dumps(result, indent=2) + "\n")
    return result

def generation(number: int) -> tuple[dict, dict[str, str]]:
    temporary = Path(tempfile.mkdtemp(prefix=f"scitt-pr833-generation-{number}-"))
    target = temporary / CORPUS
    target.mkdir(parents=True)
    (target / "statements").mkdir()
    (temporary / "vectors").mkdir()
    inputs = [CORPUS / "gen_vectors.py", CORPUS / "digest.py", Path("vectors/MANIFEST.json")]
    for path in inputs:
        shutil.copyfile(REPO / path, temporary / path)
    # No existing generated outputs are copied. The generator starts with only
    # its code, its digest helper, and the root predicate-type manifest input.
    result = run(f"generation-{number}", [PYTHON, str(CORPUS / "gen_vectors.py")], temporary)
    inputs_set = {"gen_vectors.py", "digest.py"}
    outputs = {str(path.relative_to(target)): sha256(path)
               for path in sorted(target.rglob("*")) if path.is_file()
               and path.name not in inputs_set and "__pycache__" not in path.parts}
    result["inputs"] = {str(path): sha256(REPO / path) for path in inputs}
    result["generated_hashes"] = outputs
    (OUTPUT / f"generation-{number}.json").write_text(json.dumps(result, indent=2) + "\n")
    shutil.rmtree(temporary)
    return result, outputs

def main() -> int:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
    assert head == PIN, head
    status_before = subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO, text=True)
    environment = {"python": sys.version, "executable": sys.executable, "platform": platform.platform(),
                   "repository_head": head, "git_status_before": status_before,
                   "packages": {x: importlib.metadata.version(x) for x in
                                ["cbor2", "pycose", "pytest", "cryptography"]}}
    (OUTPUT / "environment.json").write_text(json.dumps(environment, indent=2) + "\n")
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        checker_future = pool.submit(run, "checker", [PYTHON, str(CORPUS / "check_vectors.py"), "--json"], REPO)
        pytest_future = pool.submit(run, "pytest", [PYTHON, "-m", "pytest", "-q", str(CORPUS / "tests"), "tests/test_epoch_literals.py"], REPO, {"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"})
        generation_futures = [pool.submit(generation, i) for i in (1, 2)]
        checker = checker_future.result()
        pytest = pytest_future.result()
        gens = [f.result() for f in generation_futures]
    expected_paths = {"MANIFEST.json", "INDEX.md"}
    manifest = json.loads((REPO / CORPUS / "MANIFEST.json").read_text())
    expected_paths.update(e["file"] for e in manifest["vectors"])
    baseline = {p: sha256(REPO / CORPUS / p) for p in sorted(expected_paths)}
    comparisons = []
    for i, (_, actual) in enumerate(gens, 1):
        comparisons.append({"generation": i, "files": len(actual),
                            "missing": sorted(set(baseline) - set(actual)),
                            "extra": sorted(set(actual) - set(baseline)),
                            "different": sorted(p for p in set(baseline) & set(actual) if baseline[p] != actual[p]),
                            "matches_committed_bytes": actual == baseline})
    status_after = subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO, text=True)
    summary = {"repository_head": head, "checker": checker, "pytest": pytest,
               "generated_file_count": len(baseline), "generations": comparisons,
               "generations_identical": gens[0][1] == gens[1][1],
               "baseline_hashes": baseline, "git_status_after": status_after,
               "tracked_worktree_unchanged": status_before == status_after,
               "scope": "Focused upstream corpus checker, temporal regression tests and epoch-literal tests; two clean generations. No full CI, packaging, publishing or deployed service test."}
    (OUTPUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "baseline_hashes"}, indent=2))
    ok = checker["exit_code"] == pytest["exit_code"] == 0 and all(r[0]["exit_code"] == 0 for r in gens)
    ok = ok and all(c["matches_committed_bytes"] for c in comparisons) and status_before == status_after
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
