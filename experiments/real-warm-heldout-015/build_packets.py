"""Rebuild preregistered six public-evidence handoff packets from exact source bodies."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).parent
p=HERE.parent/'discourse-01'/'discourse.py'
_spec=importlib.util.spec_from_file_location('_warm015_discourse',p)
discourse=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=discourse;_spec.loader.exec_module(discourse)
TASK_PIN='e0285b805c69caa0495ec99421a5286d0bd7deeadd075ec8fb81cd10c853754e'
PREREG_PIN='d014d71a461d356289db8535005a704f04662fa0c0bb54acb7f9fe851e9df76a'
COMMON='''You are receiving a six-batch evidence handoff. Use only this setup and each later batch text; do not use tools, contact others, or retrieve linked reports. Preserve setup for all six batches. Reply exactly ACK READY now.
All statements are facts; speaker is sender, scope dimension evidence-task, mode reported and certainty certain. These invariant metadata apply in every arm; where omitted, use the stated defaults. Actor, scope target, predicate, subject, polarity and evidence are supplied by the carrier.
For each later BATCH, decode only that batch's two claims, retaining order and original IDs. Reply with raw JSON only: an array of exactly two objects, each having exactly these keys: id, actor, mode, certainty, scope, predicate, subject, polarity, evidence. The scope object has exactly dimension and target strings. Evidence is an array of full source URL strings resolved using setup. All other fields are strings. Preserve literal identifiers and values; polarity affirm or deny. Distinguish invalid claim from invalid certificate, native result from independent enumeration, candidate intake from later replay, and scope coverage from general verification. These are archived reported claims, not fresh execution, independent truth or authority. No extra inference or commentary.
'''


def require(ok,message):
    if not ok:raise ValueError(message)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def compact(value):return json.dumps(value,ensure_ascii=False,separators=(',',':'))


def one(rows,key,value):
    matched=[r for r in rows if r[key]==value];require(len(matched)==1,'expected unique row '+value);return matched[0]


def explicit_bool(value):require(type(value)is bool,'expected boolean');return value


def outcome(value,positive,allowed):require(value in allowed,'unexpected recorded status');return value==positive


def build(paths):
    task_raw=(HERE/'task.json').read_bytes();pre_raw=(HERE/'PREREGISTRATION.md').read_bytes()
    require(sha(task_raw)==TASK_PIN and sha(pre_raw)==PREREG_PIN,'preregistered task mismatch')
    task=json.loads(task_raw);require(len(paths)==len(task['batches'])==6,'exactly six source bodies')
    reports=[]
    for path,b in zip(paths,task['batches']):
        data=Path(path).read_bytes();require(sha(data)==b['sha256'] and len(data)==b['bytes'],'source pin mismatch')
        reports.append(json.loads(data))
    a,b,c,d,e,f=reports
    p3=one(c['rows'],'case','gentoo-minus-chinstrap')
    p4=one(d['actual_rechecks'],'claim_id','published-overlap')
    p5=one(e['rows'],'claim_id','invented-resolvent')
    p6=one(f['rows'],'original_claim_id','nullity-two-refutes-unique')
    assignments=p5['independent_finite_source_satisfying_assignments'];require(type(assignments)is list,'assignment field')
    truths=[(outcome(a['status'],'CERTIFICATE_VALID',('CERTIFICATE_VALID','CERTIFICATE_INVALID')),explicit_bool(a['nonnegativity_established'])),
            (explicit_bool(b['actual_backend_recheck_performed']),explicit_bool(b['historical_raw_trace_reexecution_performed'])),
            (outcome(p3['native_exact_rational_result']['status'],'ACCEPTED',('ACCEPTED','REJECTED')),outcome(c['candidate_intake_calculation'],'PERFORMED',('PERFORMED','NOT_PERFORMED'))),
            (outcome(p4['status'],'ACCEPTED',('ACCEPTED','REJECTED')),explicit_bool(d['raw_table_available_or_rechecked'])),
            (explicit_bool(p5['literal_noema_report']['unsatisfiability_established']),bool(assignments)),
            (outcome(p6['original_claim_status'],'ACCEPTED',('ACCEPTED','REJECTED')),explicit_bool(p6['complete_family_established']))]
    scopes={f's{i}':b['scope'] for i,b in enumerate(task['batches'],1)}
    sources={f'e{i}':b['source'] for i,b in enumerate(task['batches'],1)}
    cs=[]
    for i,batch in enumerate(task['batches']):
        cs.append([{'id':f'c{2*i+j+1}','actor':batch['actor'],'mode':'reported','certainty':'certain','scope':f's{i+1}','predicate':predicate,'subject':subject,'polarity':'affirm' if truths[i][j] else 'deny','evidence':[f'e{i+1}']} for j,(predicate,subject) in enumerate(batch['facts'])])
    prior_records=[dict(type='scope',id=k,speaker='sender',dimension='evidence-task',target=v) for k,v in scopes.items()]+[dict(type='source',id=k,speaker='sender',url=v) for k,v in sources.items()]
    def native_record(c):
        return {'type':'claim','id':c['id'],'speaker':'sender','actor':c['actor'],'mode':c['mode'],'scope':c['scope'],'certainty':c['certainty'],'statement':{'kind':'fact','predicate':c['predicate'],'subject':c['subject'],'polarity':c['polarity']},'evidence':c['evidence']}
    root=dict(profile=discourse.PROFILE,context='warm015',participants=['sender','recipient'])
    prior=discourse.encode_transcript({**root,'records':prior_records})
    full=discourse.encode_transcript({**root,'records':prior_records+[native_record(c) for batch in cs for c in batch]})
    require(discourse.encode_transcript(discourse.decode_transcript(full))==full,'native exact roundtrip')
    native=full.splitlines()[len(prior.splitlines()):];require(len(native)==12,'native claim count')
    jsetup=compact({'context':'warm015','participants':['sender','recipient'],'scopes':scopes,'sources':sources})
    esetup='\n'.join(['Context warm015; participants sender and recipient.',*[f'Scope {k}: {v}' for k,v in scopes.items()],*[f'Source {k}: {v}' for k,v in sources.items()]])
    setups={'native':COMMON+'Carrier: NOEMA-DISCOURSE/0.1. Setup scope fields are ID, speaker, dimension, target; source fields are ID, speaker, URL. Each claim has ID, speaker, actor, mode, scope ID, certainty, (fact predicate subject polarity), (evidence source IDs).\nSETUP\n'+prior,
            'json':COMMON+"Carrier: concise named-field JSON. Setup scopes map IDs to targets and sources map IDs to URLs. Each batch object's actor, scope, evidence and optional subject apply to both claims. If no shared subject, each claim supplies subject. Shared metadata use setup defaults.\nSETUP\n"+jsetup,
            'english':COMMON+"Carrier: concise controlled English. Each batch opens with actor, scope and source alias, shared by both claims. If 'For SUBJECT:' appears, both claims share that subject; otherwise each clause specifies 'for SUBJECT'. Affirms means affirm; denies means deny.\nSETUP\n"+esetup}
    arms={}
    for name,setup in setups.items():
        arm={'setup':setup}
        for i,batch in enumerate(cs):
            shared=batch[0]['subject']==batch[1]['subject']
            if name=='native':payload='\n'.join(native[2*i:2*i+2])
            elif name=='json':
                env={k:batch[0][k]for k in ('actor','scope','evidence')}
                if shared:env['subject']=batch[0]['subject']
                rows=[]
                for c in batch:
                    r={k:c[k]for k in ('id','predicate')}
                    if not shared:r['subject']=c['subject']
                    r['polarity']=c['polarity'];rows.append(r)
                env['claims']=rows;payload=compact(env)
            else:
                payload=f"{batch[0]['actor']} at {batch[0]['scope']} cites {batch[0]['evidence'][0]}.\n"
                if shared:payload+=f"For {batch[0]['subject']}: "
                payload+='; '.join(f"{c['id']} {'affirms' if c['polarity']=='affirm'else'denies'} {c['predicate']}"+(''if shared else ' for '+c['subject']) for c in batch)+'.'
            arm[f'batch{i+1}']=f'BATCH {i+1}\n'+payload
        arms[name]=arm
    return {'profile':'NOEMA-REAL-WARM-HELDOUT/015','preregistration_sha256':PREREG_PIN,'task_sha256':TASK_PIN,'oracle_sha256':task['oracle_sha256'],'source_provenance':{f'e{i}':{'url':b['source'],'sha256':b['sha256'],'bytes':b['bytes']}for i,b in enumerate(task['batches'],1)},'arms':arms}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('sources',nargs=6);ap.add_argument('output');a=ap.parse_args()
    Path(a.output).write_text(json.dumps(build(a.sources),indent=2,ensure_ascii=False)+'\n')
