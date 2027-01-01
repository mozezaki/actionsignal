import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from audit_reviewed_subset import inherit


class ReviewedSubsetTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(id=k, text=k, subject='', source_group=k, similarity_family=k,
                          received_at=None, training_eligible=False) for k in ['a', 'bridge', 'b']]
        self.groups = [dict(id=r['id'], split_group='joined', reserved_overlap_hold=True,
                            final_test_eligible=False, split_assigned=False) for r in self.rows]

    def test_removed_bridge_does_not_split_or_clear_hold(self):
        result = inherit(self.rows, [self.rows[0], self.rows[2]], self.groups)
        self.assertEqual({r['split_group'] for r in result}, {'joined'})
        self.assertTrue(all(r['reserved_overlap_hold'] for r in result))

    def test_changed_context_requires_new_audit(self):
        for change in [dict(text='changed'), dict(received_at='2027-01-01'), dict(id='new')]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                inherit(self.rows, [dict(self.rows[0], **change)], self.groups)

    def test_approval_cannot_be_inherited_silently(self):
        with self.assertRaises(ValueError):
            inherit(self.rows, [dict(self.rows[0], final_test_eligible=True)], self.groups)


if __name__ == '__main__':
    unittest.main()
