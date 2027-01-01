import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from prepare_expanded_ai_agreement import select_references


class AIReferenceSelectionTests(unittest.TestCase):
    def fixture(self):
        rows=[dict(id=str(i),text='Fictional notice '+str(i),label=label,label_origin='assistant_full_text_review',
                   assistant_semantic_review=True,development_exposed=True,split='development_only',
                   human_approved=False,independent_human_gold=False,training_eligible=False,final_test_eligible=False,
                   generation_input_allowed=False) for i,label in enumerate(['urgent','non_urgent','unclear','urgent'])]
        groups=[dict(id=r['id'],split_group='g'+r['id'],reserved_overlap_hold=r['id']=='3') for r in rows]
        return rows,groups

    def test_selects_only_reviewed_unheld_without_promoting_flags(self):
        rows,groups=self.fixture();before=copy.deepcopy(rows)
        selected=select_references(rows,groups)
        self.assertEqual(len(selected),3)
        self.assertEqual(rows,before)
        self.assertTrue(all(not r['human_approved'] and not r['final_test_eligible'] and not r['independent_test'] for r in selected))
        rows[0]['label_origin']='local_model_suggestion'
        with self.assertRaises(ValueError):select_references(rows,groups)

    def test_missing_groups_or_holdout_provenance_fail(self):
        rows,groups=self.fixture()
        with self.assertRaises(ValueError):select_references(rows,groups[:-1])
        rows[0]['split']='test'
        with self.assertRaises(ValueError):select_references(rows,groups)
        rows[0]['split']='development_only';rows[0]['human_approved']=True
        with self.assertRaises(ValueError):select_references(rows,groups)


if __name__=='__main__':unittest.main()
