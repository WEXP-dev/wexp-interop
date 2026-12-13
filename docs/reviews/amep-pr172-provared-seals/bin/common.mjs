import {readFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
export const root=resolve(process.argv[2]);
export const commit=execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim();
export const old=commit==='1c2be1da6f21fccd8d7c0949043a72c30bd0813a';
assert(old||commit==='87ac1139cedfdd79adbca9501a8a3e7205cdaaf0');
const pkg=join(root,'packages');
export const {Key,sigOk}=await import(join(pkg,'js/src/index.mjs'));
export const {evaluate,canon}=await import(join(pkg,'js/src/core.mjs'));
export const {importProvaredBook,capVerdict,treeRoot,keySetId,fingerprint}=await import(join(pkg,'conformance/src/profiles/provared.mjs'));
const fixtures=join(pkg,'conformance/test/fixtures/provared');
export const sample=readFileSync(join(fixtures,'office-supplies.jsonl'),'utf8').trimEnd().split('\n');
export const expected=JSON.parse(readFileSync(join(fixtures,'office-supplies.expected.json')));
export const trust={issuerKeys:[expected.issuerKey],sealKeys:expected.sealKeys};
export const checkpoint={expectedSize:expected.size,expectedRoot:expected.root};
export const sha=b=>createHash('sha256').update(b).digest('hex');
export const pack=lines=>lines.join('\n')+'\n';
export const payload=rec=>JSON.parse(Buffer.from(rec.payload,'base64url'));
assert.equal(sample.length,10);
assert.equal(treeRoot(sample),expected.root);
assert.equal(treeRoot(sample.slice(0,9)),payload(JSON.parse(sample[9]).seal).root);
const keys={issuer:Key.generate('ii',['issuer','approver']),host:Key.generate('ih',['host']),observer:Key.generate('io',['observer'])};
export function check(id,lines,pins=trust){
  const text=pack(lines);
  const out=importProvaredBook(text,{keys,trust:pins});
  const judged=out.packet?capVerdict(evaluate(out.packet,out.keys,sigOk,[],structuredClone(out.state)),out).results:[];
  const seals=out.lines.filter(l=>l.role==='seal').map(l=>({index:l.line,...l.seal}));
  return {id,bytesSha256:sha(text),length:lines.length,root:treeRoot(lines),pins,
     seals,problems:out.lines.flatMap(l=>l.problems.map(p=>[l.line,p])),
     notChecked:out.lines.flatMap(l=>l.notChecked.map(p=>[l.line,p])),
     sealGap:out.gaps.find(g=>g.need==='seal')?.detail??null,
     otherGaps:out.gaps.filter(g=>g.need!=='seal').map(g=>g.need),bookCaps:out.bookCaps,
     packet:!!out.packet,actions:judged.map(r=>[out.byInvocation[r.id],r.outcome,r.invariant])};
}
export const metadata={node:process.version,bundledOpenSSL:process.versions.openssl,commit};
