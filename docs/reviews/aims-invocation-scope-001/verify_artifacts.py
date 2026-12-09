#!/usr/bin/env python3
"""Verify saved artifacts and exact answers, not the semantics of a reader."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parent


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f'Duplicate JSON key: {key}')
            result[key] = value
        return result
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def index_cases(rows):
    keys = [r['case_id'] for r in rows]
    assert len(keys) == len(set(keys)), 'Duplicate case_id'
    return {r['case_id']: r for r in rows}


def main():
    pack = ROOT / 'reader-pack'
    challenge = read_json(pack / 'challenge.json')
    commitment = read_json(pack / 'commitment.json')
    template = read_json(pack / 'response-template.json')
    response = read_json(ROOT / 'AIMS_Scope_Blind_Response.json')
    reveal = read_json(ROOT / 'reveal.json')
    challenge_hash = sha(pack / 'challenge.json')
    assert all(x['challenge_sha256'] == challenge_hash for x in [commitment, template, response, reveal])
    assert sha(ROOT / 'reveal.json') == commitment['reveal_sha256']
    assert len(bytes.fromhex(reveal['salt_hex'])) == 32
    assert (ROOT / 'reveal.json').read_bytes().endswith(b'\n')
    assert challenge['edition'] == commitment['edition'] == reveal['edition'] == 'aims-scope-reader-1'
    members = ['README.md', 'challenge.json', 'commitment.json', 'response-template.json']
    with zipfile.ZipFile(ROOT / 'aims-scope-reader-pack.zip') as z:
        assert sorted(z.namelist()) == sorted(members)
        for member in members:
            assert z.read(member) == (pack / member).read_bytes()
    actual = index_cases(response['results'])
    expected = index_cases(reveal['results'])
    cases = index_cases(challenge['cases'])
    blanks = index_cases(template['results'])
    assert set(actual) == set(expected) == set(cases) == set(blanks)
    assert len(actual) == 7
    fields = ['raw_reports', 'resolved_invocation_refs', 'invocation_refs_in_pair', 'final_event_refs_in_pair', 'final_claims']
    matches = 0
    for case_id, row in actual.items():
        assert type(row['reason']) is str and row['reason'].strip()
        assert row['raw_reports'] == len(cases[case_id]['reports']) == 2
        for field in fields:
            a, e = row[field], expected[case_id][field]
            assert type(a) is type(e) and a == e, (case_id, field, e, a)
            matches += 1
        assert type(row['raw_reports']) is int and type(row['resolved_invocation_refs']) is int
        for field in ['invocation_refs_in_pair', 'final_event_refs_in_pair']:
            assert row[field] is None or type(row[field]) is int
        assert row['final_claims'] in ['consistent', 'conflict', 'unresolved']
        assert all(blanks[case_id][f] == '' for f in fields + ['reason'])
    result = {
        'verification': 'passed',
        'scope': 'Artifact integrity and exact field agreement only; no semantic evaluation, signature verification or execution test.',
        'case_matches': len(actual),
        'field_matches': matches,
        'scored_fields_per_pair': len(fields),
        'outcome_distribution': dict(Counter(r['final_claims'] for r in actual.values())),
        'challenge_sha256': challenge_hash,
        'reveal_sha256': sha(ROOT / 'reveal.json'),
        'response_sha256': sha(ROOT / 'AIMS_Scope_Blind_Response.json'),
        'reader_pack_sha256': sha(ROOT / 'aims-scope-reader-pack.zip'),
        'zip_members_verified': len(members),
        'reasons_scored_as_exact_matches': False
    }
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
