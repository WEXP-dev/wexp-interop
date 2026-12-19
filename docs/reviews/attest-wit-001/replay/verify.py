"""Check the packet offline. Use core.py separately to invoke the two engines."""
from pathlib import Path
import hashlib,json,subprocess,sys,xml.etree.ElementTree as ET
from collections import Counter
from core import check,require,get,same
from study import compare
from bench import run
r=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def pilot(c):
    o=c['observations']
    a,i,h,e,v=(o[k] if isinstance(o.get(k),dict) else {} for k in ('appraisal','invocation','authority','effect','coverage'))
    q=[(a.get('kind'),a.get('environment'),a.get('tick'))==('hypothetical_hardware','E1',10),
       (i.get('operation'),i.get('tick'))==('O1',20),
       (h.get('operation'),h.get('tick'),h.get('decision'))==('O1',20,'allow'),
       (e.get('operation'),e.get('tick'))==('O1',30)]
    names=['authority','effect','invocation']
    ids=[k+':O1:'+str(t) for k,t in zip(names,[20,30,20])]
    q.append(all(q[1:]) and (v.get('operation'),v.get('start'),v.get('end'),v.get('completeness'))==('O1',20,30,'assumed_by_closed_model') and sorted(v.get('categories',[]))==names and all(sorted(v.get('basis',{}).get(k,[]))==ids for k in ['observed','universe']))
    return ['MODEL_SUPPORTED' if x else 'INSUFFICIENT' for x in q]
def verify():
    sums={p:h for h,p in (line.split('  ',1) for line in (r/'SHA256SUMS').read_text().splitlines())}
    files={str(f.relative_to(r)):sha(f) for f in r.rglob('*') if f.is_file() and f.name!='SHA256SUMS' and '__pycache__' not in f.parts}
    require(sums==files,'package changed')
    check()
    require(compare(get(r/'results/source.json'))==get(r/'results/delivery.json'),'12 delivery cases')
    require(run()==get(r/'results/bench.json'),'file checks')
    p=r/'pilot'
    inputs=get(p/'inputs.json')
    a={(c['id'],i):v for c in inputs['fixtures'] for i,v in enumerate(pilot(c),1)}
    for m in inputs['cases']:
        n=m['assertion']['task']
        a[m['fixture']['id'],n]=pilot(m['fixture'])[n-1]
    old=get(p/'node-output.json')['rows']
    require(len(a)==len(old)==71 and all(a[t['id'],t['task']]==t['actual']==t['expected'] for t in old),'pilot')
    require(sha(p/'node-output.json')==get(p/'receipt.json')['stdout']['sha256'],'Node receipt')
    d=r/'proposal'
    report=get(d/'evidence/comparison.json')['cases']
    require(len(report)==7,'case count')
    for k,x in report.items():
        y=get(d/'expectations'/(k+'.json'))['expected']
        require(same(y,x['wexp_check_observed']) and same(y,x['wexp_ref_observed']),k)
    for cid in ('C3','C4','A03','A10','A12','A13'):
        source=get(r/'wn'/(cid+'.json'))
        arrows=source['arrows']
        svg=ET.parse(r/'wn'/(cid+'.svg')).getroot()
        desc=svg.find('{http://www.w3.org/2000/svg}desc').text
        require(source['title'] in desc and all(i['text'] in desc for i in source['claims']),cid+' description')
        if cid.startswith('A'):
            require(len(arrows)==5 and all((a[cid,i]=='MODEL_SUPPORTED')==(v['state']=='supported') for i,v in enumerate(arrows,1)),cid)
        else:
            core=next(x['wexp_ref_observed'] for k,x in report.items() if k.startswith(cid))
            require(source['verdicts'][0]['verdict']==core['verdict'] and (arrows[-1]['state']=='supported')==core['asserted_claim_supported'],cid)
    print('OK | file digests, 12 x 3 supplied views, 8 file trials, 7 saved Core pairs, 71 pilot checks, 6 diagram projections')
    print('For new source extraction use study.py --sources DIR. For live appraisals use core.py --ref DIR --check DIR.')
if __name__=='__main__':verify()
