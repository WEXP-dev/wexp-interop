"""An offline file handoff. All names and payloads are fictional. No transport."""
from pathlib import Path
import sys,subprocess,tempfile,json,csv,hashlib
from study import delivery
from core import require
root=Path(__file__).resolve().parent
# id -> rule input, handoff mode, expected gate, target file present, other path present
trials={
    'B1':('D02','normal','withhold',False,False),
    'B2':('D03','normal','eligible',True,False),
    'B3':('D03','decision-only','eligible',False,False),
    'B4':('D04','normal','withhold',False,False),
    'B5':('D05','normal','withhold',False,False),
    'B6':('D03','other-attempt','eligible',False,True),
    'B7':('D03','other-recipient','eligible',False,True),
    'B8':('D01','normal','eligible',True,False)}
payload=b'ATTEST-WIT-001 | Fictional document X | release O1\n'
target='R-O1-1.txt'
def run():
    rows={r['id']:r for r in csv.DictReader((root/'study/delivery.csv').read_text().splitlines())}
    def child(src,*args):
        return subprocess.run([sys.executable,'-I','-B','-S','-c',src,*args],cwd=d,capture_output=True,check=True,text=True).stdout
    out=[]
    for k,(fid,mode,gate,present,other) in trials.items():
        with tempfile.TemporaryDirectory() as d:
            # The writer sees only the gate and control mode. A different process sees only the directory.
            actual,_=delivery(rows[fid])
            read="""from pathlib import Path
import hashlib,json
print(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path.cwd().glob('*.txt'))}))"""
            before=json.loads(child(read))
            write="""from pathlib import Path
import sys
gate,mode,data=sys.argv[1:]
if gate=='eligible' and mode!='decision-only':
    name={'normal':'R-O1-1.txt','other-recipient':'B-O1-1.txt','other-attempt':'R-O1-2.txt'}[mode]
    with Path(name).open('xb') as f:f.write(bytes.fromhex(data))
"""
            child(write,actual,mode,payload.hex())
            files=json.loads(child(read))
            exact=files.get(target)==hashlib.sha256(payload).hexdigest()
            require(not before and actual==gate and exact==present and len(files)==int(other)+int(present),k)
            out.append(dict(id=k,input=fid,mode=mode,gate=actual,before=before,after=files,exact_target=exact))
    return out
if __name__=='__main__':
    results=run()
    f=root/'results/bench.json'
    if sys.argv[1:]==['--record']:
        with f.open('x') as h:json.dump(results,h,indent=2);h.write('\n')
    else:require(json.loads(f.read_bytes())==results,'handoff does not match')
    for r in results:print(r['id'],r['gate'],r['mode'],list(r['after']),r['exact_target'])
