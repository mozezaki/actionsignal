import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from evaluate_temporal_diagnostic import build_rows, contrast_metrics


class TemporalDiagnosticTests(unittest.TestCase):
    def test_receipt_only_boundary_and_missingness(self):
        rows=build_rows()
        self.assertEqual(len(rows),24)
        for group in {r['template_group'] for r in rows}:
            variants={r['variant']:r for r in rows if r['template_group']==group}
            required=[variants[v] for v in ['49h','48h','47h','missing_receipt']]
            self.assertEqual(len({r['text'] for r in required}),1)
            self.assertEqual([r['label'] for r in required],['non_urgent','urgent','urgent','unclear'])
            self.assertTrue(all(not r['training_eligible'] for r in variants.values()))

    def test_contrast_metric_rejects_constant_predictor(self):
        rows=build_rows()
        result=contrast_metrics(rows,['non_urgent']*24)
        self.assertEqual(result['all_six_correct'],0)
        self.assertEqual(result['expected_49_to_48_transition_correct'],0)
        self.assertEqual(result['optional_urgency_decoy_correct'],4)
        gold=contrast_metrics(rows,[r['label'] for r in rows])
        self.assertEqual(gold['all_six_correct'],4)
        with self.assertRaises(ValueError):contrast_metrics(rows,['urgent'])

    def test_invalid_extraction_is_counted_as_failure(self):
        from evaluate_temporal_extraction import metrics
        rows=build_rows();pred=[r['label'] for r in rows];pred[0]='invalid'
        self.assertEqual(contrast_metrics(rows,pred)['all_six_correct'],3)
        report=metrics([dict(true_label=r['label'],predicted_label=p,seconds=1) for r,p in zip(rows,pred)])
        self.assertAlmostEqual(report['accuracy'],23/24)
        self.assertEqual(report['confusion_matrix'][1][3],1)
        self.assertFalse(report['peak_memory_measured'])
