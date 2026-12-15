"""Offline replay of RFC 9942 EID 9386 against the pinned AEE -04 example."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from subprocess import run
import json, os, re
from cbor2 import CBORTag, dumps, loads
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from scitt_cose import verify_receipt

HERE = Path(__file__).resolve().parent
PUB = 'c6822637c7d310ec57627be00ba259d253749f4aaf644470cffbe53a35f73242'
PEM = Ed25519PublicKey.from_public_bytes(bytes.fromhex(PUB)).public_bytes(
    Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)
BUNDLE = '51bc26aa687da306e4cd3d441f9cb7db276e1ca24bded5f3dd205e44b27fd159'
SCHEMAS = {1:'2962a4021ca788b760ab86219802fa3c83af7fd3ce73c3a5cfe75be13dd69d09',
           3:'a3a50e0d8335e5f4fb46b29de54c1419a51ef6bf4fd9025ff218e475069536d7'}
def require(test, message):
    if not test:
        raise ValueError(message)

def enc(item):
    return dumps(item, canonical=True)

def cases():
    blob = (HERE/'complete-bundle.cbor').read_bytes()
    require(sha256(blob).hexdigest() == BUNDLE, 'Wrong input file')
    originals = loads(blob)[1]
    require(len(originals) == 8, 'Expected eight statements')
    pos = 3
    for i, item in enumerate(originals):
        size = len(enc(item))
        raw = blob[pos:pos + size]
        require(raw == enc(item), 'Slice mismatch')
        if i == 0:
            first = raw
        yield f'TS{i+1}', raw, [i != 0, True, True]
        pos += size
    require(len(first) == 537 and first[249:253].hex() == '83010080', 'Wrong singleton')
    # One byte changes in the original statement. The entry and signature are fixed.
    yield 'SIZE', first[:250] + b'\x02' + first[251:], [False, True, False]
    # Encode an empty array at 396 / -1. Update byte-string length, keep signatures.
    protected, hdr, payload, sig = loads(first).value
    rp, _, root, rs = loads(hdr[394][0]).value
    receipt = enc(CBORTag(18, [rp, {396:{-1:[]}}, root, rs]))
    empty = enc(CBORTag(18, [protected, {394:[receipt]}, payload, sig]))
    yield 'EMPTY', empty, [False, False, False]

def ruby(schema, item):
    p = run([os.environ.get('CDDL','cddl'), schema, 'validate', item], capture_output=True)
    if p.returncode == 0:
        return True
    require(p.returncode == 1 and b'CDDL validation failure' in p.stderr+p.stdout,
            (p.returncode, p.stderr[:200]))
    return False

def replay(tmp):
    schemas = {}
    for f, digest in SCHEMAS.items():
        original = (HERE/f'fig{f}.cddl').read_text(encoding='utf-8')
        norm = re.sub(r'\s+', '', re.sub(r';[^\n]*', '', original))
        require(sha256(norm.encode()).hexdigest() == digest, f'Wrong Figure {f}')
        alt, n = re.subn(r'(inclusion[_-]path\s*:\s*\[\s*)\+', r'\g<1>*', original)
        require(n == 1, f'Unexpected number of edits to Figure {f}')
        schemas[f] = [original, alt]
        for j, source in enumerate(schemas[f]):
            (tmp/f'{f}-{j}.cddl').write_text(source, encoding='utf-8')
    rows = []
    for name, raw, expected in cases():
        ph, uh, payload, signature = loads(raw).value
        entry = enc(CBORTag(18, [ph, {}, payload, signature]))
        receipt, = uh[394]
        proofs = loads(receipt).value[1][396][-1]
        require(len(proofs) == int(name != 'EMPTY'), name)
        proof = proofs[0] if proofs else None
        result = verify_receipt(receipt, leaf_entry_hex=entry.hex(), log_public_key_pem=PEM)
        require(result.ok == expected[2], (name, result.errors))
        ruby_checks = {}
        for f, data in [(1,raw), (3,proof)]:
            if data is None:
                ruby_checks[f] = None
                continue
            path = tmp/f'{name}-{f}.cbor'
            path.write_bytes(data)
            ruby_checks[f] = [ruby(tmp/f'{f}-{j}.cddl', path) for j in range(2)]
            require(ruby_checks[f] == expected[:2], (name, f, ruby_checks[f]))
        rows.append(dict(name=name,statement=raw.hex(),entry=entry.hex(),receipt=receipt.hex(),
                         proof=proof.hex() if proof else None, cddl=ruby_checks,
                         verified=result.ok, root=result.root if result.ok else None))
    payload = json.dumps(dict(key=PUB, schemas=schemas, rows=rows))
    run(['node', HERE/'compare.mjs'], input=payload, text=True, check=True)

if __name__ == '__main__':
    with TemporaryDirectory() as d:
        replay(Path(d))
