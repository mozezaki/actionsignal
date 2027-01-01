import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from prepare_unflagged_reserved_review import select_unflagged,render_page
from import_reserved_review import preserve_holds


class ReservedReviewTests(unittest.TestCase):
    def setUp(self):
        self.rows=[dict(id=k,label=None,annotation_status='awaiting_human_review',text='Fictional notice.',subject='Example',
            training_eligible=False,generation_input_allowed=False,human_approved=False,public_release_approved=False,
            assistant_semantic_review=False,development_exposed=False) for k in ['a','b']]
        self.holds=[dict(id=k,source_group='group_'+k,independent_test_hold=k=='b',independent_test_approved=False,hold_reason='Example hold' if k=='b' else None) for k in ['a','b']]

    def test_select_preserves_original_and_omits_hold(self):
        original=copy.deepcopy(self.rows)
        selected=select_unflagged(self.rows,self.holds)
        self.assertEqual([r['id'] for r in selected],['a']);self.assertEqual(self.rows,original)
        self.assertFalse(selected[0]['independent_test_approved'])

    def test_missing_duplicate_and_labeled_input_rejected(self):
        with self.assertRaises(ValueError):select_unflagged(self.rows,self.holds[:1])
        with self.assertRaises(ValueError):select_unflagged(self.rows+self.rows[:1],self.holds)
        for key,value in [('label','urgent'),('training_eligible',True),('assistant_semantic_review',True),('development_exposed',True)]:
            rows=copy.deepcopy(self.rows);rows[0][key]=value
            with self.assertRaises(ValueError):select_unflagged(rows,self.holds)

    def test_page_has_no_labels_groups_or_retrieval_hints(self):
        row=dict(self.rows[0],source_group='PRIVATE_GROUP',keyword_action_match='PRIVATE_HINT')
        row['text']='Fictional </script> text.'
        page=render_page([row],'newhash','oldhash')
        self.assertNotIn('PRIVATE_GROUP',page);self.assertNotIn('PRIVATE_HINT',page)
        self.assertIn('\\u003c/script>',page);self.assertNotIn('__PARENT_HASH__',page)
        self.assertIn('oldhash',page)

    def test_old_review_label_retained_but_overlap_stays_held(self):
        decisions=[dict(self.rows[1],label='urgent',human_label_provided=True,annotation_status='human_reviewed_pending_group_audit')]
        row=preserve_holds(decisions,self.holds)[0]
        self.assertEqual(row['label'],'urgent');self.assertTrue(row['independent_test_hold'])
        self.assertEqual(row['annotation_status'],'human_reviewed_overlap_hold')
        self.assertFalse(row['final_test_approved'])

    def test_unflagged_import_is_not_approved(self):
        row=preserve_holds([dict(self.rows[0],human_label_provided=False)],self.holds)[0]
        self.assertFalse(row['independent_test_hold']);self.assertFalse(row['independent_test_approved'])
        with self.assertRaises(ValueError):preserve_holds([dict(row,id='unknown')],self.holds)


if __name__=='__main__':unittest.main()
