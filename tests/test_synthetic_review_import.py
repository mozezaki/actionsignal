import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from import_synthetic_review import FIELDS, summarize, validate


class SyntheticReviewTests(unittest.TestCase):
    def setUp(self):
        self.source = [dict(id=str(i), text=f'Fixture notification number {i}', subject='Fixture',
                            received_at='2027-01-01T10:00:00+02:00', source_type='synthetic',
                            proposed_label=['urgent', 'non_urgent', 'unclear'][i % 3],
                            arm='general' if i < 30 else 'targeted', template_group=f'family-{i//3}',
                            training_eligible=False) for i in range(60)]
        self.raw = ('\n'.join(json.dumps(r) for r in self.source)).encode()
        self.rows = [dict(id=r['id'], label=r['proposed_label'], quality_checked='true',
                          subject=r['subject'], text=r['text'], note='', received_at=r['received_at'],
                          source_sha256=hashlib.sha256(self.raw).hexdigest()) for r in self.source]

    def imported(self, rows=None):
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(self.rows if rows is None else rows)
        return validate(self.raw, out.getvalue(), 'fixture reviewer')

    def test_complete_numeric_pass_does_not_enable_training(self):
        source, decisions = self.imported()
        report = summarize(source, decisions)
        self.assertTrue(report['numeric_first_pass_gate_passed'])
        self.assertFalse(report['scaling_authorized'])
        self.assertTrue(all(r['training_eligible'] is False for r in decisions))

    def test_partial_perfect_review_cannot_pass(self):
        source, decisions = self.imported(self.rows[:3])
        self.assertFalse(summarize(source, decisions)['numeric_first_pass_gate_passed'])

    def test_relabels_and_exclusions_reduce_first_pass_rate(self):
        for r in self.rows[:4]:
            r['label'] = 'exclude'
            r['quality_checked'] = 'false'
        self.rows[30]['label'] = 'unclear'
        source, decisions = self.imported()
        report = summarize(source, decisions)
        self.assertEqual(report['by_arm']['general']['first_pass_agreed'], 26)
        self.assertEqual(report['by_arm']['targeted']['relabeled'], 1)
        self.assertFalse(report['numeric_first_pass_gate_passed'])

    def test_modified_text_metadata_or_missing_quality_rejected(self):
        for key, value in [('text', 'Changed'), ('subject', 'Changed'), ('received_at', 'Changed'),
                           ('source_sha256', 'bad'), ('quality_checked', 'false'), ('label', '')]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.imported([dict(self.rows[0], **{key: value})])

    def test_duplicate_id_rejected(self):
        with self.assertRaises(ValueError):
            self.imported([self.rows[0], self.rows[0]])


if __name__ == '__main__':
    unittest.main()
