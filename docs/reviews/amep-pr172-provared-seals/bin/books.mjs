import * as crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {join} from 'node:path';
import {old,root,metadata,sample,trust,checkpoint,check,payload} from './common.mjs';
const {loadSuite}=await import(join(root,'packages/conformance/src/verify.mjs'));
const s=loadSuite(join(root,'vectors'));
const vectors={total:s.vectors.length,positive:s.vectors.filter(v=>v.file.startsWith('positive/')).length,
  mustReject:s.vectors.filter(v=>v.file.startsWith('must-reject/')).length,sha256:s.sha256};
assert.deepEqual(vectors,{total:785,positive:202,mustReject:583,sha256:'5a5a29d33bdd45770c37d7521ab03b0b64168fe4ed42dfea55d97f0667e2d2ba'});
const seal=JSON.parse(sample[9]).seal, jwks=payload(seal).by.keys;
function attempt(fn){try{return {result:fn()}}catch(e){return {error:e.code,message:e.message}}}
const pub=key=>crypto.createPublicKey({format:'jwk',key});
function probe(method){
  let key, jwk;
  const gen=attempt(()=>{key=crypto.generateKeyPairSync(method).publicKey;return key.asymmetricKeyType});
  const exp=key?attempt(()=>{jwk=key.export({format:'jwk'});return jwk.alg}):null;
  return {method,generate:gen,exportJwk:exp,importJwk:jwk?attempt(()=>pub(jwk).asymmetricKeyType):null};
}
const capabilities=['ml-dsa-87','slh-dsa-sha2-256s'].map(probe);
const verifySeal=rec=>rec.signatures.map((s,i)=>{
 const b=Buffer.from(s.signature,'base64url');
 return {alg:jwks[i].alg,bytes:b.length,...attempt(()=>crypto.verify(null,Buffer.from(s.protected+'.'+rec.payload,'ascii'),pub(jwks[i]),b))};
});
const rows=[],direct={};
function add(id,lines,pins){const r=check(id,lines,pins);rows.push(r);return r}
function change(id,index,fn){
  const e=JSON.parse(sample[9]), sig=e.seal.signatures[index];
  sig.signature=fn(Buffer.from(sig.signature,'base64url')).toString('base64url');
  direct[id]=verifySeal(e.seal);
  return add(id,[...sample.slice(0,9),JSON.stringify(e)]);
}
direct.base=verifySeal(seal);
const base=add('base',sample);
if(process.version==='v24.11.1'){
 assert.equal(direct.base[2].error,'ERR_INVALID_ARG_VALUE');
 assert.equal(capabilities[1].exportJwk.error,'ERR_CRYPTO_JWK_UNSUPPORTED_KEY_TYPE');
 assert.equal(capabilities[0].importJwk.result,'ml-dsa-87');
 assert.deepEqual(base.seals,[{index:9,size:9,ok:old}]);
 assert.equal(!!base.sealGap,!old);
 assert.deepEqual(base.problems,[]);
 assert.deepEqual(base.bookCaps,[]);
 assert(base.notChecked.some(([,p])=>p.includes('SLH-DSA-SHA2-256s')));
}
if(process.version==='v26.13.1'){
 assert.deepEqual(direct.base.map(d=>d.result),[true,true,true]);
 assert.deepEqual(base.seals,[{index:9,size:9,ok:true}]);assert(!base.sealGap);
}
if(!old && process.version!=='v22.16.0'){
 add('base-checkpoint',sample,{...trust,...checkpoint});
 add('no-seal-pin',sample,{issuerKeys:trust.issuerKeys});
 add('no-issuer-pin',sample,{sealKeys:trust.sealKeys});
 add('no-pins',sample,{});
 add('different-seal-pin',sample,{...trust,sealKeys:['AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA']});
 add('different-issuer-pin',sample,{...trust,issuerKeys:['AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA']});
 for(const [name,i] of [['ed',0],['ml',1],['slh',2]]){
  change(name+'-flip',i,b=>{b[100%b.length]^=1;return b});
  change(name+'-short',i,b=>b.subarray(0,-1));
 }
 change('slh-long',2,b=>Buffer.concat([b,Buffer.alloc(1)]));
 add('remove-last-stub-keep-seal',[...sample.slice(0,8),sample[9]]);
 for(const n of [9,8,3]){
   const prefix=sample.slice(0,n);
   add('prefix-'+n,prefix);
   add('prefix-'+n+'-checkpoint',prefix,{...trust,...checkpoint});
 }
 add('prefix-8-size',sample.slice(0,8),{...trust,expectedSize:10});
 add('prefix-8-root',sample.slice(0,8),{...trust,expectedRoot:checkpoint.expectedRoot});
 add('prefix-8-no-seal-pin',sample.slice(0,8),{issuerKeys:trust.issuerKeys});
}
console.log(JSON.stringify({metadata,vectors,capabilities,direct,rows},null,2));
