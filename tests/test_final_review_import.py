import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from import_final_review import FIELDS, validate, unescape


class ReviewImportTests(unittest.TestCase):
    def setUp(self):
        self.source = json.dumps({'id': 'fixture', 'subject': 'Notice', 'text': 'Original',
                                  'received_at': '2026-12-22T10:00:00Z', 'language': 'en'}).encode()
        self.row = dict(zip(FIELDS, ['fixture', 'urgent', 'true', 'Notice', 'Edited text', '',
                                   '2026-12-22T10:00:00Z', hashlib.sha256(self.source).hexdigest()]))

    def run_import(self, rows=None):
        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows if rows is not None else [self.row])
        return validate(self.source, '\ufeff' + stream.getvalue(), 'fixture-reviewer')

    def test_edits_preserved_without_split_assignment(self):
        row = self.run_import()[0]
        self.assertEqual(row['text'], 'Edited text')
        self.assertTrue(row['text_edited'])
        self.assertEqual(row['split'], 'unassigned')
        self.assertFalse(row['training_eligible'])

    def test_tampered_identity_and_metadata_rejected(self):
        for key, value in [('id', 'unknown'), ('source_sha256', 'bad'), ('received_at', 'changed'),
                           ('label', ''), ('privacy_checked', 'false'), ('text', '')]:
            with self.subTest(key=key):
                altered = dict(self.row, **{key: value})
                with self.assertRaises(ValueError):
                    self.run_import([altered])

    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            self.run_import([self.row, self.row])

    def test_exclusion_retained_without_privacy_approval(self):
        self.row.update(label='exclude', privacy_checked='false')
        result = self.run_import()[0]
        self.assertIsNone(result['label'])
        self.assertEqual(result['annotation_status'], 'human_excluded')

    def test_export_escape_decoding_and_multiline_unicode(self):
        self.row['text'] = "'=deadline\nHebrew: \u05e9\u05dc\u05d5\u05dd, quoted \"notice\""
        self.assertEqual(self.run_import()[0]['text'], self.row['text'][1:])
        self.assertEqual(unescape("'ordinary"), "'ordinary")

    def test_empty_review_rejected(self):
        with self.assertRaises(ValueError):
            self.run_import([])

    def test_older_intake_requires_explicit_window(self):
        self.source = self.source.replace(b'2026-12-22', b'2026-02-22')
        self.row['received_at'] = '2026-02-22T10:00:00Z'
        self.row['source_sha256'] = hashlib.sha256(self.source).hexdigest()
        with self.assertRaises(ValueError):
            self.run_import()
        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader(); writer.writerow(self.row)
        result = validate(self.source, stream.getvalue(), 'fixture-reviewer', '2026-01-01T00:00:00Z')
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['split'], 'unassigned')


if __name__ == '__main__':
    unittest.main()
