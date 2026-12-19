"""Check the public distribution and repeat its offline file trials. Python 3.11+."""
from pathlib import Path
import argparse, hashlib, json, subprocess, sys, zipfile
root=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(test,reason):
    if not test: raise SystemExit(reason)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--node',action='store_true',help='also rerun the supplementary Node pilot')
    args=ap.parse_args()
    plan=json.loads((root/'EXPECTED-DELTA.json').read_text())
    for path,digest in (plan['distribution']|plan['supplement']).items():
        require(sha(root/path)==digest,'Changed file '+path)
    with zipfile.ZipFile(root/'ATTEST-WIT-001-replay.zip') as z:
        files={'ATTEST-WIT-001/'+path.removeprefix('replay/'):root/path for path in plan['distribution'] if path.startswith('replay/')}
        require(sorted(z.namelist())==sorted(files),'ZIP inventory mismatch')
        for name,f in files.items():require(z.read(name)==f.read_bytes(),'ZIP entry differs '+name)
    if (root/'SHA256SUMS').exists():
        for line in (root/'SHA256SUMS').read_text().splitlines():
            h,path=line.split('  ',1)
            require(sha(root/path)==h,path)
    print('OK | all distribution hashes and archive entries match',flush=True)
    subprocess.run([sys.executable,'-B','verify.py'],cwd=root/'replay',check=True)
    if args.node:
        out=subprocess.check_output(['node','reproduce-pilot.mjs'],cwd=root/'pilot-node')
        require(out==(root/'replay/pilot/node-output.json').read_bytes(),'Node output differs')
        print('OK | Node stdout equals saved pilot output')
if __name__=='__main__':main()
