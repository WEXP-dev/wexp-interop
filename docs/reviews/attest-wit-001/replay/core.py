"""Two pinned Core-02 appraisers. Run from any directory with Python 3.11+."""
import argparse, hashlib, json, subprocess, sys, tempfile
from pathlib import Path
from itertools import chain
root=Path(__file__).resolve().parent
p=root/'proposal'
def get(f):return json.loads(f.read_bytes())
def require(ok,why):
    if not ok:raise ValueError(why)
def check():
    frozen=get(p/'FREEZE.json')['files']
    files={str(f.relative_to(p)):hashlib.sha256(f.read_bytes()).hexdigest() for f in p.rglob('*') if f.is_file() and 'evidence' not in f.relative_to(p).parts and f.name not in ('FREEZE.json','RESULT-ROW.json')}
    require(files==frozen,'freeze changed')
    return get(p/'SOURCE-PINS.json')
# Core sets are unordered. Ordered local reference pairs retain their order.
sets=set('qualifiers profile_identifiers basis_refs reasons limitations base_findings qualifier_findings recorder_relations counter_evidence evaluation_scope profile_evaluation_gaps inherited_limitations fatal_conditions affected_claims fatal_reasons substantive_reasons evaluation_gaps evaluation_gap_entries supported_claims maximal_supported_claims support_entries support_relations'.split())
def logical(x,k=''):
    if isinstance(x,dict):return {u:logical(v,u) for u,v in x.items()}
    if isinstance(x,list):
        v=[logical(e) for e in x]
        return sorted(v,key=encode) if k in sets else v
    return x
def encode(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def same(a,b):return encode(logical(a))==encode(logical(b))
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--ref',type=Path,required=True)
    ap.add_argument('--check',type=Path,required=True)
    ap.add_argument('--output',type=Path)
    a=ap.parse_args()
    pins=check()
    run={'python':sys.version.split()[0],'cases':{}}
    dirs={'wexp_ref':a.ref,'wexp_check':a.check}
    driver="""
import sys,json
sys.path.insert(0,sys.argv[1])
if sys.argv[2]=='wexp_ref':
    from wexp_ref.core02.appraiser import appraise
else:
    from wexp_check import appraise
n,p=json.load(sys.stdin)
print(json.dumps(appraise(n,p)))
"""
    with tempfile.TemporaryDirectory() as td:
        for key,src in dirs.items():
            run[key]=pins[key]['commit']
            for m in pins[key]['modules']:
                raw=(src/m['path']).read_bytes()
                require(hashlib.sha256(raw).hexdigest()==m['sha256'],m['path'])
                dst=Path(td)/key/m['path']
                dst.parent.mkdir(parents=True,exist_ok=True)
                dst.write_bytes(raw)
        for f in sorted((p/'inputs').glob('*.json')):
            cid=f.stem
            n=get(f)['input']
            expected=get(p/'expectations'/f.name)['expected']
            row=run['cases'][cid]={'expected_verdict':expected['verdict']}
            for key in dirs:
                sub=Path(td)/key
                if key=='wexp_ref':sub=sub/'src'
                r=subprocess.run([sys.executable,'-I','-S','-B','-c',driver,str(sub),key],input=json.dumps([n,get(p/'profiles.json')]),capture_output=True,text=True,check=True,cwd=td)
                actual=json.loads(r.stdout)
                row[key+'_observed']=actual
                row[key+'_equals_expected']=same(expected,actual)
                if not same(expected,actual):
                    row[key+'_differing_components']=sorted(k for k in set(expected)|set(actual) if not same({k:expected.get(k)},{k:actual.get(k)}))
            row['appraisers_equal']=same(row['wexp_ref_observed'],row['wexp_check_observed'])
            print(cid,row['wexp_ref_observed']['verdict'],row['wexp_ref_observed']['substantive_reasons'],row['appraisers_equal'],row['wexp_ref_equals_expected'],row.get('wexp_ref_differing_components',[]))
    if a.output:
        with a.output.open('x') as f:json.dump(run,f,sort_keys=True,indent=1); f.write('\n')
    require(len(run['cases'])==7 and all(r['appraisers_equal'] and r['wexp_ref_equals_expected'] and r['wexp_check_equals_expected'] for r in run['cases'].values()),'mismatch')
if __name__=='__main__':main()
