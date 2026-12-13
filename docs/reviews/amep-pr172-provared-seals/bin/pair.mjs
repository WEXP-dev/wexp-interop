// Standalone process. A selective JWK load failure is opt-in and never used by native.sh.
import {readFileSync} from 'node:fs';
import crypto from 'node:crypto';
import {syncBuiltinESMExports} from 'node:module';
import assert from 'node:assert/strict';
import {sample,trust,treeRoot,canon,metadata,check,keySetId,payload,fingerprint} from './common.mjs';
const {A,B}=JSON.parse(readFileSync(process.argv[3]));
const lines=[...sample.slice(0,3),canon({seal:A}),...sample.slice(3,5),canon({seal:B})];
const cp={expectedSize:7,expectedRoot:treeRoot(lines)};
const pins={issuerKeys:trust.issuerKeys,sealKeys:[A,B].map(s=>keySetId(payload(s).by.keys))};
const rows=[];
for(const [i,r] of [[3,A],[6,B]]){
 const c=payload(r);
 assert.equal(c.size,i);assert.equal(c.root,treeRoot(lines.slice(0,i)));
 assert.equal(c.previous,i===6?fingerprint(A.payload):undefined);
}
function add(id,l=lines,t=pins){const r=check(id,l,t);rows.push(r);return r}
if(process.argv[4]==='--selective'){
  assert.equal(process.version,'v26.13.1');
  const original=crypto.createPublicKey;
  for(const [id,targets,want] of [['A-only',[B],[true,false]],['B-only',[A],[false,true]],['neither',[A,B],[false,false]]]){
    const refused=targets.map(t=>payload(t).by.keys[2].pub);
    let calls=0;
    try {
      crypto.createPublicKey=function(...args){
        const opts=args[0];
        if(opts?.format==='jwk' && opts.key?.alg==='SLH-DSA-SHA2-256s' && refused.includes(opts.key.pub)){
          calls++;throw new Error('test-only selective key load failure');
        }
        return original.apply(this,args);
      };
      syncBuiltinESMExports();
      const r=add(id);
      r.injectedFailures=calls;
      assert.equal(calls,targets.length);
      assert.deepEqual(r.seals.map(s=>s.ok),want);
      assert.equal(!!r.sealGap,targets.length===2);
      assert.deepEqual(r.problems,[]);
      assert.equal(r.notChecked.length,targets.length);
    } finally {crypto.createPublicKey=original; syncBuiltinESMExports();}
  }
  assert.deepEqual(add('native-restored').seals.map(s=>s.ok),[true,true]);
} else {
  const native=add('both-present');
  const ok=process.version==='v26.13.1';
  assert.deepEqual(native.seals.map(s=>s.ok),[ok,ok]);
  assert.equal(!!native.sealGap,!ok);
  assert.deepEqual(native.problems,[]);
  add('both-checkpoint',lines,{...pins,...cp});
  add('no-seal-pin',lines,{issuerKeys:pins.issuerKeys});
  add('only-A-pinned',lines,{...pins,sealKeys:pins.sealKeys.slice(0,1)});
  for(const n of [6,5,4]){
    add('cut-'+n,lines.slice(0,n));
    add('cut-'+n+'-checkpoint',lines.slice(0,n),{...pins,...cp});
  }
  add('drop-action-keep-B',[...lines.slice(0,5),lines[6]]);
}
console.log(JSON.stringify({metadata,selectiveSimulation:process.argv[4]==='--selective',cp,rows},null,2));
