import copy
import hashlib
import json
from pathlib import Path
import unittest
import measure
import sensitivity

HERE=Path(__file__).parent


class HandoffMeasureTests(unittest.TestCase):
    def setUp(self):self.messages=json.loads((HERE/'messages.json').read_bytes())

    def test_actual_archives_and_byte_replay(self):
        raw=(HERE/'responses.json').read_bytes();results=(HERE/'results.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'ceeb61310c6585a4a93731622d3c202b3d3e190d9f7f629327b2346d1bdec36a')
        self.assertEqual(hashlib.sha256(results).hexdigest(),'db30fa34cb044249176260398de94496cfc240e0a4dfffe9ac54f5b3324f30f6')
        replies=json.loads(raw);saved=json.loads(results);replay=measure.measure(replies)
        self.assertTrue(replay['carrier_projections_exact'])
        self.assertEqual(replay['source_acquisition_shared_once_bytes'],57922)
        expected={'native':(4085,9817),'json':(3905,9652),'english':(3958,9933)}
        for arm,(cold,full)in expected.items():
            v=replay['arms'][arm];stored=saved['arms'][arm]
            self.assertEqual((v['cold_first_batch']['bytes'],v['full_six_batches']['bytes']),(cold,full))
            self.assertEqual(v['quality'],stored['quality']);self.assertEqual(v['decoded_records'],stored['decoded_records'])
            self.assertEqual(v['exact_records'],12);self.assertEqual(len(v['cumulative_through_batch']),6)
            self.assertTrue(v['quality']['ack_exact']);self.assertTrue(all(x['retries']==0 for x in v['phases'].values()));self.assertFalse(v['fallback_used'])
        self.assertEqual(replies['native'],replies['json']);self.assertNotEqual(replies['native'],replies['english'])
        for phase in measure.PHASES[1:]:
            self.assertEqual(measure.checked_reply(replies['native'][phase+'_reply']),measure.checked_reply(replies['english'][phase+'_reply']))

    def test_separate_compact_sensitivity_is_not_actual(self):
        raw=(HERE/'responses.json').read_bytes();s=(HERE/'sensitivity.json').read_bytes()
        self.assertEqual(hashlib.sha256(s).hexdigest(),'59d46805d114d75dce19c45c2e72676f90cce8676c535f766e2a95b824bbd35b')
        r=sensitivity.compare(json.loads(raw));expected={'native':(4711,9817,9817,0),'json':(4546,9652,9652,0),'english':(3849,9933,8955,978)}
        for arm,e in expected.items():
            a=r['arms'][arm];self.assertEqual(tuple(a[k]['bytes']for k in ('actual_sent_only','actual_full','counterfactual_common_compact_full','actual_reply_format_delta')),e)
        # The exact observed archive is immutable; its English whitespace is not replaced.
        self.assertEqual((HERE/'responses.json').read_bytes(),raw)

    def test_independently_frozen_source_oracle(self):
        raw=(HERE/'oracle.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'05d96a44efc16d885361b7178d4724b47a9109a416953cecfb5146a26ff7436d')
        self.assertEqual(self.messages['oracle_sha256'],hashlib.sha256(raw).hexdigest())
        gold=json.loads(raw)['records']
        meaning=lambda xs:[{k:v for k,v in x.items()if k!='id'}for x in xs]
        self.assertEqual(meaning(measure.carrier_projection(self.messages)),gold)
        responses=json.loads((HERE/'responses.json').read_bytes())
        for arm,r in responses.items():
            with self.subTest(arm=arm):
                decoded=[x for phase in measure.PHASES[1:]for x in measure.checked_reply(r[phase+'_reply'])]
                self.assertEqual(meaning(decoded),gold)
                self.assertEqual([x['id']for x in decoded],[f'c{i}'for i in range(1,13)])

    def test_exact_carrier_projection(self):
        projection=measure.carrier_projection(self.messages)
        self.assertEqual([x['id']for x in projection],[f'c{i}'for i in range(1,13)])
        self.assertEqual([x['polarity']for x in projection],['affirm','deny','affirm','deny','affirm','deny','affirm','deny','deny','affirm','deny','affirm'])
        self.assertEqual(len({x['scope']['target']for x in projection}),6)
        self.assertEqual(len({x['evidence'][0]for x in projection}),6)

    def test_strong_baseline_hoisted_metadata_preserves_and_checks_scope(self):
        j=json.loads(self.messages['arms']['json']['batch1'].split('\n',1)[1])
        self.assertIn('subject',j);self.assertNotIn('subject',j['claims'][0]);self.assertNotIn('actor',j['claims'][0]);self.assertNotIn('mode',j['claims'][0])
        for arm,before,after in [('json','"scope":"s1"','"scope":"s2"'),('json','"subject":"Longley-adjacent-higher-false-lower"','"subject":"wrong"'),('english',' For wrong',' x')]:
            if arm=='english':before,after='For Longley-adjacent-higher-false-lower','For wrong'
            with self.subTest(arm=arm,before=before):
                x=copy.deepcopy(self.messages);x['arms'][arm]['batch1']=x['arms'][arm]['batch1'].replace(before,after,1)
                with self.assertRaises(ValueError):measure.carrier_projection(x)

    def test_closed_reply_negative_controls(self):
        p=measure.carrier_projection(self.messages)[:2]
        for mutate in ('extra','missing','duplicate-id','non-string'):
            with self.subTest(mutate=mutate):
                q=copy.deepcopy(p)
                if mutate=='extra':q[0]['token']='do not infer'
                elif mutate=='missing':del q[0]['evidence']
                elif mutate=='duplicate-id':q[1]['id']=q[0]['id']
                else:q[0]['scope']['target']=1
                with self.assertRaises(ValueError):measure.checked_reply(json.dumps(q))
        with self.assertRaises(ValueError):measure.checked_reply('[{"id":"c1","id":"c2"}]')

    def test_counterfactual_retry_accounting_and_cumulative_no_stop(self):
        # Synthetic counterfactual only, never actual recipient evidence.
        p=measure.carrier_projection(self.messages)
        replies={f'batch{i}_reply':json.dumps(p[2*i-2:2*i],separators=(',',':'))for i in range(1,7)}
        responses={name:{'setup_ack':'ACK READY',**replies}for name in measure.ARMS}
        responses['native']['batch1_reply']='invalid'
        responses['native']['retries']={'batch1':[{'prompt':'retry','reply':replies['batch1_reply']}]}
        result=measure.measure(responses)
        for arm,v in result['arms'].items():
            self.assertEqual(v['exact_records'],12)
            self.assertEqual(len(v['cumulative_through_batch']),6)
            self.assertEqual(v['full_six_batches']['bytes'],sum(x['total']['bytes']for x in v['phases'].values()))
        self.assertEqual(result['arms']['native']['phases']['batch1']['retries'],1)
        self.assertEqual(result['arms']['native']['phases']['batch1']['total']['bytes'],len((self.messages['arms']['native']['batch1']+'invalid'+'retry'+replies['batch1_reply']).encode()))


if __name__=='__main__':unittest.main()
