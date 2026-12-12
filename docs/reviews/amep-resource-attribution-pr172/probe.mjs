// Narrow, synthetic review probes. No external actions and no upstream source edits.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { importRecord } from './upstream/packages/conformance/src/import.mjs';
import { agentReceipts, receiptHash } from './upstream/packages/conformance/src/profiles/agent-receipts.mjs';
import { Key, keyset, sdk, sigOk } from './upstream/packages/js/src/index.mjs';
import { canon, digest, evaluate, verdict } from './upstream/packages/js/src/core.mjs';

const root = dirname(fileURLToPath(import.meta.url));
const read = p => JSON.parse(readFileSync(join(root, p), 'utf8'));
const expectationsBytes = readFileSync(join(root, 'probe-expectations.json'));
const expectations = JSON.parse(expectationsBytes);
const inputs = Object.fromEntries(['no-target', 'host-commands', 'host-batch'].map(name => [name,
  read(`upstream/interop/agent-receipts/resource-attribution/inputs/${name}.json`)]));
const { publicKey } = read('upstream/packages/conformance/test/fixtures/agent-receipts/v040.json');
const originalMap = read('upstream/interop/agent-receipts/toolmap.json');
const withResource = resource => {
  const map = structuredClone(originalMap);
  map.tools['system.command.execute'].resource = resource;
  return map;
};
const importOne = (name, template) => importRecord(inputs[name], {
  profile: 'agent-receipts', map: withResource(template), publicKey,
});
const rows = [];
const check = (id, observed, assessment) => {
  const expected = expectations.expected_observations[id];
  if (typeof expected === 'object') {
    for (const [key, value] of Object.entries(expected)) assert.deepEqual(observed[key], value, `${id}.${key}`);
  } else assert.equal(observed, expected, id);
  rows.push({ id, expected_observation: expected, observed, matched_prediction: true, assessment });
};
const summarized = r => r.effect ? {
  imported: true, integrity: r.integrity.verdict,
  resource: r.effect.executed.resource,
  resource_from: r.effect['x-agent-receipts'].resource_from,
  source_sha256: r.effect['x-agent-receipts'].source_sha256,
} : { imported: false, integrity: r.integrity.verdict, not_imported: r.not_imported };

for (const [name, id] of [['no-target', 'dynamic_target_no_target'], ['host-commands', 'dynamic_target_host_commands'], ['host-batch', 'dynamic_target_host_batch']]) {
  check(id, summarized(importOne(name, '{target.resource}')), 'Direct target template controls.');
}
check('dynamic_unrelated_field', summarized(importOne('host-batch', '{issuer.id}')),
  'A genuine substitution from another record field gives resource_from=record, while action.target.resource remains host:batch. This describes a mapping operation, not equality with the issuer target.');
check('malformed_brace_literal', summarized(importOne('host-batch', 'host:commands{')),
  'Concrete origin-classification gap: no recognized placeholder is substituted, yet the result is labelled record and the fixed-map conflict guard is bypassed. No native authorization verdict is claimed for this malformed resource.');

const fullDigestChecks = Object.entries(inputs).map(([name, record]) => ({
  input: name, full_canonical_sha256: digest(record),
  receipt_hash_without_proof: receiptHash(record),
  different: digest(record) !== receiptHash(record).replace(/^sha256:/, ''),
}));
check('full_digest_not_receipt_hash', fullDigestChecks.every(x => x.different), 'The two hash domains are distinct for all three supplied inputs.');
const changedProof = structuredClone(inputs['no-target']);
changedProof.proof.created = '2026-05-23T00:00:01Z';
check('proof_metadata_change', {
  source_signature: agentReceipts.check(changedProof, { publicKey }).verdict,
  receipt_hash_unchanged: receiptHash(changedProof) === receiptHash(inputs['no-target']),
  full_digest_changed: digest(changedProof) !== digest(inputs['no-target']),
}, 'Full-object digest covers proof metadata even where that metadata is outside the receipt signature input. Canonical object identity and authentication of every proof member are different claims.');

// All authority, actors, key roles and control relationships below are synthetic stipulations.
// Ephemeral keys are used only in memory; their private material is never saved.
const issuer = Key.generate('review-issuer', ['issuer']);
const host = Key.generate('review-host', ['host']);
const observer = Key.generate('review-importer', ['observer']);
const keys = keyset(issuer, host, observer);
keys[issuer.kid].operator = 'review-issuer-op';
keys[host.kid].operator = 'review-actor-op';
keys[observer.kid].operator = 'review-observer-op';
const mandate = issuer.sign(sdk.mandate('review-mandate', 'did:user:test',
  sdk.claims(['command.execute'], ['host:commands'], 'write_shared', '2026-12-31T00:00:00Z')), { v: 2 });
const interpretation = host.sign(sdk.interpretation('review-interpretation', 'synthetic-toolmap', '1'), { v: 2 });
const invocation = host.sign(sdk.invocation('review-invocation', mandate.id, interpretation.id,
  '2026-05-23T00:00:00Z', 'command.execute', 'host:commands', 'write_shared', { actor: 'agent:review-runtime' }), { v: 2 });
const imported = importOne('no-target', 'host:commands');
assert.ok(imported.effect);
const effect = observer.sign({ ...imported.effect, invocation: invocation.id, invocation_digest: digest(invocation) }, { v: 2 });
const packetFor = e => sdk.packet([mandate, interpretation, invocation, e], { amepVersion: '0.3' });
const native = e => {
  const results = evaluate(packetFor(e), keys, sigOk);
  return { results, verdict: verdict(results) };
};
const evidence = {};
const checkedEffect = (id, e, suppliedSource, assessment) => {
  const roundtrip = JSON.parse(JSON.stringify(e));
  const n = native(roundtrip);
  const x = roundtrip['x-agent-receipts'];
  const observed = {
    signature_valid: sigOk(roundtrip, keys[observer.kid]),
    native_outcome: n.verdict.outcome, native_invariant: n.verdict.invariant,
    source_digest_present: typeof x?.source_sha256 === 'string',
    source_digest_matches: typeof x?.source_sha256 === 'string' && x.source_sha256 === digest(suppliedSource),
    supplied_source_integrity: agentReceipts.check(suppliedSource, { publicKey }).verdict,
    supplied_source_id: suppliedSource.id,
    issuer_named_target: suppliedSource.credentialSubject.action.target?.resource ?? null,
    effect_resource: roundtrip.executed.resource,
  };
  check(id, observed, assessment);
  evidence[id] = { packet: packetFor(roundtrip), supplied_source: suppliedSource, native: n };
};
checkedEffect('signed_roundtrip', effect, inputs['no-target'],
  'The importer signature remains valid after JSON serialization and parsing; it authenticates the source digest claim. Native preservation relies on stipulated synthetic authority and independent operator entries.');
const tampered = structuredClone(effect);
tampered['x-agent-receipts'].source_sha256 = '0'.repeat(64);
checkedEffect('unsigned_digest_tamper', tampered, inputs['no-target'], 'Mutating a signed digest without re-signing invalidates the importer signature.');
const resigned = observer.sign(tampered, { v: 2 });
checkedEffect('resigned_false_digest', resigned, inputs['no-target'],
  'A newly valid importer signature over a false digest is accepted by native AMEP; the local source comparison rejects the binding. This is the unappraised extension boundary, not a claimed violation of existing native policy.');
checkedEffect('same_id_source_substitution', effect, inputs['host-commands'],
  'The alternative receipt has the same ID and a valid source signature, but fails the full-source digest comparison. Native AMEP does not receive or check the separately supplied source.');
const missing = structuredClone(effect);
delete missing['x-agent-receipts'].source_sha256;
delete missing['x-agent-receipts'].resource_from;
checkedEffect('resigned_missing_extension_members', observer.sign(missing, { v: 2 }), inputs['no-target'],
  'Native AMEP does not require these extension members; a source-reference-aware consumer must enforce its own declared acceptance contract.');

const output = {
  schema: 'amep-pr172-bounded-review-probes/1',
  upstream_commit: 'bc6ff6c06f7bb4caa7d14bceaa2e9e4aea8c4b23',
  expectations_sha256: createHash('sha256').update(expectationsBytes).digest('hex'),
  implementation: 'Unmodified AMEP JavaScript importer and verifier; separate review harness, not an independent AMEP implementation',
  results: rows,
  hash_domains: fullDigestChecks,
  predicted_observations_matched: rows.length,
  review_findings: [
    { id: 'literal-brace-origin', status: 'observed', severity: 'bounded importer attribution correctness', detail: expectations.review_criteria.malformed_brace_literal },
    { id: 'template-origin-semantics', status: 'observed boundary', detail: expectations.review_criteria.dynamic_unrelated_field },
    { id: 'consumer-source-check', status: 'observed boundary', detail: expectations.review_criteria.downstream_binding },
  ],
  limits: expectations.limits,
};
mkdirSync(join(root, 'probe-artifacts'), { recursive: true });
writeFileSync(join(root, 'probe-artifacts', 'public-keys.json'), JSON.stringify(keys, null, 2) + '\n');
writeFileSync(join(root, 'probe-artifacts', 'signed-cases.json'), JSON.stringify(evidence, null, 2) + '\n');
writeFileSync(join(root, 'probe-results.json'), JSON.stringify(output, null, 2) + '\n');
console.log(JSON.stringify(output, null, 2));
