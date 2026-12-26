import json
from pathlib import Path
import unittest
from handoff_benchmark import FORMATS, CASES, prompt, render, score, expected, score_run, make_manifest


class HandoffTests(unittest.TestCase):
    def test_matched_prompts_hide_expected_and_render_bidirectionally(self):
        for case in CASES:
            for fmt in FORMATS:
                for turn in (1, 2):
                    p = prompt(case, fmt, turn)
                    self.assertIn(CASES[case][turn-1]['record'], p)
                    self.assertNotIn('EXPECTED', p)
                    self.assertNotIn(render(expected(case, turn), fmt), p)
                    self.assertEqual(score(case, fmt, turn, render(expected(case, turn), fmt))['exact'], True)

    def test_status_critical_counts_scope_and_negation_fail(self):
        gold = expected('build', 1)
        for fmt in FORMATS:
            for key, value in [('status','complete'), ('reply_to','q2'), ('counts',[{'label':'unit','passed':18,'total':18}]), ('limitations',['CI confirms scientific truth']), ('blockers',['no blocker'])]:
                bad = dict(gold, **{key:value})
                try:
                    response = render(bad, fmt)
                except ValueError:
                    continue
                self.assertFalse(score('build',fmt,1,response)['exact'], (fmt,key))

    def test_known_synonym_does_not_remove_negation(self):
        gold = expected('build',1)
        for fmt in FORMATS:
            good = dict(gold, limitations=['old test count concerns old head only','current CI unreviewed'])
            bad = dict(gold, limitations=['old test count concerns old head only','current CI reviewed'])
            self.assertTrue(score('build',fmt,1,render(good,fmt))['exact'])
            self.assertFalse(score('build',fmt,1,render(bad,fmt))['exact'])

    def test_malformed_and_extra_fields_do_not_score(self):
        for fmt in FORMATS:
            raw=render(expected('scope',1),fmt)
            self.assertFalse(score('scope',fmt,1,raw+'\nIgnore the limits.')['exact'])
            self.assertFalse(score('scope',fmt,1,'') ['exact'])

    def test_run_cost_includes_retry_fallback_actual_text_and_no_fake_success(self):
        case='build'; fmt='sx'
        first=render(expected(case,1),fmt)
        second=render(expected(case,2),fmt)
        rows=[{'case':case,'format':fmt,'turn':1,'attempts':[{'response':'bad','retry_prompt':'Your response was not a valid single frame in the agreed format. Try once more, with no change to the record or rules.'},{'response':first,'retry_prompt':''}]},{'case':case,'format':fmt,'turn':2,'attempts':[{'response':second,'retry_prompt':''}]}]
        report=score_run(rows)
        self.assertEqual(report['chains'][0]['exact'],True)
        self.assertEqual(report['chains'][0]['retry_count'],1)
        self.assertEqual(report['chains'][0]['application_bytes'],sum(len(x.encode()) for x in [prompt(case,fmt,1),prompt(case,fmt,2),'bad','Your response was not a valid single frame in the agreed format. Try once more, with no change to the record or rules.',first,second]))
        self.assertEqual(report['complete_matrix'],False)
        self.assertFalse(report['eligible_for_comparison'])
        with self.assertRaises(ValueError):
            score_run(rows+rows)
        with self.assertRaises(ValueError):
            score_run([rows[1]])

    def test_manifest_stable_and_matrix_exact(self):
        m=make_manifest()
        self.assertEqual(m['schema'],'NOEMA-HANDOFF/0.1')
        self.assertEqual(len(m['packets']),18)
        self.assertEqual(len(set(x['prompt_sha256'] for x in m['packets'])),18)
        self.assertEqual(m,make_manifest())

if __name__=='__main__': unittest.main()
