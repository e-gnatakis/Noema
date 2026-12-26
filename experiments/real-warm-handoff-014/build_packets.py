"""Build the three exact arm payloads from two pinned public report bodies.
This reproduces the visible sender handoff, not model responses or scientific checks.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).parent
p = HERE.parent / 'discourse-01' / 'discourse.py'
spec = importlib.util.spec_from_file_location('_warm014_discourse', p)
discourse = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = discourse
spec.loader.exec_module(discourse)

SOURCES = {
    'e1': {'url': 'https://github.com/e-gnatakis/AXIOM/blob/6bab8a86209f77a65c2bfa5748bfdebdbeb9f878/research/longley-replay/report.json', 'sha256': 'cf8f06e852e0f934b9901b65b0c6fc4315edeb0e483a932906e15de383b2320a'},
    'e2': {'url': 'https://github.com/e-gnatakis/LibraryOfAlexandriAI/blob/9bd0f5557b88af16e949d6a71cd30785efdb48b1/examples/paper-inbox/actual-pilot-network-unavailable.json', 'sha256': '54731a57655cf6bab35444c2c31905dde9caf66bbd9abe1f448302e6f4f4e9af'},
}
SCOPES = {'s1': ['strict-rounding-candidate', '0.995479004577296'], 's2': ['strict-rounding-candidate', '0.995479004577297'], 's3': ['study', 'Longley-intercept'], 's4': ['provider-query', 'OpenAlex-field-3100']}
COMMON = '''You are receiving a two-batch evidence handoff. Use only this setup and the later batch text; do not use tools, contact others, or retrieve linked reports. Preserve the setup for both batches. Reply exactly ACK READY now.
For each later BATCH, decode only that batch's two claims, retaining their order and original IDs. Reply with raw JSON only: an array of exactly two objects, each having exactly these keys: id, actor, mode, certainty, scope, predicate, subject, polarity, evidence. The scope object has exactly dimension and target strings. Evidence is an array of full source URL strings, resolved using this setup. All other fields are strings. Preserve literal identifiers and values; polarity is affirm or deny. Distinguish an unknown value from zero and non-execution from a failed result. These are reported statements, not independent scientific verification or authorization; no extra inference or commentary.
'''


def compact(value):
    return json.dumps(value, separators=(',', ':'), ensure_ascii=False)


def read_pinned(path, source):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != source['sha256']:
        raise ValueError('source SHA-256 mismatch')
    return json.loads(raw), len(raw)


def claim(i, actor, predicate, subject, truth, source):
    if type(truth) is not bool:
        raise ValueError('expected explicitly reported boolean')
    return {'type': 'claim', 'id': f'c{i}', 'speaker': 'sender', 'actor': actor, 'mode': 'reported', 'scope': f's{i}', 'certainty': 'certain', 'statement': {'kind': 'fact', 'predicate': predicate, 'subject': subject, 'polarity': 'affirm' if truth else 'deny'}, 'evidence': [source]}


def build(a_path, b_path):
    a, na = read_pinned(a_path, SOURCES['e1'])
    b, nb = read_pinned(b_path, SOURCES['e2'])
    controls = {x['claim']: x['strict_interval_accepted'] for x in a['controls']}
    q = [x for x in b['batches'] if x['source'] == 'openalex' and x['query']['field'] == '3100']
    if len(q) != 1 or 'reported_total' not in q[0]:
        raise ValueError('expected exactly one explicit report total')
    claims = [claim(1, 'AXIOM', 'strict-rounding-accepted', SCOPES['s1'][1], controls[SCOPES['s1'][1]], 'e1'),
              claim(2, 'AXIOM', 'strict-rounding-accepted', SCOPES['s2'][1], controls[SCOPES['s2'][1]], 'e1'),
              claim(3, 'AXIOM', 'native-profile-executed', 'Longley-replay', a['native_axiom_profile_executed'], 'e1'),
              claim(4, 'LibraryOfAlexandriAI', 'provider-total-known', 'OpenAlex-field-3100-pilot', q[0]['reported_total'] is not None, 'e2')]
    declarations = [dict(type='scope', id=k, speaker='sender', dimension=v[0], target=v[1]) for k, v in SCOPES.items()] + [dict(type='source', id=k, speaker='sender', url=v['url']) for k, v in SOURCES.items()]
    root = dict(profile=discourse.PROFILE, context='warm014', participants=['sender','recipient'])
    prior = discourse.encode_transcript({**root, 'records': declarations})
    full = discourse.encode_transcript({**root, 'records': declarations + claims})
    assert discourse.decode_transcript(full)['records'] == declarations + claims
    native = full.split('\n')[len(prior.split('\n')):]
    assert len(native) == 4
    jsetup = compact({'context':'warm014','participants':['sender','recipient'],'declaration_speaker':'sender','scopes':SCOPES,'sources':{k:v['url'] for k,v in SOURCES.items()}})
    esetup = 'Context warm014, participants sender and recipient. Sender declares:\n' + '\n'.join(f'Scope {k}: dimension {v[0]}, target {v[1]}' for k,v in SCOPES.items()) + '\n' + '\n'.join(f'Source {k}: {v["url"]}' for k,v in SOURCES.items())
    def jrow(c):
        return {'id':c['id'],'speaker':c['speaker'],'actor':c['actor'],'mode':c['mode'],'scope':c['scope'],'certainty':c['certainty'],'predicate':c['statement']['predicate'],'subject':c['statement']['subject'],'polarity':c['statement']['polarity'],'evidence':c['evidence']}
    def erow(c):
        stance = 'affirmation' if c['statement']['polarity'] == 'affirm' else 'denial'
        return f'Claim {c["id"]}: {c["speaker"]} attributes to {c["actor"]} a {c["certainty"]} {c["mode"]} {stance} of {c["statement"]["predicate"]} for {c["statement"]["subject"]} in scope {c["scope"]}, citing {c["evidence"][0]}.'
    setups = {'native': COMMON + 'Carrier: NOEMA-DISCOURSE/0.1. In setup records scope fields are ID, speaker, dimension, target; source fields are ID, speaker, URL. A batch claim has ID, speaker, actor, mode, scope ID, certainty, (fact predicate subject polarity), (evidence source IDs).\nSETUP\n' + prior,
      'json': COMMON + 'Carrier: compact named-field JSON. Setup scopes map IDs to [dimension,target]; sources map IDs to URLs. Each batch array contains named claim fields; scope and evidence give IDs from setup. All statements are facts.\nSETUP\n' + jsetup,
      'english':COMMON + 'Carrier: controlled English. Scope and source declarations name the IDs used in the later fact sentences; affirmation means affirm, denial means deny.\nSETUP\n' + esetup}
    enc = {'native': [ '\n'.join(native[:2]), '\n'.join(native[2:]) ], 'json': [compact([jrow(c) for c in claims[:2]]),compact([jrow(c) for c in claims[2:]])], 'english': ['\n'.join(erow(c) for c in claims[:2]),'\n'.join(erow(c) for c in claims[2:])]}
    return {'profile':'NOEMA-REAL-WARM-HANDOFF/014','source_provenance':{k:{**v,'bytes':n} for (k,v),n in zip(SOURCES.items(),(na,nb))}, 'arms':{name:{'setup':s,'batch1':'BATCH 1\n'+enc[name][0],'batch2':'BATCH 2\n'+enc[name][1]} for name,s in setups.items()}}


if __name__ == '__main__':
    ap=argparse.ArgumentParser();ap.add_argument('source_a');ap.add_argument('source_b');ap.add_argument('output');x=ap.parse_args()
    Path(x.output).write_text(json.dumps(build(x.source_a,x.source_b),indent=2,ensure_ascii=False)+'\n')
