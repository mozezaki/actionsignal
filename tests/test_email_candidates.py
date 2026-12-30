import csv
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from audit_email_candidates import FIELDS, audit


class EmailCandidateAuditTests(unittest.TestCase):
    def raw(self, changes=None, duplicate=False):
        row = dict.fromkeys(FIELDS, '')
        row.update(id='fixture1', source_type='email', language='he', text='Fictional message\nsecond line',
                   suggested_label='unclear', label_reason='Missing deadline',
                   review_status='ai_suggested_pending_human_review', split='unassigned',
                   training_allowed='false', generation_allowed='false')
        row.update(changes or {})
        buffer = io.StringIO(newline=''); writer = csv.DictWriter(buffer, fieldnames=FIELDS)
        writer.writeheader(); writer.writerow(row)
        if duplicate: writer.writerow(dict(row, id='fixture2'))
        return buffer.getvalue().encode('utf-8-sig')

    def test_multiline_bom_and_no_body_disclosure(self):
        result = audit(self.raw())
        self.assertEqual(result['rows'], 1)
        self.assertEqual(result['issues']['missing_received_at'], 1)
        self.assertNotIn('Fictional message', str(result))
        self.assertEqual(result['imported_rows'], 0)

    def test_no_permission_promotion(self):
        for change in ({'training_allowed': 'true'}, {'human_label': 'urgent'}, {'split': 'test'}):
            with self.assertRaises(ValueError): audit(self.raw(change))

    def test_timestamp_requires_timezone(self):
        with self.assertRaises(ValueError): audit(self.raw({'received_at': '2026-12-30T12:00:00'}))
        result = audit(self.raw({'received_at': '2026-12-30T12:00:00+02:00'}))
        self.assertEqual(result['issues']['receipt_without_evidence_description'], 1)

    def test_duplicate_and_formula_flags(self):
        result = audit(self.raw({'subject': '=HYPERLINK("fixture")'}, duplicate=True))
        self.assertEqual(result['issues']['duplicate_normalized_body'], 1)
        self.assertEqual(result['issues']['unescaped_formula_like_cell'], 2)


if __name__ == '__main__': unittest.main()
