import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from append_reviewed_real_candidates import combine


class AppendReviewedTests(unittest.TestCase):
    def setUp(self):
        self.base = [dict(id='base',text='Fictional receipt received.',label='non_urgent')]
        self.row = dict(id='new',text='Fictional immediate request.',label='urgent',
                        decision='keep',assistant_semantic_review=True)

    def test_only_explicit_review_is_added_and_not_promoted(self):
        rows,added = combine(self.base,[self.row,dict(decision='exclude')])
        self.assertEqual(len(rows),2)
        self.assertEqual(len(added),1)
        for key in ['human_approved','training_eligible','final_test_eligible',
                    'generation_input_allowed','public_release_approved','independent_human_gold']:
            self.assertFalse(added[0][key])

    def test_duplicate_and_unreviewed_rejected(self):
        with self.assertRaises(ValueError):
            combine(self.base,[dict(self.row,text=self.base[0]['text'])])
        with self.assertRaises(ValueError):
            combine(self.base,[dict(self.row,assistant_semantic_review=False)])


if __name__=='__main__':
    unittest.main()
