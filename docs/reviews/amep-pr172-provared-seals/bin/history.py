"""Turn the pinned public archive into a small baseline without redistributing its logs."""
import json, re, sys, hashlib, tarfile
from pathlib import Path
raw=Path(sys.argv[1]).read_bytes()
sha=lambda b: hashlib.sha256(b).hexdigest()
assert sha(raw)=='b81de781d3489e53d025262bbf0392b7878baf2f966a44bccbdbac0d36d984f0'
with tarfile.open(sys.argv[1]) as tar:
    data={m.name:tar.extractfile(m).read() for m in tar.getmembers() if m.isfile()}
files=json.loads(data.pop('LOG-PROVENANCE.json'))['files']
assert set(data)==set(files) and len(data)==29
for k,v in data.items():
    assert sha(v)==files[k]['published_sha256'] and len(v)==files[k]['size']
report={'history_commit':'2a6ebe01c94b0985d895a33cda461dc6f615e545','upstream_commit':'1c2be1da6f21fccd8d7c0949043a72c30bd0813a',
    'archive_sha256':sha(raw),'members_checked':len(data),'regression_sha256':sha(data['regression-1.log']),'runs':{}}
for ver,prefix in [('22.16.0','node22/'),('24.11.1','')]:
    logs=[]
    for i in [1,2]:
        log=data[prefix+'conformance-%d.log'%i]
        assert data[prefix+'regression-%d.log'%i]==data['regression-1.log']
        statuses=[s.strip() for s in log.decode().splitlines() if re.match(r'^\s*(?:not )?ok \d+ - ',s)]
        assert len(statuses)==91
        if i==2: assert statuses==prev
        prev=statuses
        logs.append(dict(exit=int(data[prefix+'exit-%d.txt'%i]),log_sha256=sha(log),
            counts={k:int(v) for k,v in re.findall(r'^# (tests|suites|pass|fail|cancelled|skipped|todo) (\d+)$',log.decode(),re.M)}))
    report['runs'][ver]={'logs':logs,'status_lines':statuses}
print(json.dumps(report,indent=2))
