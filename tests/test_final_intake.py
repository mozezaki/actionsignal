import sys,unittest
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from import_notifai_final import normalize
from plan_final_generation import specs
class IntakeTests(unittest.TestCase):
    def test_priority_not_gold(self):
        r=normalize({'notification':{'body':'Please update your information'},'classification':{'priority':5}},1,'revision')
        self.assertIsNone(r['label']);self.assertFalse(r['training_eligible']);self.assertIsNone(r['received_at'])
    def test_language_filter(self):
        self.assertIsNone(normalize({'notification':{'body':'中文 message'}},1,'rev'))
    def test_scope_flag_not_label(self):
        r=normalize({'notification':{'body':'Your verification code is 123456'}},1,'rev')
        self.assertIn('scope_review_required',r['qa_flags']);self.assertIsNone(r['label'])
    def test_matched_balanced_plan(self):
        rows=specs();self.assertEqual(len(rows),2400);self.assertEqual(len({r['id'] for r in rows}),2400)
        cells=Counter((r['arm'],r['language'],r['domain'],r['requested_label']) for r in rows)
        self.assertEqual(set(cells.values()),{40})
        self.assertTrue(all(r['generation_status']=='not_generated' for r in rows))
if __name__=='__main__':unittest.main()
