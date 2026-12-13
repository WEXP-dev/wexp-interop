"""Read-only consistency check. No network or re-execution of AMEP."""
from pathlib import Path
import re,json,hashlib
if not __debug__: raise RuntimeError("run Python without -O")
root=Path(__file__).resolve().parents[1]
import sys,subprocess
logs=json.loads((root/'run-logs.json').read_bytes())
assert set(logs['files'].values())==set(logs['contents'])
assert len(logs['files'])==66
for h,t in logs['contents'].items():
    assert hashlib.sha256(t.encode()).hexdigest()==h
def read(name):
    if name in logs['files']: return logs['contents'][logs['files'][name]].encode()
    return (root/name).read_bytes()
def js(name): return json.loads(read(name))
def sha(b): return hashlib.sha256(b).hexdigest()
def status(b):
    text=b.decode()
    counts={k:int(v) for k,v in re.findall(r'^# (tests|suites|pass|fail|cancelled|skipped|todo) (\d+)$',text,re.M)}
    lines=[s.strip() for s in text.splitlines() if re.match(r'^\s*(?:not )?ok \d+ - ',s)]
    assert len(lines)==counts['tests']+counts['suites']
    assert counts['cancelled']==counts['todo']==0
    return counts,lines
def needs(r):return [x['need'] for x in r['bookCaps']]
def preserved(r):return [i for i,o,_ in r['actions'] if o=='preserved']
def rows(doc):return {r['id']:r for r in doc['rows']}
def ok(r):return [s['ok'] for s in r['seals']]
manifest=root/'SHA256SUMS'
if not manifest.is_file(): raise ValueError('missing manifest')
if manifest.is_file():
    declared={}
    for line in manifest.read_text().splitlines():
        h,n=line.split('  ',1)
        assert n not in declared and not Path(n).is_absolute() and '..' not in Path(n).parts
        declared[n]=h
    actual={str(p.relative_to(root)):sha(p.read_bytes()) for p in root.rglob('*') if p.is_file() and p!=manifest and '__pycache__' not in p.parts}
    assert actual==declared
    print('Verified',len(actual),'package hashes')
for name,meta in js('log-projection.json').items():
    assert sha(read(name))==meta['delivered_sha256']
    assert read(name).count(b'<work>')==meta['substitutions']
prior=root.parent/'amep-resource-attribution-pr172-native-rerun'/'observed-logs.tar.xz'
hist=json.loads(subprocess.check_output([sys.executable,'-B',str(root/'bin/history.py'),str(prior)]))
assert hist['archive_sha256']=='b81de781d3489e53d025262bbf0392b7878baf2f966a44bccbdbac0d36d984f0'
assert hist['regression_sha256']=='996d8135b8a4173ae6f42704e8d63e9dadf4181cef382ba9305d60c1a9638569'
assert js('probes/receipts.json')['logs']==6
fix='87ac1139cedfdd79adbca9501a8a3e7205cdaaf0'
tree='fa44e6a6dcf1ebe2a0acca108541594abb8347d9'
for v,p,f,s in [('22.16.0',76,1,3),('24.11.1',80,0,0),('26.13.1',80,0,0)]:
    for i in (1,2):
        prefix='results/%s-%s/'%(v,i)
        m=js(prefix+'before.json')
        assert m==js(prefix+'after.json') and m['tree']==tree and m['commit']==fix and m['files']==1545 and len(m['executables'])==3
        assert int(read(prefix+'exit.txt'))==f and int(read(prefix+'regression-exit.txt'))==0
        assert sha(read(prefix+'regression.log'))==hist['regression_sha256']
        c,lines=status(read(prefix+'conformance.log'))
        assert c==dict(tests=80,suites=11,fail=f,cancelled=0,skipped=s,todo=0,**{'pass':p})
        assert 'ok 1 - the reference JavaScript verifier agrees on every vector' in lines
        if i==2: assert lines==previous
        previous=lines
        if v=='24.11.1': assert b'5796fd9700e83170bc7ddfdf7f18858c794a9f91cb39dd6f9e95060b292f2563' in read(prefix+'environment.txt')
    if v in hist['runs']:
        h=hist['runs'][v]
        assert all(t['exit']==1 for t in h['logs'])
        changes=[(a,b) for a,b in zip(h['status_lines'],lines) if a!=b]
        if v.startswith('22'): assert h["status_lines"]==lines
        else:
            assert len(h["status_lines"])==len(lines) and len(changes)==2 and all(a=='not '+b for a,b in changes)
            assert 'sample book' in changes[0][0] and 'import-book: Provared' in changes[1][0]
    a=js('probes/'+v+'-1.json')
    assert a['metadata']['commit']==fix and a['metadata']['node']=='v'+v
    assert a['vectors']['total']==785
    print(v,'x2',p,'passed,',f,'failed,',s,'skipped, matching TAP statuses, one retained API probe')
parent=rows(js('probes/parent.json'))['base']
assert js('probes/parent-before.json')==js('probes/parent-after.json')
assert ok(parent)==[True] and not parent['sealGap']
for v in ['24.11.1','26.13.1']:
    supported=v.startswith('26')
    d=js('probes/'+v+'-1.json')
    r=rows(d)
    assert len(r)==24
    b=r['base']
    assert parent['bytesSha256']==b['bytesSha256'] and parent['actions']==b['actions']
    assert ok(b)==[supported] and bool(b['sealGap'])!=supported
    assert b['problems']==[] and needs(b)==[] and preserved(b)==[2,4]
    if not supported: assert parent['notChecked']==b['notChecked']
    assert needs(r['no-seal-pin'])==['trusted_seal_key'] and ok(r['no-seal-pin'])==[supported]
    assert needs(r['no-issuer-pin'])==['trusted_issuer_key']
    assert needs(r['no-pins'])==['trusted_issuer_key','trusted_seal_key']
    assert not r['different-issuer-pin']['packet']
    assert needs(r['different-seal-pin'])==['intact_book']
    for k in ['no-seal-pin','no-issuer-pin','no-pins','different-seal-pin','ml-flip','ed-flip','remove-last-stub-keep-seal']:
        assert not preserved(r[k])
    for k in ['ml-flip','ed-flip','remove-last-stub-keep-seal']:
        assert r[k]['problems'] and needs(r[k])==['intact_book']
    for key,n in [('slh-flip',29792),('slh-short',29791),('slh-long',29793)]:
        a=r[key]
        probe=d['direct'][key][2]
        assert probe['bytes']==n and ok(a)==[False]
        if supported: assert probe['result'] is False and a['problems'] and needs(a)==['intact_book'] and not preserved(a)
        else: assert probe['error']=='ERR_INVALID_ARG_VALUE' and not a['problems'] and a['sealGap'] and preserved(a)==[2,4]
    for n in [3,8,9]:
        a=r['prefix-'+str(n)];z=r['prefix-'+str(n)+'-checkpoint']
        assert a['sealGap'] and not a['problems'] and preserved(a)
        assert needs(z)==['intact_book','intact_book'] and not preserved(z)
    assert [6,'violated','I2'] in r['prefix-8-checkpoint']['actions']
    pair=rows(js('probes/pair-'+v+'.json'))
    assert ok(pair['both-present'])==[supported,supported]
    for n in [4,5,6]:
        a=pair['cut-'+str(n)];z=pair['cut-'+str(n)+'-checkpoint']
        assert ok(a)==[supported] and bool(a['sealGap'])!=supported and not a['problems'] and not needs(a)
        assert needs(z)==['intact_book','intact_book'] and not preserved(z)
    assert needs(pair['drop-action-keep-B'])==['intact_book']
mixed=rows(js('probes/pair-selective.json'))
for k,want in [('A-only',[True,False]),('B-only',[False,True]),('neither',[False,False]),('native-restored',[True,True])]:
    x=mixed[k]
    assert ok(x)==want and bool(x['sealGap'])==(not any(want)) and not x['problems']
    assert x['bytesSha256']==pair['both-present']['bytesSha256']
print('API results match the recorded observations, including the wrong-length discrepancy and the selective simulation')
for name,want in [('24.11.1-before',(0,1,0)),('22.16.0',(4,1,3)),('24.11.1',(8,0,0)),('26.13.1',(8,0,0)),('24.11.1-full',(81,0,0)),('26.13.1-full',(81,0,0))]:
    c,t=status(read('optional/'+name+'.log'))
    assert tuple(c[k] for k in ['pass','fail','skipped'])==want
    assert int(read('optional/'+name+'.exit'))==want[1]
    assert any('a wrong-length SLH-DSA' in l and l.startswith('not ok' if 'before' in name else 'ok') for l in t)
assert sha(read('optional/slh-length.patch'))=='280d6df4d5784025ec589594926f68196a668e3b9348fe704e4d6c1634a89d19'
print('Separate local patch checks passed. This checker replays no implementation.')
