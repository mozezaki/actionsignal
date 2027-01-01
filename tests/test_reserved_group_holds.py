import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from propagate_reserved_group_holds import derive_holds


class ReservedGroupHoldTests(unittest.TestCase):
    def test_hold_propagates_without_approving_other_candidates(self):
        rows=[dict(id='a',source_mailbox='m1'),dict(id='b',source_mailbox='m1'),
              dict(id='c',source_contributor='m1')]
        result=derive_holds(rows,{'a'})
        self.assertEqual([r['independent_test_hold'] for r in result],[True,True,False])
        self.assertTrue(all(not r['independent_test_approved'] and not r['assistant_semantic_review'] for r in result))
        self.assertTrue(all('independent_test_hold' not in r for r in rows))

    def test_missing_groups_and_unknown_references_fail(self):
        with self.assertRaises(ValueError):derive_holds([dict(id='a')],set())
        with self.assertRaises(ValueError):derive_holds([dict(id='a',source_mailbox='m')],{'b'})


if __name__=='__main__':unittest.main()
