"""Reconstruct the two books and check prefix roots separately from the AMEP JS code."""
import base64, hashlib, json, sys
from pathlib import Path
fix=Path(sys.argv[1])/'packages/conformance/test/fixtures/provared'
pair=json.loads(Path(sys.argv[2]).read_bytes())
source=(fix/'office-supplies.jsonl').read_bytes().splitlines()
expected=json.loads((fix/'office-supplies.expected.json').read_bytes())
def enc(b): return base64.urlsafe_b64encode(b).rstrip(b'=').decode()
def dec(s): return base64.urlsafe_b64decode(s+'==')
def h(b): return hashlib.sha256(b).digest()
def root(rows):
    if len(rows)==1: return h(b'\0'+rows[0])
    k=1<<((len(rows)-1).bit_length()-1)
    return h(b'\1'+root(rows[:k])+root(rows[k:]))
def line(s):return json.dumps({'seal':s},sort_keys=True,separators=(',',':')).encode()
test=source[:3]+[line(pair['A'])]+source[3:5]+[line(pair['B'])]
assert expected['size']==len(source) and expected['root']==enc(root(source))
for name,rows in [('sample',source),('pair',test)]:
    last=None
    for i,r in enumerate(rows):
        s=json.loads(r).get('seal')
        if not s:continue
        p=dec(s['payload'])
        obj=json.loads(p)
        assert obj['size']==i and obj['root']==enc(root(rows[:i]))
        assert obj.get('previous')==last
        last=enc(h(p))
        print(name,'seal at index',i,'covers',i,'root',obj['root'])
    print(name,'whole book',len(rows),'root',enc(root(rows)),'sha256',h(b'\n'.join(rows)+b'\n').hex())
