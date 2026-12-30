from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from paired_bootstrap import LABELS,macro_f1,paired_family_bootstrap


class PairedBootstrapTests(unittest.TestCase):
    def test_identical_predictions_zero_difference(self):
        r=paired_family_bootstrap(list(LABELS)*2,list(LABELS)*2,list(LABELS)*2,['a','a','a','b','b','b'],draws=100)
        self.assertEqual(r['observed_delta'],0)
        self.assertEqual(r['percentile_95_interval'],[0,0])

    def test_whole_balanced_families_stay_balanced(self):
        r=paired_family_bootstrap(list(LABELS)*2,['invalid']*6,list(LABELS)*2,['a','a','a','b','b','b'],draws=100)
        self.assertEqual(r['percentile_95_interval'],[1,1])
        self.assertEqual(r['draws_missing_at_least_one_class'],0)

    def test_invalid_predictions_count_as_misses(self):
        self.assertEqual(macro_f1(list(LABELS),['invalid']*3),0)

    def test_misaligned_inputs_rejected(self):
        with self.assertRaises(ValueError):paired_family_bootstrap(list(LABELS),list(LABELS),[],['a','b','c'])

    def test_single_family_rejected(self):
        with self.assertRaises(ValueError):paired_family_bootstrap(list(LABELS),list(LABELS),list(LABELS),['a']*3)

    def test_seed_reproducibility(self):
        args=(list(LABELS)*2,['non_urgent']*6,list(LABELS)*2,['a','b','c','d','e','f'])
        self.assertEqual(paired_family_bootstrap(*args,draws=100),paired_family_bootstrap(*args,draws=100))


if __name__=='__main__':unittest.main()
