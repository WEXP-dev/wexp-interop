import json, hashlib
from pathlib import Path
R=Path(__file__).parent
V=json.loads((R/'vectors.json').read_text())
B={k:(R/'zones'/f'{k}.json').read_bytes() for k in 'ABCH'}
G={k:json.loads(b)['coordinates'] for k,b in B.items()}
D={k:hashlib.sha256(b).hexdigest() for k,b in B.items()}
def inside(p,r):
    x,y=p
    return sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in zip(r,r[1:]))%2==1
def appraise(v):
    a,b=v['policy'],v['proof']
    checks=[('time-missing',v['observed']),('age',v['age']<=60),('subject',v['subject']),('commitment',v['commitment']),('challenge',v['challenge']),('zone-input',D[a]==D[b] if v['mode']=='digest' else G[a]==G[b]),('predicate',inside(v['point'],G[a][0]) and not any(inside(v['point'],r) for r in G[a][1:])),('result-digest',D[a]==D[v['result']])]
    return next((name for name,ok in checks if not ok),'accept')
if __name__=='__main__':
    print(json.dumps(D,indent=2))
    for v in V:
        actual=appraise(v)
        print(v['id'],actual)
        assert actual==v['expected']
