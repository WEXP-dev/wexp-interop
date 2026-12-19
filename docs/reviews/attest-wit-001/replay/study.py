"""Replay the source extraction or check the supplied extraction offline. Python 3.11+."""
from pathlib import Path
import json,csv,re,hashlib,sys,tomllib,argparse
from core import check,require
root=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_bytes())
def lines(text,needle,start=1,end=None):
    hits=[n for n,t in enumerate(text.splitlines(),1) if n>=start and (not end or n<=end) and needle in t]
    require(len(hits)==1,repr((needle,hits)))
    return hits[0]
def extract(folder):
    raw={}
    for s in check()['external_files']:
        b=(folder/s['local']).read_bytes()
        require(len(b)==s['bytes'] and hashlib.sha256(b).hexdigest()==s['sha256'] and hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()==s['blob'],s['key'])
        raw[s['key']]=b.decode('utf-8')
    ta=raw['taxonomy']
    within=lines(ta,'conveyed within handshake via TLS extensions')
    require('does not perform appraisal' in ta.splitlines()[within],'conveyance')
    e=raw['expat']
    result={'intra':{'projection':['within','Evidence'],'transfer_line':within},'source_count':len(raw)}
    for kind,anchor,forward,result_label in [('passport','fig-passport','Sends Evidence','Gets Attestation result'),('background','fig-background','Send Evidence','Result ')]:
        end=lines(e,'{: #'+anchor+' ')
        start=max(i for i,x in enumerate(e.splitlines(),1) if i<end and x.startswith('~~~aasvg'))
        def pos(t):return lines(e,t,start,end)
        events=dict(handshake=pos('Regular TLS Handshake'),request=pos('Authenticator Request'),to_verifier=pos(forward),result=pos(result_label),authenticator=pos('Exported Authenticator('))
        h,r,v,t,a=events.values()
        require(h<r<min(a,v) and v<t and (t<a or a<v),'unexpected order')
        # Map the tail of the drawn arrow to the nearest participant column.
        cols=[i for i,x in enumerate(e.splitlines()[h-2]) if x=='|']
        route=e.splitlines()[v]
        startcol=route.index('-')-1
        require(startcol in cols and route.index('>')==cols[-1]-1,'arrow endpoints')
        sender='client' if startcol==cols[0] else 'server'
        obj='Attestation Result' if t<a else 'Evidence'
        section=e.split('## Applicability to Client and Server Authentication')[1].split('# Architecture')[0]
        part=section.split('- '+obj+' (')[1].split('\n- ')[0]
        require('includes '+('the Attestation Result' if t<a else 'it')+' in the `cmw_attestation`' in part,'message type')
        result[kind]={'projection':['after',obj,sender,('before' if v<a else 'after')+' authenticator'],'lines':events,'verifier_sender_column':startcol+1}
    require('before sending any application data' in e,'timing')
    result['release_clauses']={k:lines(raw['agent'],needle,1288,1297) for k,needle in [('review','at review time'),('delivery','at delivery time'),('entitlement','lose authorization'),('currency','current entitlement'),('enforcement','enforced that decision')]}
    result['mock_test_feature']='mock' in tomllib.loads(raw['cargo'])['dev-dependencies']['tdx-quote']['features']
    require('mock quotes' in raw['implementation'] and result['mock_test_feature'],'test context')
    for k in ['main','measurements']:
        mod=raw[k]
        conn=mod.split('pub async fn connect(')[1].split('pub async fn connect_with')[0]
        ret=re.search(r'Result<(.+), Error>',conn).group(1)
        type_label={'quinn::Connection':'connection','(quinn::Connection, MultiMeasurements)':'connection and measurements'}[ret]
        require(conn.index('endpoint.connect') < conn.index('handle_connection_client') < conn.index('Ok('),'connection sequence')
        cases=mod.split('#[tokio::test]')[1:]
        require(len(cases)==2,'examples')
        names=[re.search(r'async fn (\w+)',s).group(1) for s in cases]
        configs=[re.findall(r'attestation_type: AttestationType::(\w+)',s) for s in cases]
        counts=[s.count('new_mock_tdx()') for s in cases]
        require(counts==[2,2],'configured validators')
        result[k]={'projection':[type_label,*configs],'tests':names,'mock_validator_calls':counts,'connect_line':lines(mod,'pub async fn connect(')}
    return result
def delivery(row):
    member=row[{'review':'at_review','delivery':'at_release'}[row['approval']]]
    ok=member=='yes' and row['entitlement']=='current'
    report=(row['observed_recipient'],row['observed_attempt'])==('R','1')
    return ('eligible' if ok else 'withhold','reported' if report else 'unknown')
def compare(src):
    exp=load(root/'study/expectations.json')
    for k,v in exp.items():require(v==src[k]['projection'],k)
    rows=list(csv.DictReader((root/'study/delivery.csv').read_text().splitlines()))
    require(len(rows)==len({r['id'] for r in rows})==12,'size')
    output=[]
    for r in rows:
        for mode in ('intra','passport','background'):
            given={**r,'carrier':src[mode]['projection'][:2]}
            gate,record=delivery(given)
            require((gate,record)==(r['expected_gate'],r['expected_record']),r['id'])
            output.append(dict(id=r['id'],view=mode,timing=given['carrier'][0],at_peer=given['carrier'][1],gate=gate,record=record))
    return output
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--sources',type=Path)
    ap.add_argument('--record',action='store_true')
    a=ap.parse_args()
    check()
    path=root/'results'
    s=extract(a.sources) if a.sources else load(path/'source.json')
    out=compare(s)
    if a.record:
        require(a.sources is not None,'cache required')
        path.mkdir(exist_ok=True)
        for f,v in [('source',s),('delivery',out)]:
            with (path/(f+'.json')).open('x') as h:json.dump(v,h,indent=2);h.write('\n')
    else:require(s==load(path/'source.json') and out==load(path/'delivery.json'),'recorded result mismatch')
    print('Verified fresh source extraction' if a.sources else 'Checked saved projections only','| 12 rows x 3 transport descriptions')
if __name__=='__main__':main()
