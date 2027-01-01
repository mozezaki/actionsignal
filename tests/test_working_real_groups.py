"""Use fictional metadata to check leakage grouping without real/reserved text."""
import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from audit_working_real_groups import group_rows


class GroupAuditTests(unittest.TestCase):
    def rows(self):
        return [dict(id='a',source_group='one',similarity_family='f1',label='urgent'),
                dict(id='b',source_group='one',similarity_family='f2',label='unclear'),
                dict(id='c',source_group='two',similarity_family='f2',label='non_urgent'),
                dict(id='d',source_group='three',similarity_family='f3',label='urgent')]

    def test_transitive_union_and_reserved_hold_propagate(self):
        rows=self.rows();before=copy.deepcopy(rows)
        groups,assignments=group_rows(rows,[],{'c'})
        self.assertEqual(sorted(g['rows'] for g in groups),[1,3])
        self.assertEqual({r['id'] for r in assignments if r['reserved_overlap_hold']},{'a','b','c'})
        self.assertTrue(all(not r['final_test_eligible'] and not r['split_assigned'] for r in assignments))
        self.assertEqual(rows,before)

    def test_similarity_edges_and_order_stability(self):
        rows=self.rows()
        first=group_rows(rows,[('a','d')],set())
        second=group_rows(list(reversed(rows)),[('d','a')],set())
        self.assertEqual(first,second)
        self.assertEqual(first[0][0]['rows'],4)

    def test_missing_metadata_and_unknown_ids_fail(self):
        rows=self.rows();rows[0]['source_group']=''
        with self.assertRaises(ValueError):group_rows(rows,[],set())
        with self.assertRaises(ValueError):group_rows(self.rows(),[],{'missing'})
        with self.assertRaises(ValueError):group_rows(self.rows()+[self.rows()[0]],[],set())


if __name__=='__main__':unittest.main()
