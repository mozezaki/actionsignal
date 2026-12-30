import csv
import hashlib
import io
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from audit_email_candidates import FIELDS as SOURCE_FIELDS
from import_dot_email_review import FIELDS, validate


def encode(fields,rows):
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields)
    writer.writeheader();writer.writerows(rows);return stream.getvalue().encode('utf-8-sig')


class DotReviewImportTests(unittest.TestCase):
    def setUp(self):
        source=dict.fromkeys(SOURCE_FIELDS,'');source.update(id='fixture1',source_type='email',language='he',
            subject='Fixture',text='Fictional message\nSecond line',received_at='2026-01-01T12:00:00Z',
            suggested_label='urgent',label_reason='AI suggestion',review_status='ai_suggested_pending_human_review',
            split='unassigned',training_allowed='false',generation_allowed='false')
        self.source=encode(SOURCE_FIELDS,[source]);self.row=dict.fromkeys(FIELDS,'')
        self.row.update(id='fixture1',label='unclear',privacy_checked='true',subject='Fixture',text=source['text'],
            note='Deadline ambiguous',source_sha256=hashlib.sha256(self.source).hexdigest(),reviewer='Fixture reviewer',review_schema='dot_email_v1')
    def parse(self,**changes):return validate(self.source,encode(FIELDS,[dict(self.row,**changes)]))[0]
    def test_no_source_timestamp_or_approval_promotion(self):
        r=self.parse();self.assertIsNone(r['received_at']);self.assertEqual(r['source_suggested_label'],'urgent')
        self.assertEqual(r['label'],'unclear');self.assertFalse(r['human_approved']);self.assertFalse(r['training_eligible'])
        self.assertEqual(r['split'],'unassigned')
    def test_timestamp_requires_evidence_and_timezone(self):
        for changes in [dict(received_at='2026-01-01T12:00:00Z'),dict(received_at='2026-01-01T12:00:00',receipt_evidence='Checked')]:
            with self.assertRaises(ValueError):self.parse(**changes)
        r=self.parse(received_at='2026-01-01T12:00:00+02:00',receipt_evidence='Checked receipt metadata')
        self.assertEqual(r['receipt_verification_status'],'human_self_reported_pending_evidence_audit')
    def test_hash_id_and_privacy_guards(self):
        for changes in [dict(source_sha256='wrong'),dict(id='unknown'),dict(privacy_checked='false')]:
            with self.assertRaises(ValueError):self.parse(**changes)
    def test_hold_and_edit_preserved(self):
        r=self.parse(label='hold',privacy_checked='false',text='Edited fixture')
        self.assertIsNone(r['label']);self.assertTrue(r['text_edited']);self.assertEqual(r['text'],'Edited fixture')
    def test_duplicate_and_empty_exports_rejected(self):
        for rows in [[],[self.row,self.row]]:
            with self.assertRaises(ValueError):validate(self.source,encode(FIELDS,rows))


if __name__=='__main__':unittest.main()
