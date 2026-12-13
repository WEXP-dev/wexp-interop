"""Independent check for the three published ASCII/integer/boolean test objects only."""
import json, base64, hashlib, sys
from pathlib import Path
from cryptography.hazmat.primitives.serialization import load_pem_public_key
root=Path(sys.argv[1])
a=root/'interop/agent-receipts/resource-attribution'
key=load_pem_public_key(json.loads((root/'packages/conformance/test/fixtures/agent-receipts/v040.json').read_bytes())['publicKey'].encode())
def canon(v):
    return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
ids={'no-target':'f380aacf8adf5cb84c8820781a4473542b5fa529','host-commands':'5ed2e6cd11bf80d01366a9d9666e6e963d586d9f','host-batch':'51167c666fb5ee1cbd7a9f7109832e402817edee'}
proofs={}
for name,oid in ids.items():
    raw=(a/'inputs'/(name+'.json')).read_bytes()
    if hashlib.sha1(b'blob %d\0'%len(raw)+raw).hexdigest()!=oid: raise ValueError(name)
    v=json.loads(raw)
    assert raw.isascii() and canon(v)==raw
    digest=sha(canon(v))
    proof=v.pop('proof')['proofValue']
    assert proof.startswith('u')
    key.verify(base64.urlsafe_b64decode(proof[1:]+'=='),canon(v))
    proofs[name]=dict(signature='verified',signed_object_sha256=digest,wexp_blob=oid)
one=json.loads((a/'expected.json').read_bytes())
two=json.loads((a/'expected-templates.json').read_bytes())['cases']
wanted={k:v for k,v in one.items() if k in ids}
wanted.update({c['name']:c['want'] for c in two})
assert len(wanted)==10
for p in map(Path,sys.argv[2:]):
    rows={}
    for line in p.read_text().splitlines():
        if not line.startswith('ok '): continue
        _,name,obj=line.split(None,2)
        assert name not in rows
        rows[name]=got=json.loads(obj)
        for field,value in wanted[name].items():
            if field=='not_imported_contains': assert value in got['not_imported']
            else: assert got[field]==value
    assert set(rows)==set(wanted)
print(json.dumps(dict(inputs=proofs,logs=len(sys.argv)-2,expected_rows_per_log=len(wanted)),indent=2))
