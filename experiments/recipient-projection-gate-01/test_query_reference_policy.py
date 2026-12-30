import copy,json,hashlib,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import projection_gate as gate
import query_reference_policy as q
import bound_receipt as old_receipt
from test_projection_gate import fixture,enc,digest

ROOT=Path(__file__).parent
U='https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.e-gnatakis%2Fkoinon'

def query_fixture(url=U):
    old,_,reply=fixture('query-1')
    c=gate.strict(old);c['profile']=q.PROFILE;c['expected_projection']['claims'][0]['evidence']=[url]
    raw=enc(c);h=digest(raw);reply={'request':{'task_id':c['task_id'],'contract_sha256':h},'projection':c['expected_projection']}
    return raw,h,reply

class QueryTests(unittest.TestCase):
    def test_exact_public_url(self):
        c,h,r=query_fixture();self.assertEqual(q.url(U),U)
        self.assertTrue(q.preflight(c,h)['valid']);res=q.check(enc(r),c,h)
        self.assertEqual((res['format'],res['status']),(q.RESULT,'BOUND_MATCH'))
        self.assertTrue(all(res[k] is False for k in ('authorization_established','producer_authenticated','truth_verified','legacy_audit')))
        # old checker must continue to refuse query-bearing references, even under old profile
        lc=gate.strict(c);lc['profile']=gate.PROFILE;raw=enc(lc);lh=digest(raw);reply=copy.deepcopy(r);reply['request']['contract_sha256']=lh
        self.assertEqual(gate.check(enc(reply),raw,lh)['reason'],'INVALID_TRUSTED_CONTRACT')
    def test_profile_separation(self):
        c,h,r=query_fixture();self.assertEqual(gate.check(enc(r),c,h)['reason'],'INVALID_TRUSTED_CONTRACT')
        old,oh,or_=fixture();self.assertFalse(q.preflight(old,oh)['valid']);self.assertEqual(q.check(enc(or_),old,oh)['reason'],'INVALID_TRUSTED_CONTRACT')
        self.assertEqual(gate.check(enc(or_),old,oh)['status'],'BOUND_MATCH')
    def test_queryless_mixed_refs(self):
        c,h,r=query_fixture('https://example.org/report?lang=el&page=2');d=gate.strict(c);d['expected_projection']['claims'][0]['evidence'].append('https://example.org/version/1');raw=enc(d);h=digest(raw);r['request']['contract_sha256']=h;r['projection']=d['expected_projection'];self.assertEqual(q.check(enc(r),raw,h)['status'],'BOUND_MATCH')
    def test_well_formed_exact_no_normalization(self):
        c,h,r=query_fixture('https://example.org/report?lang=el&search=hello%20world');self.assertEqual(q.check(enc(r),c,h)['status'],'BOUND_MATCH')
        for other in ['https://example.org/report?search=hello%20world&lang=el','https://example.org/report?lang=el&search=%68ello%20world','https://example.org/report?lang=EL&search=hello%20world']:
            x=copy.deepcopy(r);x['projection']['claims'][0]['evidence']=[other];out=q.check(enc(x),c,h);self.assertEqual(out['reason'],'EXACT_PROJECTION_MISMATCH')
    def test_refused_urls(self):
        cases=['https://example.org/report?','https://example.org/report?q','https://example.org/report?q=x&q=y','https://example.org/report?a=x&&b=y','https://example.org/report?%71=x','https://example.org/report?q=%0d%0a','https://example.org/report?q=%C0%AF','https://example.org/report?q=%','https://example.org/report?q=x+z','https://example.org/report?q=x#y','https://example.org/report?q=x?y','https://user@example.org/report?q=x','http://example.org/report?q=x','https://example.org/report?token=x','https://example.org/report?access-token=x','https://example.org/report?client_secret=x','https://example.org/report?key=x','https://example.org/report?q=x&Q=y','https://example.org/report?q=%E2%80%AE','https://example.org/report?q=%E2%80%8B','https://example.org/report?X-Amz-Signature=x','https://example.org/report?q=Ω','https://example.org/report?q='+'a'*1025,'https://example.org/report?q=x\n','https://example.org/report?q=%7F']
        good,h,reply=query_fixture()
        for u in cases:
            with self.subTest(u=u[:100]):
                c,ph,r=query_fixture(u);self.assertFalse(q.preflight(c,ph)['valid']);self.assertEqual(q.check(enc(r),c,ph)['reason'],'INVALID_TRUSTED_CONTRACT')
                rr=copy.deepcopy(reply);rr['projection']['claims'][0]['evidence']=[u];self.assertEqual(q.check(enc(rr),good,h)['reason'],'PROJECTION_SCHEMA')
    def test_pins_before_parse_and_request_reference(self):
        c,h,r=query_fixture()
        with patch('projection_gate.strict',side_effect=AssertionError('parse before trusted pin')):
            self.assertEqual(q.preflight(c+b' ',h)['reason'],'CONTRACT_PIN_MISMATCH');self.assertEqual(q.check(enc(r),c+b' ',h)['reason'],'CONTRACT_PIN_MISMATCH')
        r['request']['contract_sha256']='0'*64;self.assertEqual(q.check(enc(r),c,h)['reason'],'REQUEST_BINDING_MISMATCH')
    def test_preflight_checks_bound_reply_byte_budget(self):
        c,_,_=query_fixture();contract=gate.strict(c)
        for i in range(7):contract['expected_projection']['pins'][f'pad{i}']='a'*8192
        contract['expected_projection']['pins']['tail']=''
        compact=lambda obj:json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')
        pad=gate.MAX_BYTES-len(compact(contract))
        for trim,ok in [(0,False),(30,False),(31,True),(32,True)]:
            with self.subTest(trim=trim):
                contract['expected_projection']['pins']['tail']='b'*(pad-trim)
                raw=compact(contract);h=digest(raw);reply=compact({'request':{'task_id':contract['task_id'],'contract_sha256':h},'projection':contract['expected_projection']})
                pre=q.preflight(raw,h);check=q.check(reply,raw,h)
                self.assertEqual(pre['valid'],ok)
                self.assertTrue(pre['contract_pin_matched'])
                self.assertEqual(pre['reason'],None if ok else 'EXPECTED_REPLY_LIMIT')
                self.assertEqual(check['status'],'BOUND_MATCH' if ok else 'REFUSE')
                self.assertTrue(all(pre[k] is False for k in ('authorization_established','producer_authenticated','truth_verified')))
    def test_preflight_checks_bound_reply_token_budget(self):
        raw,_,_=query_fixture();contract=gate.strict(raw)
        compact=lambda obj:json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')
        for n in (8128,8129,8130,8131,8132):
            with self.subTest(n=n):
                contract['expected_projection']['pins']['tokens']=[0]*n
                raw=compact(contract);h=digest(raw);reply=compact({'request':{'task_id':contract['task_id'],'contract_sha256':h},'projection':contract['expected_projection']})
                pre=q.preflight(raw,h);check=q.check(reply,raw,h)
                self.assertEqual(pre['valid'],n<=8128)
                self.assertEqual(pre['reason'],None if n<=8128 else 'EXPECTED_REPLY_LIMIT' if n<=8131 else 'INVALID_TRUSTED_CONTRACT')
                self.assertEqual(check['status'],'BOUND_MATCH' if n<=8128 else 'REFUSE')
    def test_receipt_separation_and_exact_bytes(self):
        c,h,r=query_fixture();raw=enc(r);ar=q.make_receipt(raw,c,h);self.assertIsNotNone(ar);self.assertEqual(q.verify_receipt(ar,raw,c,h),ar);self.assertIsNone(old_receipt.verify_receipt(ar,raw,c,h));self.assertIsNone(q.verify_receipt(ar,raw+b' ',c,h));self.assertIsNone(q.verify_receipt(ar+b' ',raw,c,h))
    def test_cli_preflight_and_check(self):
        c,h,r=query_fixture()
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'contract.json';p.write_bytes(c);base=[sys.executable,'-B',str(ROOT/'query_reference_policy.py')];args=['--contract',str(p),'--expected-contract-sha256',h];a=subprocess.run(base+['preflight']+args,capture_output=True);b=subprocess.run(base+['check']+args,input=enc(r),capture_output=True);self.assertEqual((a.returncode,b.returncode),(0,0));self.assertTrue(json.loads(a.stdout)['valid']);self.assertEqual(json.loads(b.stdout)['status'],'BOUND_MATCH')
if __name__=='__main__':unittest.main()
