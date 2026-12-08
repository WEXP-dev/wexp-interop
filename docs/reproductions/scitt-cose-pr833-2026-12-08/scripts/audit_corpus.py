#!/usr/bin/env python3
"""Directed byte/time comparison; no corpus or Zhao imports.

Reads pinned Git objects, preserves fetched fixture bytes, derives a bijection by
normalizing ONLY CWT exp/nbf values, receipt CWT iat values and COSE signatures.
CBOR parsing/encoding is stdlib-only. One normalized-content collision is
disambiguated by a separately coded Merkle-root calculation and cryptography's
Ed25519 primitive. This does not establish complete statement validity.
"""
from __future__ import annotations

import csv
import hashlib
import json
import struct
import subprocess
import importlib.metadata
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT / 'agent-evidence-vectors'
EVIDENCE = ROOT / 'evidence'
CORPUS = 'corpora/vectors-scitt-cose'
PINS = {
    'v039': '87eae0bddf217e242c1d85c25c6271c5725f819f',
    'v040': '67bf0158810bd224f50f9d6ee4689d8ea3ce2e6f',
    'main_old28': 'ec9ff76cfdad65390be2d28eb57b45a0b7db9681',
    'pr833_new28': 'f235c9ec06b0fd8f4bff1504e412e787865809ee',
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_bytes(commit: str, path: str) -> bytes:
    return subprocess.check_output(['git', '-C', str(REPO), 'show', f'{commit}:{path}'])


@dataclass
class Node:
    major: int
    value: object
    raw: bytes


class Decoder:
    """Small definite-length CBOR decoder with exact byte spans retained."""
    def __init__(self, data: bytes):
        self.data, self.offset = data, 0

    def take(self, n: int) -> bytes:
        out = self.data[self.offset:self.offset + n]
        if len(out) != n:
            raise ValueError('truncated CBOR')
        self.offset += n
        return out

    def node(self) -> Node:
        start = self.offset
        initial = self.take(1)[0]
        major, ai = initial >> 5, initial & 31
        if ai < 24:
            arg = ai
        elif ai in (24, 25, 26, 27):
            width = {24: 1, 25: 2, 26: 4, 27: 8}[ai]
            arg = int.from_bytes(self.take(width), 'big')
        else:
            raise ValueError('unsupported indefinite or reserved CBOR encoding')
        if major == 0:
            value = arg
        elif major == 1:
            value = -1 - arg
        elif major == 2:
            value = self.take(arg)
        elif major == 3:
            value = self.take(arg).decode('utf-8')
        elif major == 4:
            value = [self.node() for _ in range(arg)]
        elif major == 5:
            value = [(self.node(), self.node()) for _ in range(arg)]
        elif major == 6:
            value = (arg, self.node())
        elif major == 7:
            if ai == 20:
                value = False
            elif ai == 21:
                value = True
            elif ai == 22:
                value = None
            elif ai in (25, 26, 27):
                fmt, width = {25: ('>e', 2), 26: ('>f', 4), 27: ('>d', 8)}[ai]
                value = struct.unpack(fmt, arg.to_bytes(width, 'big'))[0]
            else:
                raise ValueError(f'unsupported CBOR simple value {ai}')
        else:
            raise ValueError('bad CBOR major')
        return Node(major, value, self.data[start:self.offset])

    def decode(self) -> Node:
        node = self.node()
        if self.offset != len(self.data):
            raise ValueError('trailing CBOR bytes')
        return node


def plain(node: Node):
    if node.major == 4:
        return [plain(n) for n in node.value]
    if node.major == 5:
        pairs = [(plain(k), plain(v)) for k, v in node.value]
        out = dict(pairs)
        if len(out) != len(pairs):
            raise ValueError('duplicate CBOR map key')
        return out
    if node.major == 6:
        tag, child = node.value
        return {'_cbor_tag': tag, 'value': plain(child)}
    return node.value


def decode(data: bytes):
    return plain(Decoder(data).decode())


def jsonable(obj):
    if isinstance(obj, bytes):
        return {'_bytes_hex': obj.hex()}
    if isinstance(obj, dict):
        return {('i:' + str(k) if isinstance(k, int) else 's:' + str(k)): jsonable(v)
                for k, v in obj.items()}
    if isinstance(obj, list):
        return [jsonable(v) for v in obj]
    return obj


def canonical(obj):
    return json.dumps(jsonable(obj), sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def sign1(data: bytes):
    node = Decoder(data).decode()
    tag = None
    if node.major == 6:
        tag, node = node.value
    if node.major != 4 or len(node.value) != 4:
        raise ValueError('not a COSE Sign1 shape')
    p, u, payload, signature = node.value
    if p.major != 2 or u.major != 5:
        raise ValueError('unexpected COSE header encoding')
    result = {
        'tag': tag,
        'protected': decode(p.value),
        'unprotected': plain(u),
        'payload': plain(payload),
        'signature': plain(signature),
    }
    assert encode(result['protected'], preserve_order=True) == p.value, 'protected CBOR encoding does not round-trip'
    assert encode(result['unprotected'], preserve_order=True) == u.raw, 'unprotected CBOR encoding does not round-trip'
    rebuilt = encode([p.value, result['unprotected'], result['payload'], result['signature']], preserve_order=True)
    if tag is not None:
        rebuilt = cbor_head(6, tag) + rebuilt
    assert rebuilt == data, 'COSE framing does not round-trip byte-for-byte'
    return result, {'unprotected_raw': u.raw, 'protected_raw': p.value,
                    'map_orders': [map_orders(result['protected']), map_orders(result['unprotected'])]}


def expand(doc):
    out = {k: v for k, v in doc.items() if k != 'transparentStatement'}
    statement, spans = sign1(bytes.fromhex(doc['transparentStatement']))
    receipts = statement['unprotected'].get(394, [])
    receipt_spans = []
    expanded_receipts = []
    for wire in receipts:
        receipt, rs = sign1(wire)
        receipt_spans.append(rs)
        expanded_receipts.append(receipt)
    if 394 in statement['unprotected']:
        statement['unprotected'][394] = expanded_receipts
    out['transparentStatement'] = statement
    return out, receipt_spans


def normalized(doc):
    out, _ = expand(doc)
    statement = out['transparentStatement']
    for bucket in ('protected', 'unprotected'):
        claims = statement[bucket].get(15)
        if isinstance(claims, dict):
            for label in (4, 5):
                if label in claims:
                    claims[label] = {'_normalized_time_value': label}
    statement['signature'] = {'_normalized_signature': 'statement'}
    for receipt in statement['unprotected'].get(394, []):
        for bucket in ('protected', 'unprotected'):
            claims = receipt[bucket].get(15)
            if isinstance(claims, dict) and 6 in claims:
                claims[6] = {'_normalized_time_value': 6}
        receipt['signature'] = {'_normalized_signature': 'receipt'}
    return sha(canonical(out))


def cbor_head(major, n):
    if n < 24:
        return bytes([(major << 5) | n])
    for ai, width in ((24, 1), (25, 2), (26, 4), (27, 8)):
        if n < 1 << (8 * width):
            return bytes([(major << 5) | ai]) + n.to_bytes(width, 'big')
    raise ValueError('CBOR integer too large')


def map_orders(obj):
    if isinstance(obj, dict):
        return ['map', [[encode(k).hex(), map_orders(v)] for k, v in obj.items()]]
    if isinstance(obj, list):
        return ['list', [map_orders(v) for v in obj]]
    return type(obj).__name__


def encode(obj, preserve_order=False):
    """Encode corpus types; optional map order preserves source framing.

    Default uses RFC 8949 length-first ordering for signature calculations.
    A corpus reject member deliberately inserts unprotected keys noncanonically.
    """
    if obj is None:
        return b'\xf6'
    if obj is False:
        return b'\xf4'
    if obj is True:
        return b'\xf5'
    if isinstance(obj, int):
        return cbor_head(0, obj) if obj >= 0 else cbor_head(1, -1 - obj)
    if isinstance(obj, bytes):
        return cbor_head(2, len(obj)) + obj
    if isinstance(obj, str):
        raw = obj.encode('utf-8')
        return cbor_head(3, len(raw)) + raw
    if isinstance(obj, list):
        return cbor_head(4, len(obj)) + b''.join(encode(v, preserve_order=preserve_order) for v in obj)
    if isinstance(obj, dict):
        pairs = [(encode(k, preserve_order=preserve_order), encode(v, preserve_order=preserve_order)) for k, v in obj.items()]
        if not preserve_order:
            pairs.sort(key=lambda pair: (len(pair[0]), pair[0]))
        return cbor_head(5, len(pairs)) + b''.join(k + v for k, v in pairs)
    raise ValueError(f'unsupported CBOR encoding type {type(obj)}')


def receipt_signature_discriminator(doc):
    """Resolve the base vs wrong-subject pair whose only delta is signature.

    No manifest fields are consulted. This limited check is run ONLY on that
    normalized collision group; it is not a full verifier or conformance claim.
    """
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
    statement, spans = sign1(bytes.fromhex(doc['transparentStatement']))
    unprotected = {k: v for k, v in statement['unprotected'].items() if k != 394}
    entry_array = [spans['protected_raw'], unprotected, statement['payload'], statement['signature']]
    entry = encode(entry_array)
    if statement['tag'] is not None:
        entry = cbor_head(6, statement['tag']) + entry
    outcomes = []
    for wire in statement['unprotected'].get(394, []):
        receipt, rs = sign1(wire)
        proofs = receipt['unprotected'][396][-1]
        assert len(proofs) == 1
        size, index, path = decode(proofs[0])
        assert 0 <= index < size
        fn, sn = index, size - 1
        root = hashlib.sha256(b'\x00' + entry).digest()
        for sibling in path:
            assert sn != 0
            if fn & 1 or fn == sn:
                root = hashlib.sha256(b'\x01' + sibling + root).digest()
                while fn and not (fn & 1):
                    fn >>= 1
                    sn >>= 1
            else:
                root = hashlib.sha256(b'\x01' + root + sibling).digest()
            fn >>= 1
            sn >>= 1
        assert sn == 0
        kid = receipt['protected'][4].hex()
        key = next(k for k in doc['trust']['transparencyServices'] if k['kid'] == kid)
        signed = encode(['Signature1', rs['protected_raw'], b'', root])
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(key['key']['x'])).verify(receipt['signature'], signed)
            outcomes.append(True)
        except InvalidSignature:
            outcomes.append(False)
    return tuple(outcomes)


def diffs(a, b, path=()):
    if type(a) is not type(b):
        return [{'path': list(path), 'old': jsonable(a), 'new': jsonable(b)}]
    if isinstance(a, dict):
        if set(a) != set(b):
            return [{'path': list(path), 'old_keys': sorted(map(str, a)), 'new_keys': sorted(map(str, b))}]
        return [d for k in a for d in diffs(a[k], b[k], path + (k,))]
    if isinstance(a, list):
        if len(a) != len(b):
            return [{'path': list(path), 'old_length': len(a), 'new_length': len(b)}]
        return [d for i, (av, bv) in enumerate(zip(a, b)) for d in diffs(av, bv, path + (i,))]
    return [] if a == b else [{'path': list(path), 'old': jsonable(a), 'new': jsonable(b)}]


def allowed_difference(d):
    p = d['path']
    statement = ['transparentStatement']
    if p == statement + ['signature']:
        return 'statement-signature'
    if p in (statement + ['protected', 15, 4], statement + ['protected', 15, 5]):
        return 'statement-exp-or-nbf'
    r = statement + ['unprotected', 394]
    if p[:3] == r and len(p) >= 5 and isinstance(p[3], int):
        if p[4:] == ['signature']:
            return 'receipt-signature'
        if p[4:] == ['protected', 15, 6]:
            return 'receipt-iat'
    return None


def time_audit(doc):
    tree, _ = expand(doc)
    t = int(datetime.fromisoformat(doc['verificationTime'].replace('Z', '+00:00')).timestamp())
    statement = tree['transparentStatement']
    claims = statement['protected'].get(15, {})
    out = {'verification_time': doc['verificationTime'], 'epoch': t,
           'exp': claims.get(4), 'nbf': claims.get(5),
           'exp_minus_time': claims[4] - t if 4 in claims else None,
           'nbf_minus_time': claims[5] - t if 5 in claims else None,
           'expired_zero_leeway': t >= claims[4] if 4 in claims else False,
           'not_yet_valid_zero_leeway': t < claims[5] if 5 in claims else False,
           'receipts': []}
    for i, receipt in enumerate(statement['unprotected'].get(394, [])):
        rc = receipt['protected'].get(15, {})
        out['receipts'].append({'index': i, 'iat_present': 6 in rc,
                                'iat': rc.get(6), 'iat_minus_time': rc[6] - t if 6 in rc else None})
    return out


def read_corpus(name, commit):
    dest = EVIDENCE / 'inputs' / name
    manifest_raw = git_bytes(commit, CORPUS + '/MANIFEST.json')
    dest.mkdir(parents=True, exist_ok=True)
    (dest / 'MANIFEST.json').write_bytes(manifest_raw)
    manifest = json.loads(manifest_raw)
    records = {}
    for row in manifest['vectors']:
        raw = git_bytes(commit, CORPUS + '/' + row['file'])
        path = dest / row['file']
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        digest = sha(raw)
        assert row['id'] == 'v' + digest[:16], (name, row['id'], digest)
        doc = json.loads(raw)
        assert (json.dumps(doc, indent=2, sort_keys=True) + '\n').encode() == raw, 'unexpected JSON serialization'
        records[row['id']] = {'manifest': row, 'bytes': raw, 'sha256': digest,
                              'doc': doc, 'normal_form': normalized(doc)}
    return {'manifest': manifest, 'manifest_sha256': sha(manifest_raw), 'records': records}


def main():
    sources = {name: read_corpus(name, commit) for name, commit in PINS.items()}
    old = sources['main_old28']['records']
    new = sources['pr833_new28']['records']
    normal_groups = {}
    for vid, rec in new.items():
        normal_groups.setdefault(rec['normal_form'], []).append(vid)
    by_normal = {}
    disambiguation = {'new': {}, 'old': {}}
    for normal, group in normal_groups.items():
        for vid in group:
            discriminator = receipt_signature_discriminator(new[vid]['doc']) if len(group) > 1 else None
            key = (normal, discriminator)
            assert key not in by_normal, 'ambiguous content plus signature check'
            by_normal[key] = vid
            if discriminator is not None:
                disambiguation['new'][vid] = discriminator
    idmap = {}
    for vid, rec in old.items():
        assert rec['normal_form'] in normal_groups, ('no normalized match', vid)
        discriminator = receipt_signature_discriminator(rec['doc']) if len(normal_groups[rec['normal_form']]) > 1 else None
        idmap[vid] = by_normal[(rec['normal_form'], discriminator)]
        if discriminator is not None:
            disambiguation['old'][vid] = discriminator
    assert len(set(idmap.values())) == len(old) == len(new) == 28
    mapping = []
    change_counts = Counter()
    for oid, nid in sorted(idmap.items()):
        a, b = old[oid], new[nid]
        ar, br = a['manifest'], b['manifest']
        for key in ('kind', 'conditions', 'expected', 'cites'):
            assert ar.get(key) == br.get(key), ('manifest semantic change', oid, key)
        assert idmap.get(ar.get('parent')) == br.get('parent'), ('parent link mismatch', oid)
        at, ap = expand(a['doc'])
        bt, bp = expand(b['doc'])
        _, astatement_spans = sign1(bytes.fromhex(a['doc']['transparentStatement']))
        _, bstatement_spans = sign1(bytes.fromhex(b['doc']['transparentStatement']))
        assert astatement_spans['map_orders'] == bstatement_spans['map_orders'], ('statement map order changed', oid)
        changes = diffs(at, bt)
        assert all(allowed_difference(d) for d in changes), ('unexpected wire change', oid, changes)
        for d in changes:
            d['class'] = allowed_difference(d)
            change_counts[d['class']] += 1
            if d['class'] in ('statement-exp-or-nbf', 'receipt-iat'):
                assert d['new'] - d['old'] == -86400, ('unexpected time adjustment', oid, d)
        assert len(ap) == len(bp)
        proof_comparison = []
        for i, (asp, bsp) in enumerate(zip(ap, bp)):
            assert asp['map_orders'] == bsp['map_orders'], ('receipt map order changed', oid, i)
            assert asp['unprotected_raw'] == bsp['unprotected_raw'], ('receipt proof byte change', oid, i)
            proof_comparison.append({'receipt_index': i,
                                     'unprotected_header_sha256': sha(asp['unprotected_raw']),
                                     'bytes_identical': True})
        mapping.append({'old_id': oid, 'new_id': nid, 'kind': ar['kind'],
                        'expected': ar['expected'], 'conditions': ar['conditions'],
                        'old_parent': ar.get('parent'), 'new_parent': br.get('parent'),
                        'old_sha256': a['sha256'], 'new_sha256': b['sha256'],
                        'old_bytes': len(a['bytes']), 'new_bytes': len(b['bytes']),
                        'changed': a['bytes'] != b['bytes'], 'normalized_sha256': a['normal_form'],
                        'in_v039': oid in sources['v039']['records'],
                        'in_v040': oid in sources['v040']['records'],
                        'old_time': time_audit(a['doc']), 'new_time': time_audit(b['doc']),
                        'changes': changes, 'proof_comparison': proof_comparison})
    hist = sources['v039']['records']
    hist40 = sources['v040']['records']
    assert set(hist) == set(hist40)
    assert all(hist[k]['bytes'] == hist40[k]['bytes'] == old[k]['bytes'] for k in hist)
    assert len(hist) == len(hist40) == 27
    summaries = {}
    for name, source in sources.items():
        times = {vid: time_audit(r['doc']) for vid, r in source['records'].items()}
        receipts = [r for t in times.values() for r in t['receipts']]
        summaries[name] = {
            'commit': PINS[name], 'manifest_sha256': source['manifest_sha256'],
            'vectors': len(source['records']), 'kinds': dict(Counter(r['manifest']['kind'] for r in source['records'].values())),
            'all_content_ids_match_file_sha256': True,
            'receipt_count': len(receipts),
            'receipt_iat_present': sum(r['iat_present'] for r in receipts),
            'receipt_iat_absent': sum(not r['iat_present'] for r in receipts),
            'receipt_iat_deltas': dict(Counter(str(r['iat_minus_time']) for r in receipts)),
            'members_with_receipt_iat': sum(any(r['iat_present'] for r in t['receipts']) for t in times.values()),
            'exp_claims': {k: v for k, v in times.items() if v['exp'] is not None},
            'nbf_claims': {k: v for k, v in times.items() if v['nbf'] is not None},
        }
    condition_changes = {
        k: {'old': sources['main_old28']['manifest']['conditions'][k], 'new': v}
        for k, v in sources['pr833_new28']['manifest']['conditions'].items()
        if sources['main_old28']['manifest']['conditions'].get(k) != v
    }
    audit = {
        'method': 'Directed independent stdlib CBOR byte/time comparison; no imported upstream/reader code; two-case signature/root disambiguation using cryptography primitive',
        'scope_limit': 'Not general signature validation, inclusion-proof validation, full conformance, blind study, or independent-source claim; signature/root check limited to the base-vs-wrong-subject normalized collision',
        'source_pins': PINS, 'source_summaries': summaries,
        'mapping_basis': 'Normalized full fixture and expanded CBOR content, excluding only time values and signature bytes; the base-vs-wrong-subject collision is disambiguated by a receipt signature over independently recomputed root, not expected verdict metadata',
        'signature_disambiguation': disambiguation,
        'cryptography_version': importlib.metadata.version('cryptography'),
        'bijection_count': len(mapping), 'renamed': sum(m['old_id'] != m['new_id'] for m in mapping),
        'byte_identical': [m['old_id'] for m in mapping if not m['changed']],
        'v039_v040_all_27_fixture_bytes_identical': True,
        'v039_v040_all_27_still_identical_on_main_old28': True,
        'added_since_v040': sorted(set(old) - set(hist40)),
        'wire_change_counts': dict(change_counts), 'all_observed_wire_changes_allowlisted': True,
        'all_cbor_objects_roundtrip_in_independent_encoder_preserving_original_map_order': True,
        'all_decoded_header_map_orders_unchanged': True,
        'all_json_fixture_serializations_roundtrip_byte_for_byte': True,
        'all_present_time_changes_minus_86400_seconds': True,
        'all_receipt_unprotected_headers_and_contained_proof_bytes_unchanged': True,
        'expected_verdicts_codes_readings_per_case_conditions_and_cites_preserved': True,
        'all_parent_links_preserved_under_id_map': True,
        'global_condition_description_changes': condition_changes,
        'script_sha256': sha(Path(__file__).read_bytes()),
    }
    target = EVIDENCE / 'analysis'
    target.mkdir(exist_ok=True)
    (target / 'mapping.json').write_text(json.dumps(mapping, indent=2, ensure_ascii=False) + '\n')
    (target / 'audit.json').write_text(json.dumps(audit, indent=2, ensure_ascii=False) + '\n')
    (target / 'source-pins.json').write_text(json.dumps({'repository': 'https://github.com/probityai/agent-evidence-vectors', 'pins': PINS,
                                                      'files': {n: {'manifest_sha256': s['manifest_sha256'], 'fixtures': {i: r['sha256'] for i, r in s['records'].items()}} for n, s in sources.items()}}, indent=2) + '\n')
    with (target / 'mapping.csv').open('w', newline='') as out:
        fields = ['old_id', 'new_id', 'kind', 'old_parent', 'new_parent', 'old_sha256', 'new_sha256', 'old_bytes', 'new_bytes', 'changed', 'in_v039', 'in_v040']
        writer = csv.DictWriter(out, fieldnames=fields)
        writer.writeheader()
        writer.writerows({k: row[k] for k in fields} for row in mapping)
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
