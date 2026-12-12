// Minimal local reproduction for PR #172. Run: node repro-malformed-template.mjs
// Requires an unchanged checkout at ./upstream and its local conformance dependency installed.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { importRecord } from './upstream/packages/conformance/src/import.mjs';

const root = dirname(fileURLToPath(import.meta.url));
const repo = join(root, 'upstream');
const pin = 'bc6ff6c06f7bb4caa7d14bceaa2e9e4aea8c4b23';
assert.equal(execFileSync('git', ['rev-parse', 'HEAD'], { cwd: repo, encoding: 'utf8' }).trim(), pin);
const read = p => JSON.parse(readFileSync(join(repo, p), 'utf8'));
const source = read('interop/agent-receipts/resource-attribution/inputs/host-batch.json');
const { publicKey } = read('packages/conformance/test/fixtures/agent-receipts/v040.json');
const run = resource => {
  const map = { tools: { 'system.command.execute': { action: 'command.execute', resource, effect: 'write_shared' } } };
  const result = importRecord(source, { profile: 'agent-receipts', map, publicKey });
  return { template: resource, source_integrity: result.integrity.verdict, imported: result.effect !== null,
    resource: result.effect?.executed.resource ?? null,
    resource_from: result.effect?.['x-agent-receipts'].resource_from ?? null,
    not_imported: result.not_imported };
};
const control = run('host:commands');
const malformed = run('host:commands{');
assert.equal(control.imported, false);
assert.deepEqual([malformed.imported, malformed.resource, malformed.resource_from], [true, 'host:commands{', 'record']);
console.log(JSON.stringify({
  source_pin: pin,
  source_url: `https://github.com/stafordtituss/amep/blob/${pin}/packages/conformance/src/import.mjs`,
  issuer_target: source.credentialSubject.action.target.resource,
  fixed_control: control,
  observed_current_behavior: malformed,
  proposed_desired_behavior: { imported: false, reason: 'Reject malformed templates, or classify zero-substitution literals as map-derived and apply the fixed-map conflict check.' },
  desired_behavior_met: false,
  scope: 'Importer origin classification only. No actual command, authorization decision, WEXP integration or external effect is exercised.'
}, null, 2));
