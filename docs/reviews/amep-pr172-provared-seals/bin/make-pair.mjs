// Create only two signed public test entries. No private keys leave this process.
import {generateKeyPairSync,randomBytes,sign} from 'node:crypto';
import {sample,payload,canon,treeRoot,fingerprint} from './common.mjs';
const labels=JSON.parse(sample[9]).seal.signatures.map(s=>s.protected);
function make(lines,name,when,previous){
  const pairs=['ed25519','ml-dsa-87','slh-dsa-sha2-256s'].map(alg=>generateKeyPairSync(alg));
  const keys=pairs.map(({publicKey},i)=>({...publicKey.export({format:'jwk'}),alg:payload(JSON.parse(sample[9]).seal).by.keys[i].alg}));
  const obj={by:{name,keys},id:randomBytes(16).toString('base64url'),type:'provared.seal.v0',size:lines.length,root:treeRoot(lines),when};
  if(previous) obj.previous=fingerprint(previous.payload);
  const encoded=Buffer.from(canon(obj)).toString('base64url');
  return {payload:encoded,signatures:pairs.map(({privateKey},i)=>({protected:labels[i],
    signature:sign(null,Buffer.from(labels[i]+'.'+encoded,'ascii'),privateKey).toString('base64url')}))};
}
const prefix=sample.slice(0,3);
const A=make(prefix,'Test recorder A','2026-10-05T09:05:00Z');
const B=make([...prefix,canon({seal:A}),...sample.slice(3,5)],'Test recorder B','2026-10-05T09:25:00Z',A);
console.log(JSON.stringify({A,B}));
