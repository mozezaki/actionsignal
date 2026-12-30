import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from generate_hf_pilot import validate_response


class HFPilotTests(unittest.TestCase):
    def setUp(self):
        self.specs = [{'id': str(i), 'language': 'en', 'requested_label': label}
                      for i, label in enumerate(['urgent', 'non_urgent', 'unclear'])]
        self.rows = [{'id': str(i), 'subject': 'Fictional notice',
                      'text': f'Fixture {i}: please review the attached fictional notification.',
                      'evidence': 'please review'} for i in range(3)]

    def validate(self):
        return validate_response(json.dumps({'rows': self.rows}), self.specs, 'fixture-revision')

    def test_candidates_never_become_approved(self):
        for row in self.validate():
            self.assertIsNone(row['label'])
            self.assertFalse(row['training_eligible'])
            self.assertEqual(row['annotation_status'], 'proposed')

    def test_duplicate_ids_rejected(self):
        self.rows[1]['id'] = '0'
        with self.assertRaises(ValueError):
            self.validate()

    def test_nonliteral_evidence_rejected(self):
        self.rows[0]['evidence'] = 'invented rationale'
        with self.assertRaises(ValueError):
            self.validate()

    def test_wrong_language_rejected(self):
        self.specs[0]['language'] = 'he'
        with self.assertRaises(ValueError):
            self.validate()

    def test_duplicate_text_rejected(self):
        self.rows[1]['text'] = self.rows[0]['text']
        with self.assertRaises(ValueError):
            self.validate()

    def test_extra_label_field_rejected(self):
        self.rows[0]['label'] = 'urgent'
        with self.assertRaises(ValueError):
            self.validate()

    def test_case_only_evidence_repair_is_recorded(self):
        self.rows[0]['evidence'] = 'PLEASE REVIEW'
        row = self.validate()[0]
        self.assertEqual(row['evidence'], 'please review')
        self.assertEqual(row['raw_evidence'], 'PLEASE REVIEW')
        self.assertTrue(row['evidence_case_normalized'])


if __name__ == '__main__':
    unittest.main()
