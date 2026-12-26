"""Verify equivalent exact carriers and count actual captured visible exchanges.
No external model calls. Token counts are optional pinned offline proxies.
"""
import argparse
import hashlib
import importlib.metadata as md
import json
from pathlib import Path
import re
import sys
import os
from build_packets import discourse

HERE=Path(__file__).parent
PIN='64257f16295fc2d5b813a092c267470d92639ffb8488483b218ff27dc8e41833'
ARMS=('native','json','english')
ACK='ACK READY'
FIELDS={'id','actor','mode','certainty','scope','predicate','subject','polarity','evidence'}


def require(ok,message):
    if not ok: raise ValueError(message)


def strict_json(raw):
    def unique(pairs):
        d={}
        for k,v in pairs:
            require(k not in d,'duplicate JSON key')
            d[k]=v
        return d
    def no_constant(_):raise ValueError('invalid JSON constant')
    return json.loads(raw,object_pairs_hook=unique,parse_constant=no_constant)


def split_setup(arm):
    return arm['setup'].split('\nSETUP\n',1)[1]


def split_batches(arm):
    return [arm[f'batch{i}'].split(f'BATCH {i}\n',1)[1] for i in (1,2)]


def claim_projection(c,scopes,sources):
    return {'id':c['id'],'actor':c['actor'],'mode':c['mode'],'certainty':c['certainty'],
            'scope':{'dimension':scopes[c['scope']][0],'target':scopes[c['scope']][1]},
            'predicate':c['predicate'],'subject':c['subject'],'polarity':c['polarity'],
            'evidence':[sources[x] for x in c['evidence']]}


def carrier_projection(p):
    arms=p['arms'];result={};contexts={}
    for name in ARMS:
        ar=arms[name];setup=split_setup(ar);batches=split_batches(ar)
        if name=='native':
            root=discourse.decode_transcript(setup+'\n'+'\n'.join(batches))
            scopes={x['id']:[x['dimension'],x['target']] for x in root['records'] if x['type']=='scope'}
            sources={x['id']:x['url'] for x in root['records'] if x['type']=='source'}
            require(all(x['speaker']=='sender' for x in root['records']), 'native wrong speaker')
            context=(root['context'],root['participants'],scopes,sources)
            claims=[{**x,**{k:x['statement'][k] for k in ('predicate','subject','polarity')}} for x in root['records'] if x['type']=='claim']
            require(len(claims)==4,'native claim count')
        elif name=='json':
            root=strict_json(setup);scopes=root['scopes'];sources=root['sources']
            require(root['declaration_speaker']=='sender','JSON declaration speaker')
            context=(root['context'],root['participants'],scopes,sources)
            claims=[q for b in batches for q in strict_json(b)]
            require(all(q['speaker']=='sender' for q in claims) and len(claims)==4,'JSON speaker/count')
        else:
            lines=setup.splitlines()
            require(lines[0]=='Context warm014, participants sender and recipient. Sender declares:','English context')
            scopes={};sources={}
            for line in lines[1:]:
                s=re.fullmatch(r'Scope (\S+): dimension (\S+), target (\S+)',line)
                e=re.fullmatch(r'Source (\S+): (\S+)',line)
                require(bool(s)^bool(e),'English declarations')
                if s:scopes[s[1]]=[s[2],s[3]]
                else:sources[e[1]]=e[2]
            context=('warm014',['sender','recipient'],scopes,sources)
            claims=[]
            for b in batches:
                for line in b.splitlines():
                    m=re.fullmatch(r'Claim (\S+): sender attributes to (\S+) a (\S+) (\S+) (affirmation|denial) of (\S+) for (\S+) in scope (\S+), citing (\S+)\.',line)
                    require(m is not None,'English fact shape')
                    claims.append(dict(id=m[1],actor=m[2],certainty=m[3],mode=m[4],polarity={'affirmation':'affirm','denial':'deny'}[m[5]],predicate=m[6],subject=m[7],scope=m[8],evidence=[m[9]]))
            require(len(claims)==4,'English claim count')
        contexts[name]=context
        result[name]=[claim_projection(x,scopes,sources) for x in claims]
    require(contexts['native']==contexts['json']==contexts['english'],'context mismatch')
    require(result['native']==result['json']==result['english'],'carrier semantic projection mismatch')
    return result['native']


def checked_reply(raw):
    q=strict_json(raw)
    require(type(q)is list and len(q)==2,'reply must contain two records')
    for c in q:
        require(type(c)is dict and set(c)==FIELDS,'reply fields mismatch')
        require(all(type(c[k])is str for k in FIELDS-{'scope','evidence'}),'non-string scalar')
        require(type(c['scope'])is dict and set(c['scope'])=={'dimension','target'} and all(type(v)is str for v in c['scope'].values()),'scope shape')
        require(type(c['evidence'])is list and c['evidence'] and all(type(v)is str for v in c['evidence']),'evidence shape')
    require(len({c['id'] for c in q})==2,'duplicate ID')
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
    vocab=next(a for a in files if a['name']=='o200k_base.tiktoken')
    require(vocab['sha256']=='446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d','tokenizer vocab pin')
    require(next(a for a in files if a['name'].startswith('tiktoken-'))['sha256']=='edde1ec917dfd21c1f2f8046b86348b0f54a2c0547f68149d8600859598769ad','wheel pin')
    enc=tiktoken.get_encoding('o200k_base')
    return enc,blocked


def measure(responses,enc=None):
    raw=(HERE/'messages.json').read_bytes();require(hashlib.sha256(raw).hexdigest()==PIN,'message freeze mismatch')
    p=strict_json(raw);wanted=carrier_projection(p);out={}
    require(set(responses)==set(ARMS),'response arms')
    def count(s):
        require(type(s)is str,'missing exact visible message')
        b=s.encode('utf-8');v={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
        if enc:
            t=enc.encode_ordinary(s);require(enc.decode_bytes(t)==b,'tokenizer roundtrip')
            v['o200k_proxy_tokens']=len(t)
        return v
    def total(l):
        return {key:sum(x[key] for x in l) for key in ('bytes','o200k_proxy_tokens') if key in l[0]}
    for n in ARMS:
        src=p['arms'][n];r=responses[n];meas={};raws={};quality={};actual=[];tokens=[]
        require(set(r)<= {'setup_ack','batch1_reply','batch2_reply','retries'},'unknown response data')
        retrydict=r.get('retries',{})
        require(set(retrydict)<= {'setup','batch1','batch2'},'unknown retry phase')
        for phase in ('setup','batch1','batch2'):
            response_key={'setup':'setup_ack','batch1':'batch1_reply','batch2':'batch2_reply'}[phase]
            sequence=[('sent',src[phase]),('received',r[response_key])]
            retry=retrydict.get(phase,[])
            require(type(retry)is list and len(retry)<=1,'at most one retry')
            for item in retry:
                require(set(item)=={'prompt','reply'},'retry fields');sequence.extend([('sent',item['prompt']),('received',item['reply'])])
            components=[{'direction':d,**count(t)} for d,t in sequence];meas[phase]={'components':components,'total':total(components),'retries':len(retry)}
            final=sequence[-1][1]
            if phase=='setup':quality['ack_exact']=final==ACK
            else:
                i=int(phase[-1]);gold=wanted[(i-1)*2:i*2]
                try:
                    obj=checked_reply(final);quality[phase]={'valid_shape':True,'exact_sender_projection':obj==gold,'exact_records':sum(x==y for x,y in zip(obj,gold))};actual.extend(obj)
                except ValueError as ex:quality[phase]={'valid_shape':False,'exact_sender_projection':False,'exact_records':0,'reason':str(ex)}
        out[n]={'phases':meas,'cold_first_batch':total([meas['setup']['total'],meas['batch1']['total']]),'warm_second_batch':meas['batch2']['total'],'full_two_batches':total([v['total'] for v in meas.values()]),'quality':quality,'fallback_used':False,'decoded_records':actual}
    return {'profile':'NOEMA-REAL-WARM-HANDOFF/014','packet_sha256':PIN,'carrier_projections_exact':True,'source_acquisition_shared_once_bytes':sum(x['bytes'] for x in p['source_provenance'].values()),'arms':out,'limits':'Visible exact application messages, excludes platform routing/hidden context, SDK framing, actual prefix caching, model/provider billing. Each phase one actual turn; warm means reuse of explicit recipient context from previous phase, not verified provider cache. Offline proxy separately tokenizes each message, not actual runtime tokens. Source acquisition shared once is separate from carrier exchanges. Scope is one bounded public-source task, not statistical independence or general superiority.'}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--responses');ap.add_argument('--tokenizer');ap.add_argument('--check-packets',action='store_true');args=ap.parse_args()
    if args.check_packets:print(json.dumps(carrier_projection(strict_json((HERE/'messages.json').read_bytes())),indent=2));sys.exit(0)
    enc,blocked=proxy_runtime(args.tokenizer) if args.tokenizer else (None,[])
    r=measure(strict_json(Path(args.responses).read_bytes()),enc)
    if enc:
        require(not blocked,'tokenizer network attempts');r['tokenizer']={'version':'0.12.0','encoding':'o200k_base','network_attempts':blocked,'byte_roundtrip_exact':True}
    print(json.dumps(r,indent=2,ensure_ascii=False))
