import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from apply_ai_review import apply


class AIReviewTests(unittest.TestCase):
    def setUp(self):
        self.source=[dict(id='a',text='Please reply today.',subject='Fixture',evidence='reply today',source_type='synthetic')]
        self.decisions=[dict(id='a',decision='accept',label='urgent',note='Reply required today.')]

    def test_synthetic_approval_is_explicitly_ai(self):
        r=apply(self.source,self.decisions,'hash',True)[0]
        self.assertEqual(r['annotation_status'],'ai_reviewed');self.assertTrue(r['training_eligible'])
        self.assertFalse(r['human_approved']);self.assertFalse(r['independent_human_gold'])

    def test_real_never_enters_training_or_human_gold(self):
        r=apply(self.source,self.decisions,'hash',False)[0]
        self.assertFalse(r['training_eligible']);self.assertFalse(r['independent_human_gold'])
        self.assertFalse(r['generation_input_allowed']);self.assertEqual(r['split'],'unassigned')

    def test_missing_decisions_rejected(self):
        with self.assertRaises(ValueError):apply(self.source,[],'hash',True)

    def test_real_cannot_be_mislabeled_synthetic(self):
        self.source[0]['source_type']='real'
        with self.assertRaises(ValueError):apply(self.source,self.decisions,'hash',True)

    def test_revision_preserves_source_and_counts_first_pass_failure(self):
        self.decisions[0].update(decision='revise',text='Please reply tomorrow.',evidence='reply tomorrow')
        r=apply(self.source,self.decisions,'hash',True)[0]
        self.assertEqual(self.source[0]['text'],'Please reply today.')
        self.assertFalse(r['first_pass_accepted']);self.assertTrue(r['reviewed_text_changed'])

    def test_security_marker_cleanup(self):
        self.source[0]['text']='Action required.\nAnti-phishing\nEXAMPLEMARKER\n\n\nY0123456789abcdef0123456789'
        r=apply(self.source,self.decisions,'hash',False)[0]
        self.assertNotIn('EXAMPLEMARKER',r['text']);self.assertNotIn('Y0123456789',r['text'])
        self.assertIn('Action required.',r['text'])


if __name__=='__main__':unittest.main()
