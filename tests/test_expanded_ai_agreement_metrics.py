import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from run_expanded_ai_agreement import summarize,model_input


class AgreementMetricsTests(unittest.TestCase):
    def test_invalid_prediction_remains_in_support_and_error_count(self):
        rows=[dict(reference_label=a,predicted_label=b,seconds=.1,peak_allocated_bytes=0)
              for a,b in [('urgent','invalid'),('non_urgent','non_urgent'),('unclear','unclear')]]
        r=summarize(rows)
        self.assertEqual(r['rows'],3)
        self.assertEqual(r['invalid_outputs'],1)
        self.assertEqual(r['confusion_matrix'][0][3],1)
        self.assertAlmostEqual(r['agreement_macro_f1'],2/3)
        self.assertAlmostEqual(r['agreement_accuracy'],2/3)

    def test_reference_label_and_review_metadata_are_not_features(self):
        base=dict(text='Fictional notification',subject='Example',received_at=None,label='urgent')
        changed=dict(base,label='non_urgent',reason='Reference annotation',comparison_group='g1')
        self.assertEqual(model_input(base),model_input(changed))


if __name__=='__main__':unittest.main()
