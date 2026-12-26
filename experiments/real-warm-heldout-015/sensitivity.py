"""Separate non-executed compact-output sensitivity for exact archived replies."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
from measure import ARMS,PHASES,measure,strict_json,checked_reply,require,proxy_runtime

FIELDS=('id','actor','mode','certainty','scope','predicate','subject','polarity','evidence')


def compact_reply(raw):
    rows=checked_reply(raw)
    normalized=[]
    for r in rows:
        o={k:r[k]for k in FIELDS};o['scope']={k:r['scope'][k]for k in ('dimension','target')};normalized.append(o)
    return json.dumps(normalized,ensure_ascii=False,separators=(',',':'))


def compare(responses,enc=None):
    actual=measure(responses,enc)
    normalized=copy.deepcopy(responses)
    for name in ARMS:
        a=actual['arms'][name]
        require(a['exact_records']==12 and a['quality']['ack_exact'] and all(x['retries']==0 for x in a['phases'].values()),'sensitivity requires exact matched no-retry actual exchanges')
        for phase in PHASES[1:]:normalized[name][phase+'_reply']=compact_reply(responses[name][phase+'_reply'])
    require(normalized['native']==normalized['json']==normalized['english'],'normalized responses not identical')
    counterfactual=measure(normalized,enc)
    result={}
    for name in ARMS:
        a=actual['arms'][name];c=counterfactual['arms'][name]
        components=[x for phase in a['phases'].values() for x in phase['components'] if x['direction']=='sent']
        keys=('bytes','o200k_proxy_tokens')
        sent={k:sum(x[k]for x in components)for k in keys if k in components[0]}
        actual_total=a['full_six_batches'];compact_total=c['full_six_batches']
        result[name]={'actual_sent_only':sent,'actual_full':actual_total,'counterfactual_common_compact_full':compact_total,
                      'actual_reply_format_delta':{k:actual_total[k]-compact_total[k]for k in actual_total},
                      'counterfactual_cumulative_through_batch':c['cumulative_through_batch'],
                      'counterfactual_warm_marginal_batches':c['warm_marginal_batches']}
    return {'profile':'NOEMA-REAL-WARM-HELDOUT-015-COMPACT-SENSITIVITY/0.1','actual_response_archive_sha256':None,
            'arms':result,'limits':'Counterfactual only: replaces the six actual semantic-equivalent reply strings with a common deterministic compact JSON rendering, retains actual setup/ACK/request texts, does not replace or alter observed results, no new agent/model invocation. Actual sender-only figures omit replies and are explicitly not full exchange costs.'}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--responses',required=True);ap.add_argument('--tokenizer');a=ap.parse_args()
    raw=Path(a.responses).read_bytes();enc,blocked=proxy_runtime(a.tokenizer)if a.tokenizer else(None,[])
    r=compare(strict_json(raw),enc);r['actual_response_archive_sha256']=hashlib.sha256(raw).hexdigest()
    if enc:require(not blocked,'tokenizer network attempts');r['tokenizer']={'version':'0.12.0','encoding':'o200k_base','network_attempts':blocked,'byte_roundtrip_exact':True}
    print(json.dumps(r,indent=2,ensure_ascii=False))
