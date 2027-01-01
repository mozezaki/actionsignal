import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from summarize_expanded_ai_agreement import matrix_metrics,bootstrap_difference


class AgreementSummaryTests(unittest.TestCase):
    def test_invalid_column_is_an_error_not_dropped(self):
        result=matrix_metrics([[0,0,0,1],[0,1,0,0],[0,0,1,0],[0,0,0,0]])
        self.assertEqual(result['rows'],3)
        self.assertEqual(result['invalid_outputs'],1)
        self.assertAlmostEqual(result['agreement_macro_f1'],2/3)
        with self.assertRaises(ValueError):matrix_metrics([[0]*4]*3)

    def test_identical_paired_systems_have_zero_difference(self):
        import numpy as np
        rows=[dict(reference_label=l,predicted_label=l,comparison_group='g') for l in ['urgent','non_urgent','unclear']]
        result=bootstrap_difference(rows,rows,['g'],np.ones((5,1),dtype=int))
        self.assertEqual(result['point_difference'],0)
        self.assertEqual(result['percentile_95_interval'],[0,0])


if __name__=='__main__':unittest.main()
