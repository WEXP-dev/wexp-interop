// Compare the same byte strings with a second CDDL engine and Receipt verifier.
import { readFileSync } from 'node:fs'
import { strict as assert } from 'node:assert'
import { CDDL } from '@cbortech/cbor/cddl'
import { verifyReceipt } from '@sdxc/scitt'

const hex = h => new Uint8Array(Buffer.from(h, 'hex'))
const {key, schemas, rows} = JSON.parse(readFileSync(0, 'utf8'))
const publicKey = await crypto.subtle.importKey('raw', hex(key), 'Ed25519', false, ['verify'])
const compiled = {}
for (const f of [1,3]) compiled[f] = schemas[f].map(s => CDDL.compile(s))
const mark = x => x ? 'yes' : 'no '
const pair = xs => xs ? xs.map(mark).join(' ') : ' -   - '
const lines = ['case    Fig1     Fig3     Receipt', '        pub EID  pub EID  verified']
for (const row of rows) {
  for (const [f, data] of [[1, row.statement], [3, row.proof]]) {
    const result = data === null ? null : compiled[f].map(c => c.validate(hex(data)).valid)
    assert.deepEqual(result, row.cddl[f], row.name + ' Figure ' + f)
  }
  const receipt = await verifyReceipt(hex(row.receipt), {
    entry: hex(row.entry), keys: publicKey, algorithms: [-8]
  })
  assert.equal(receipt.status === 'success', row.verified, row.name)
  if (row.verified) assert.equal(Buffer.from(receipt.data.root).toString('hex'), row.root)
  lines.push([row.name.padEnd(6), pair(row.cddl[1]), pair(row.cddl[3]), mark(row.verified)].join('  ').trimEnd())
}
console.log(lines.join('\n'))
