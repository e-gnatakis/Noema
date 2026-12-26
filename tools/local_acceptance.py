"""One offline local acceptance gate for the implemented experimental NOEMA pipeline."""
import argparse
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PLAN_SHA='b086c0469a09e36dc5e02de6313e7a0897073604857f8bc2d1da29daefa80334'
PROFILE='NOEMA-LOCAL-ACCEPTANCE/0.1'
STAGES=('fixture-integrity','runtime','fixture-assembly','python-node-native','public-cnf-report-pipeline','guard-policy-pipeline')
class GateError(ValueError):pass
def ensure(ok,label):
    if not ok:raise GateError(label)
def sha(x):
    return hashlib.sha256(x.encode('utf-8')if type(x)is str else x).hexdigest()
def load_bytes(path,limit=4*1024*1024):
    with open(path,'rb')as f:b=f.read(limit+1)
    ensure(len(b)<=limit,'fixture limit');return b
def fixture_set(root):
    raw=load_bytes(root/'tools/local-acceptance-plan.json')
    ensure(sha(raw)==PLAN_SHA,'acceptance plan hash mismatch')
    p=json.loads(raw);fixtures={}
    for e in p['files']:
        b=load_bytes(root/e['path']);ensure(sha(b)==e['sha256'],'frozen fixture hash mismatch: '+e['path']);fixtures[e['path']]=json.loads(b)
    return p,fixtures
def pick(f,name):
    xs=[c for c in f['cases']if c['name']==name];ensure(len(xs)==1,'fixture case identity');return xs[0]
def module(root,name,path):
    spec=importlib.util.spec_from_file_location(name,root/path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def codecs(root):
    stems=['discourse','quantity','event','stance','causal']
    py=[module(root,'_local_accept_native'+str(i),f'experiments/discourse-0{i}/{stem}'+('_discourse.py'if i>1 else '.py'))for i,stem in enumerate(stems,1)]
    contract=module(root,'_local_accept_report','experiments/cnf-report-contract-01/report_contract.py')
    parallel=module(root,'_local_accept_parallel','experiments/parallel-append-01/parallel_append.py')
    guard=module(root,'guard','experiments/dependency-guard-01/guard.py')
    projection=module(root,'_local_accept_projection','experiments/dependency-guard-01/guard_projection.py')
    return py,contract,parallel,guard,projection
def rejected(fn):
    try:fn()
    except ValueError:return True
    return False
def branch_error(parallel,prior,packets):
    try:parallel.merge(prior,packets)
    except parallel.BranchError as exc:return exc.code
    return None

def assemble(p,fs,contract):
    items=[];c0=pick(fs[p['native_profiles'][0]['vectors']],p['native_profiles'][0]['case'])
    legacy=c0['transcript'];original=c0['transcript'].splitlines()[0].split()[1]
    for e in p['native_profiles']:
        c=pick(fs[e['vectors']],e['case']);ensure(c['valid']is True and sha(c['transcript'])==e['wire_sha256'],'native fixture identity')
        ref=pick(fs[e['reference']],e['case'])if 'reference'in e else c
        ensure(ref['valid']is True,'valid reference required')
        items.append({'profile':e['profile'],'wire':c['transcript'],'legacyUpgraded':legacy.replace(original,e['profile'],1),'normalized':ref['normalized'],'state':ref['state']})
    rf=p['report_flow'];source=fs[rf['fixture']];b=source['base'];prior=b['prior'];append=contract.row.expand(prior,b['schema'],b['wire'])
    ensure(sha(prior)==rf['prior_sha256'] and sha(append)==rf['expanded_append_sha256']and sha(prior+'\n'+append)==rf['expanded_native_sha256']and sha(b['wire'])==rf['original_row_sha256'],'source row reference hashes')
    lines=append.split('\n');ensure(len(lines)==51,'source row append claim count')
    report_branches=[]
    for i,x in enumerate(rf['branches']):
        a='\n'.join(lines[i*17:(i+1)*17]);ensure(sha(a)==x['append_sha256']and x['claim_count']==17,'source branch hash')
        report_branches.append({'id':x['id'],'speaker':x['speaker'],'append':a})
    gf=p['guard_flow'];g=pick(fs[gf['fixture']],gf['case']);gl=g['transcript'].split('\n');gprior='\n'.join(gl[:-2])
    ensure(g['valid']is True and sha(gprior)==gf['prior_sha256']and sha(g['transcript'])==gf['original_wire_sha256'],'guard reference hashes')
    gbranches=[]
    for x,a in zip(gf['branches'],gl[-2:]):
        ensure(sha(a)==x['append_sha256'],'guard split hash');gbranches.append({'id':x['id'],'speaker':x['speaker'],'append':a})
    req={'profiles':[{k:x[k]for k in ('profile','wire','legacyUpgraded')}for x in items],'report':{'prior':prior,'branches':report_branches},'guard':{'prior':gprior,'branches':gbranches}}
    return req,items,source,g,legacy

def node_peer(root,node,req):
    raw=json.dumps(req,ensure_ascii=False,separators=(',',':')).encode()
    q=subprocess.run([node,str(root/'tools/local_acceptance_node.mjs')],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
    ensure(q.returncode==0,'independent Node peer failed');ensure(len(q.stdout)<=4*1024*1024,'Node output limit')
    return json.loads(q.stdout)

def native_checks(py,contract,items,legacy,peer):
    ensure(len(peer['native'])==5,'Node native case count')
    for i,(codec,x,n)in enumerate(zip(py,items,peer['native'])):
        raw=x['wire'];d=codec.decode_transcript(raw);state=codec.inspect_transcript(raw)
        ensure(contract.equal(d,x['normalized'])and contract.equal(state,x['state']),'Python reference mismatch '+x['profile'])
        ensure(contract.equal(d,n['normalized'])and contract.equal(state,n['state']),'Node reference mismatch '+x['profile'])
        ensure(codec.encode_transcript(d)==raw,'Python native roundtrip '+x['profile'])
        if i:
            ensure(n['encoded']==raw,'Node native roundtrip '+x['profile'])
            ensure(codec.project_legacy(x['legacyUpgraded'])==legacy and n['legacy']==legacy,'legacy projection '+x['profile'])
            ensure(rejected(lambda:codec.project_legacy(raw))and n['richLegacyRejected']is True,'rich downprojection refused '+x['profile'])
        else:ensure(n['encoded']is None and n['legacy']is None,'Node .1 decode only')
    ensure(rejected(lambda:py[0].decode_transcript(items[1]['legacyUpgraded']))and peer['futureRejected']is True,'unknown future profile refused')
    return {'native_profiles':5,'python_exact_roundtrips':5,'node_exact_roundtrips':4,'node_exact_decode_states':5,'legacy_projection_roundtrips':4,'rich_downprojection_rejections':4,'future_rejection':True}

def merge_both(contract,parallel,s,peer):
    prior=s['prior'];packets=[parallel.prepare(prior,x['id'],x['speaker'],x['append'])for x in s['branches']]
    ensure(packets==peer['packets'],'parallel packet byte parity')
    m=parallel.merge(prior,packets);reverse=parallel.merge(prior,list(reversed(packets)))
    ensure(contract.equal(m,peer['merged'])and contract.equal(reverse,peer['reverse']),'parallel complete merged state parity')
    ensure(branch_error(parallel,prior,[packets[0],packets[0]])=='BRANCH_DUPLICATE'and peer['duplicateCode']=='BRANCH_DUPLICATE','duplicate branch rejected both runtimes')
    ensure(m['authorization_established']is False and reverse['authorization_established']is False,'parallel no authorization')
    return m,reverse

def report_checks(p,contract,parallel,req,source,peer):
    s=req['report'];b=source['base'];m,reverse=merge_both(contract,parallel,s,peer['report']);prior=s['prior']
    full=prior+'\n'+'\n'.join(x['append']for x in s['branches']);rev=prior+'\n'+'\n'.join(x['append']for x in reversed(s['branches']))
    ensure(m['merged_wire']==full and reverse['merged_wire']==rev and full!=rev and sha(full)==p['report_flow']['expanded_native_sha256'],'parallel caller order exact reference')
    append=full[len(prior)+1:];wire=contract.row.pack(prior,b['schema'],append)
    ensure(wire==b['wire']and contract.row.expand(prior,b['schema'],wire)==append,'row exact original repack')
    manifest=b['manifest'].encode('utf-8');native=contract.validate_native(manifest,prior,b['schema'],wire);named=contract.validate_bound_json(manifest,b['bound_json'].encode())
    ensure(contract.equal(native,named)and contract.equal(native,b['normalized_bound']),'same exact typed bound result')
    raw_reports={k:v.encode('utf-8')for k,v in b['raw_reports'].items()};match=contract.compare_reports(manifest,native,raw_reports)
    expected=pick(source,'exact_native')['comparison'];ensure(contract.equal(match,expected)and match['overall']=='MATCH','provided recorded report comparison')
    reversed_append=rev[len(prior)+1:];reversed_row=contract.row.pack(prior,b['schema'],reversed_append)
    ensure(reversed_row!=wire and contract.row.expand(prior,b['schema'],reversed_row)==reversed_append,'valid reverse row preserves actual order')
    ensure(rejected(lambda:contract.validate_native(manifest,prior,b['schema'],reversed_row)),'bound case order rejects valid reversed carrier')
    false=pick(source,'false_count');edited=json.loads(b['reports'])
    edit=false['edits'][0];ensure(len(false['edits'])==1 and edit['input']=='reports'and edit['op']=='set'and edit['path']==[0,'literal_operations'],'frozen false count mutation')
    edited[0]['literal_operations']=edit['value'];encoded=json.dumps(edited,separators=(',',':')).encode()
    coherent=contract.validate_reports(manifest,encoded)
    ensure(contract.equal(coherent,false['expected'])and contract.equal(contract.compare_reports(manifest,coherent,raw_reports),false['comparison']),'coherent false metadata separate mismatch')
    del edited[0]['claim_id'];ensure(rejected(lambda:contract.validate_reports(manifest,json.dumps(edited).encode())),'explicit claim identity required')
    wrong=dict(raw_reports);wrong[next(iter(wrong))]=b'wrong pin'
    ensure(contract.compare_reports(manifest,native,wrong)['overall']=='UNAVAILABLE','wrong raw report pin unavailable')
    return {'source_reports':3,'appended_claims':51,'parallel_branches':3,'python_node_merge_exact':True,'duplicate_branch_rejected_both':True,'merged_sha256':sha(full),'row_sha256':sha(wire),'bound_attribution':native['attribution'],'recorded_report_comparison':'MATCH','coherent_false_count':'MISMATCH','reverse_carrier_valid_contract_rejected':True,'missing_identity_rejected':True,'wrong_raw_pin':'UNAVAILABLE','authorization_established':False}

def guard_checks(contract,parallel,guard,projection,req,fixture,peer):
    s=req['guard'];m,_=merge_both(contract,parallel,s,peer['guard'])
    raw=m['merged_wire'];ensure(raw==fixture['transcript'],'guard merged exact frozen transcript')
    report=guard.evaluate(raw);wire_sha=sha(raw)
    expected_report={'profile':'NOEMA-DEPENDENCY-GUARD/0.1','discourse_profile':'NOEMA-DISCOURSE/0.4','context':'fictional','canonical_wire_sha256':wire_sha,**fixture['expect']}
    ensure(contract.equal(report,expected_report),'complete frozen guard result')
    ensure(report['raw_dependency_states']['d1']=='met'and report['decisions']['d1']['guarded_state']=='blocked_live_conflict'and report['authorization_established']is False,'guard raw vs policy exact')
    label='NOEMA-DEPENDENCY-GUARD-DECISIONS/0.1'
    expected_wire=json.dumps([label,wire_sha,['d1']],ensure_ascii=True,separators=(',',':'))
    wire=projection.project(raw);ensure(wire==expected_wire,'complete compact decision bytes');replayed=projection.replay(raw,wire)
    expected={'profile':label,'canonical_wire_sha256':wire_sha,'guarded_states':{'d1':'blocked_live_conflict'},'policy_satisfied':{'d1':False},'authorization_established':False}
    ensure(contract.equal(replayed,expected),'complete compact replay policy')
    wrong=json.dumps([label,wire_sha,[]],ensure_ascii=True,separators=(',',':'))
    applied=projection.apply(wire_sha,report['raw_dependency_states'],wrong)
    expected_omission={'profile':label,'canonical_wire_sha256':wire_sha,'guarded_states':{'d1':'met'},'policy_satisfied':{'d1':True},'authorization_established':False}
    ensure(contract.equal(applied,expected_omission),'complete coherent omission apply not policy replay')
    ensure(rejected(lambda:projection.replay(raw,wrong)),'replay rejects omitted block')
    return {'python_node_merge_exact':True,'duplicate_branch_rejected_both':True,'merged_sha256':sha(raw),'raw_dependency':'met','guarded_dependency':'blocked_live_conflict','compact_replay':'MATCH','coherent_omission_replay_rejected':True,'authorization_established':False}

def run(root=ROOT,node=None):
    checks=[];unverified=['general semantic or token superiority','cross-provider blind interoperability','arbitrary natural-language translation','ratified governance and explicit licensing','production deployment/authentication']
    def mark(name,status,detail=None):
        d={'name':name,'status':status}
        if detail is not None:d['detail']=detail
        checks.append(d)
    current=STAGES[0]
    try:
        p,fs=fixture_set(root);unverified=p['unverified'];mark(current,'PASS',{'verified_fixture_files':len(fs),'plan_sha256':PLAN_SHA})
        current=STAGES[1];node=shutil.which('node')if node is None else node
        if sys.version_info<(3,12)or not node:
            mark(current,'NOT_AVAILABLE',{'python_minimum':'3.12','node_minimum':'22'})
        else:
            q=subprocess.run([node,'--version'],capture_output=True,timeout=5);version=q.stdout.decode('utf-8').strip()
            if q.returncode or re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+',version)is None or int(version.split('.')[0][1:])<22:
                mark(current,'NOT_AVAILABLE',{'python_minimum':'3.12','node_minimum':'22'})
            else:
                mark(current,'PASS',{'python':'.'.join(str(x)for x in sys.version_info[:3]),'node':version})
                current=STAGES[2];py,contract,parallel,guard,projection=codecs(root);req,items,source,g,legacy=assemble(p,fs,contract);peer=node_peer(root,node,req);mark(current,'PASS',{'actual_independent_node_peer':True})
                current=STAGES[3];mark(current,'PASS',native_checks(py,contract,items,legacy,peer))
                current=STAGES[4];mark(current,'PASS',report_checks(p,contract,parallel,req,source,peer))
                current=STAGES[5];mark(current,'PASS',guard_checks(contract,parallel,guard,projection,req,g,peer))
    except (OSError,ValueError,TypeError,KeyError,AttributeError,ImportError,RuntimeError,subprocess.TimeoutExpired)as exc:
        # Fixed authored labels only; never dump raw fixture or untrusted exception contents.
        detail=str(exc)if isinstance(exc,GateError)else type(exc).__name__
        mark(current,'FAIL',{'reason':detail})
    seen={x['name']for x in checks}
    for name in STAGES:
        if name not in seen:mark(name,'NOT_RUN')
    status='PASS'if all(x['status']=='PASS'for x in checks)else 'FAIL'if any(x['status']=='FAIL'for x in checks)else 'INCOMPLETE'
    return {'profile':PROFILE,'status':status,'checks':checks,'not_established':unverified,'production_ready':False}

def main(argv=None):
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--json',action='store_true');args=a.parse_args(argv);r=run()
    if args.json:print(json.dumps(r,sort_keys=True,ensure_ascii=False,indent=2))
    else:
        print('NOEMA local experimental acceptance:',r['status'])
        for c in r['checks']:
            print(c['status'],c['name'],json.dumps(c.get('detail',{}),ensure_ascii=False,separators=(',',':')))
        print('NOT ESTABLISHED: '+'; '.join(r['not_established']))
    return 0 if r['status']=='PASS'else 2
if __name__=='__main__':raise SystemExit(main())
