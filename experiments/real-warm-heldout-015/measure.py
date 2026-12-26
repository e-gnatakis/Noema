"""Offline replay of exact visible six-batch actual handoff records."""
import argparse
import hashlib
import importlib.metadata as md
import json
from pathlib import Path
import os
import re
import sys
from build_packets import discourse

HERE=Path(__file__).parent
PIN='ede622d9730aae4264340944d8bbcff7c87f4cd2e7b8c2d9259e6ad7cfc4ebe6'
ARMS=('native','json','english')
PHASES=('setup',*(f'batch{i}' for i in range(1,7)))
FIELDS={'id','actor','mode','certainty','scope','predicate','subject','polarity','evidence'}


def require(ok,message):
    if not ok:raise ValueError(message)


def strict_json(raw):
    def unique(pairs):
        d={}
        for k,v in pairs:require(k not in d,'duplicate JSON key');d[k]=v
        return d
    def no_constant(_):raise ValueError('invalid JSON constant')
    return json.loads(raw,object_pairs_hook=unique,parse_constant=no_constant)


def closed(o,keys):require(type(o)is dict and set(o)==set(keys),'closed fields mismatch')


def context_and_rows(p,name):
    a=p['arms'][name];closed(a,PHASES)
    setup=a['setup'].split('\nSETUP\n',1)[1]
    batches=[]
    for i in range(1,7):
        label=f'BATCH {i}\n';b=a[f'batch{i}'];require(b.startswith(label),'batch label');batches.append(b[len(label):])
    if name=='native':
        w=setup+'\n'+'\n'.join(batches);r=discourse.decode_transcript(w)
        require(discourse.encode_transcript(r)==w,'native exact wire roundtrip')
        scopes={o['id']:o['target']for o in r['records']if o['type']=='scope' and o['dimension']=='evidence-task'}
        sources={o['id']:o['url']for o in r['records']if o['type']=='source'}
        require(all(o['speaker']=='sender' for o in r['records']),'native speaker')
        context=(r['context'],r['participants'],scopes,sources)
        rr=[o for o in r['records']if o['type']=='claim'];require(len(r['records'])==24 and len(rr)==12,'native record count')
        claims=[]
        for c in rr:
            require(c['statement']['kind']=='fact' and c['mode']=='reported' and c['certainty']=='certain','native invariants')
            claims.append({k:c[k]for k in ('id','actor','mode','certainty','scope','evidence')}|{k:c['statement'][k] for k in ('predicate','subject','polarity')})
    elif name=='json':
        o=strict_json(setup);closed(o,('context','participants','scopes','sources'))
        scopes=o['scopes'];sources=o['sources'];context=(o['context'],o['participants'],scopes,sources);claims=[]
        for b in batches:
            q=strict_json(b);shared='subject'in q;closed(q,('actor','scope','evidence','claims')+('subject',)if shared else ('actor','scope','evidence','claims'))
            require(type(q['claims'])is list and len(q['claims'])==2,'JSON claim count')
            for x in q['claims']:
                closed(x,('id','predicate','polarity')if shared else ('id','predicate','subject','polarity'))
                claims.append(dict(id=x['id'],actor=q['actor'],mode='reported',certainty='certain',scope=q['scope'],predicate=x['predicate'],subject=q['subject']if shared else x['subject'],polarity=x['polarity'],evidence=q['evidence']))
    else:
        ls=setup.splitlines();require(ls[0]=='Context warm015; participants sender and recipient.','English context')
        scopes={};sources={}
        for l in ls[1:]:
            s=re.fullmatch(r'Scope (\w+): (\S+)',l);e=re.fullmatch(r'Source (\w+): (https://\S+)',l)
            require(bool(s)^bool(e),'English declaration')
            if s:require(s[1]not in scopes,'duplicate scope');scopes[s[1]]=s[2]
            else:require(e[1]not in sources,'duplicate source');sources[e[1]]=e[2]
        context=('warm015',['sender','recipient'],scopes,sources);claims=[]
        for b in batches:
            ls=b.splitlines();require(len(ls)==2,'English batch lines');m=re.fullmatch(r'(\w+) at (\w+) cites (\w+)\.',ls[0]);require(m is not None,'English batch header');l=ls[1];require(l.endswith('.'),'English terminal punctuation');l=l[:-1]
            sm=re.fullmatch(r'For (\S+): (.+)',l);subject=sm[1]if sm else None;l=sm[2]if sm else l
            parts=l.split('; ');require(len(parts)==2,'English claim count')
            for s in parts:
                x=re.fullmatch(r'(\w+) (affirms|denies) (\S+)'if subject else r'(\w+) (affirms|denies) (\S+) for (\S+)',s);require(x is not None,'English fact')
                claims.append(dict(id=x[1],actor=m[1],mode='reported',certainty='certain',scope=m[2],predicate=x[3],subject=subject if subject else x[4],polarity={'affirms':'affirm','denies':'deny'}[x[2]],evidence=[m[3]]))
    require(len(scopes)==len(sources)==6 and len(claims)==12,'scope/source/claim count')
    require([c['id']for c in claims]==[f'c{i}'for i in range(1,13)],'claim IDs/order')
    result=[]
    for c in claims:
        result.append(dict(id=c['id'],actor=c['actor'],mode=c['mode'],certainty=c['certainty'],scope={'dimension':'evidence-task','target':scopes[c['scope']]},predicate=c['predicate'],subject=c['subject'],polarity=c['polarity'],evidence=[sources[k]for k in c['evidence']]))
    return context,result


def carrier_projection(p):
    values=[context_and_rows(p,n)for n in ARMS]
    require(values[0]==values[1]==values[2],'carrier semantic/context mismatch')
    return values[0][1]


def checked_reply(raw):
    q=strict_json(raw);require(type(q)is list and len(q)==2,'exact two records')
    for c in q:
        closed(c,FIELDS)
        require(all(type(c[k])is str for k in FIELDS-{'scope','evidence'}),'non-string scalar')
        closed(c['scope'],('dimension','target'));require(all(type(v)is str for v in c['scope'].values()),'scope shape')
        require(type(c['evidence'])is list and c['evidence'] and all(type(v)is str for v in c['evidence']),'evidence shape')
    require(len({c['id']for c in q})==2,'duplicate ID')
    return q


def proxy_runtime(path):
    blocked=[]
    def guard(event,args):
        if event in ('socket.connect','socket.connect_ex','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyname_ex','socket.gethostbyaddr','socket.sendto','socket.sendmsg'):
            blocked.append(event);raise RuntimeError('network prohibited during tokenizer proxy')
    sys.addaudithook(guard)
    p=Path(path).resolve();sys.path.insert(0,str(p/'site'));os.environ['TIKTOKEN_CACHE_DIR']=str(p/'cache')
    import tiktoken
    require(Path(tiktoken.__file__).resolve().is_relative_to(p/'site'),'wrong tokenizer location')
    require(md.version('tiktoken')=='0.12.0','tokenizer version')
    files=json.loads((p/'verified-artifacts.json').read_text())
    for a in files:
        f=p/'cache'/hashlib.sha1(a['url'].encode()).hexdigest() if a['name']=='o200k_base.tiktoken' else p/'wheels'/a['name']
        raw=f.read_bytes();require(hashlib.sha256(raw).hexdigest()==a['sha256'] and len(raw)==a['bytes'],'tokenizer artifact mismatch')
    require(next(a for a in files if a['name']=='o200k_base.tiktoken')['sha256']=='446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d','tokenizer vocab pin')
    require(next(a for a in files if a['name'].startswith('tiktoken-'))['sha256']=='edde1ec917dfd21c1f2f8046b86348b0f54a2c0547f68149d8600859598769ad','wheel pin')
    return tiktoken.get_encoding('o200k_base'),blocked


def measure(responses,enc=None):
    raw=(HERE/'messages.json').read_bytes();require(hashlib.sha256(raw).hexdigest()==PIN,'message freeze mismatch')
    p=strict_json(raw);wanted=carrier_projection(p);out={};require(set(responses)==set(ARMS),'response arms')
    def count(s):
        require(type(s)is str,'missing exact visible message');b=s.encode('utf-8');v={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
        if enc:
            t=enc.encode_ordinary(s);require(enc.decode_bytes(t)==b,'tokenizer roundtrip');v['o200k_proxy_tokens']=len(t)
        return v
    def total(l):return {key:sum(x[key]for x in l)for key in ('bytes','o200k_proxy_tokens')if key in l[0]}
    for n in ARMS:
        src=p['arms'][n];r=responses[n];meas={};quality={};decoded=[];cumulative={}
        response_keys={'setup':'setup_ack',**{f'batch{i}':f'batch{i}_reply'for i in range(1,7)}}
        require(set(r)<=set(response_keys.values())|{'retries'},'unknown response data');retrydict=r.get('retries',{})
        require(set(retrydict)<=set(PHASES),'unknown retry phase')
        for phase in PHASES:
            sequence=[('sent',src[phase]),('received',r[response_keys[phase]])]
            retry=retrydict.get(phase,[]);require(type(retry)is list and len(retry)<=1,'at most one retry')
            for x in retry:closed(x,('prompt','reply'));sequence.extend([('sent',x['prompt']),('received',x['reply'])])
            components=[{'direction':d,**count(t)}for d,t in sequence];meas[phase]={'components':components,'total':total(components),'retries':len(retry)}
            final=sequence[-1][1]
            if phase=='setup':quality['ack_exact']=final=='ACK READY'
            else:
                i=int(phase[-1]);gold=wanted[(i-1)*2:i*2]
                try:
                    obj=checked_reply(final);quality[phase]={'valid_shape':True,'exact_sender_projection':obj==gold,'exact_records':sum(x==y for x,y in zip(obj,gold))};decoded.extend(obj)
                except ValueError as ex:quality[phase]={'valid_shape':False,'exact_sender_projection':False,'exact_records':0,'reason':str(ex)}
                cumulative[phase]=total([v['total']for v in meas.values()])
        out[n]={'phases':meas,'cold_first_batch':cumulative['batch1'],'warm_marginal_batches':{k:meas[k]['total']for k in PHASES[2:]},'cumulative_through_batch':cumulative,'full_six_batches':cumulative['batch6'],'quality':quality,'exact_records':sum(quality[k]['exact_records']for k in PHASES[1:]),'fallback_used':False,'decoded_records':decoded}
    return {'profile':'NOEMA-REAL-WARM-HELDOUT/015','packet_sha256':PIN,'carrier_projections_exact':True,'source_acquisition_shared_once_bytes':sum(x['bytes']for x in p['source_provenance'].values()),'arms':out,'limits':'Visible exact application messages, excludes platform routing/hidden context, SDK framing, actual prefix caching, model/provider billing. Each phase one actual turn; warm means reuse of explicit recipient context from previous phase, not verified provider cache. Offline proxy separately tokenizes each message, not actual runtime tokens. Source acquisition shared once is separate from carrier exchanges. Scope is six distinct archived public-evidence tasks, three internal branches, not statistical independence or general superiority.'}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--responses');ap.add_argument('--tokenizer');ap.add_argument('--check-packets',action='store_true');args=ap.parse_args()
    if args.check_packets:print(json.dumps(carrier_projection(strict_json((HERE/'messages.json').read_bytes())),indent=2));sys.exit(0)
    enc,blocked=proxy_runtime(args.tokenizer) if args.tokenizer else (None,[])
    r=measure(strict_json(Path(args.responses).read_bytes()),enc)
    if enc:require(not blocked,'tokenizer network attempts');r['tokenizer']={'version':'0.12.0','encoding':'o200k_base','network_attempts':blocked,'byte_roundtrip_exact':True}
    print(json.dumps(r,indent=2,ensure_ascii=False))
