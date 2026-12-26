import copy
import hashlib
import json
from pathlib import Path
import unittest
import measure

HERE=Path(__file__).parent


class HandoffMeasureTests(unittest.TestCase):
    def setUp(self):
        self.messages=json.loads((HERE/'messages.json').read_bytes())

    def test_actual_archives_and_byte_replay(self):
        replies_raw=(HERE/'responses.json').read_bytes()
        report_raw=(HERE/'results.json').read_bytes()
        self.assertEqual(hashlib.sha256(replies_raw).hexdigest(),'5b437858c48925525c98c57dab6f92c36f6ee87597e410e015de195e8cc2fe32')
        self.assertEqual(hashlib.sha256(report_raw).hexdigest(),'0c03695d97616443aa15c970b96c1db7d49240a70bb0e308d4c8b9f30c750ea6')
        replies=json.loads(replies_raw);saved=json.loads(report_raw)
        replay=measure.measure(replies)
        for name,expected in {'native':(2748,1007,3755),'json':(2904,1193,4097),'english':(2735,1055,3790)}.items():
            v=replay['arms'][name]
            self.assertEqual(tuple(v[k]['bytes'] for k in ('cold_first_batch','warm_second_batch','full_two_batches')),expected)
            self.assertEqual(v['quality'],saved['arms'][name]['quality'])
            self.assertEqual(v['decoded_records'],saved['arms'][name]['decoded_records'])
            self.assertTrue(v['quality']['ack_exact'])
            self.assertEqual(sum(v['quality'][k]['exact_records']for k in ('batch1','batch2')),4)
            self.assertTrue(all(x['retries']==0 for x in v['phases'].values()))
            self.assertFalse(v['fallback_used'])
        self.assertEqual(replies['native'],replies['json'])
        self.assertEqual(replies['native'],replies['english'])

    def test_independent_oracle_exact_coverage(self):
        raw=(HERE/'oracle.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'d861dd1de81c1fca47c3285877abff5250d86b0eaa729919a0feda78af13cab6')
        oracle=json.loads(raw)['records']
        def meaning(records):
            return [{k:v for k,v in x.items() if k!='id'} for x in records]
        self.assertEqual(meaning(measure.carrier_projection(self.messages)),oracle)
        responses=json.loads((HERE/'responses.json').read_bytes())
        for arm,r in responses.items():
            with self.subTest(arm=arm):
                decoded=measure.checked_reply(r['batch1_reply'])+measure.checked_reply(r['batch2_reply'])
                self.assertEqual(meaning(decoded),oracle)
                self.assertEqual([x['id'] for x in decoded],['c1','c2','c3','c4'])

    def test_exact_carrier_projection(self):
        projection=measure.carrier_projection(self.messages)
        self.assertEqual([x['id'] for x in projection],['c1','c2','c3','c4'])
        self.assertEqual([x['polarity'] for x in projection],['affirm','deny','deny','deny'])

    def test_tampered_english_and_json_rejected(self):
        for arm,before,after in [('english','citing e1.','citing e2.'),('json','"polarity":"affirm"','"polarity":"deny"')]:
            with self.subTest(arm=arm):
                x=copy.deepcopy(self.messages)
                x['arms'][arm]['batch1']=x['arms'][arm]['batch1'].replace(before,after,1)
                with self.assertRaises(ValueError):measure.carrier_projection(x)

    def test_reply_bad_fields_fail_closed(self):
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

    def test_byte_accounting_includes_explicit_retry(self):
        # Counterfactual synthetic controls, not actual response records.
        p=measure.carrier_projection(self.messages)
        reply1=json.dumps(p[:2],separators=(',',':'));reply2=json.dumps(p[2:],separators=(',',':'))
        responses={name:{'setup_ack':'ACK READY','batch1_reply':reply1,'batch2_reply':reply2}for name in measure.ARMS}
        responses['native']['batch1_reply']='invalid'
        responses['native']['retries']={'batch1':[{'prompt':'retry','reply':reply1}]}
        result=measure.measure(responses)
        for arm,v in result['arms'].items():
            self.assertTrue(v['quality']['batch1']['exact_sender_projection'])
            self.assertTrue(v['quality']['batch2']['exact_sender_projection'])
            self.assertEqual(v['full_two_batches']['bytes'],sum(x['total']['bytes']for x in v['phases'].values()))
        self.assertEqual(result['arms']['native']['phases']['batch1']['retries'],1)
        self.assertEqual(result['arms']['native']['phases']['batch1']['total']['bytes'],len((self.messages['arms']['native']['batch1']+'invalid'+'retry'+reply1).encode()))


if __name__=='__main__':unittest.main()
