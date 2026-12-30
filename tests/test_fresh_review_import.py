import csv
import hashlib
import io
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from import_fresh_real_review import FIELDS,validate,decode_cell


class FreshReviewImportTests(unittest.TestCase):
    def setUp(self):
        self.source=json.dumps(dict(id='fixture1',subject='Notice',text='A fictional notification.',received_at=None,
            annotation_status='awaiting_human_review',training_eligible=False,generation_input_allowed=False)).encode()
        self.row=dict(zip(FIELDS,['fixture1','unclear','true','Notice','Edited fictional text.','Timing unknown','',
                                   hashlib.sha256(self.source).hexdigest(),'Fixture reviewer','fresh_public_v1']))
    def run_import(self,rows=None):
        stream=io.StringIO();writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader()
        writer.writerows([self.row] if rows is None else rows)
        return validate(self.source,stream.getvalue().encode('utf-8-sig'))
    def test_partial_review_keeps_edits_and_does_not_approve_split(self):
        r=self.run_import()[0]
        self.assertEqual(r['text'],'Edited fictional text.');self.assertTrue(r['text_edited'])
        self.assertEqual(r['annotation_status'],'human_reviewed_pending_group_audit')
        self.assertTrue(r['human_label_provided']);self.assertFalse(r['human_approved'])
        self.assertIsNone(r['received_at']);self.assertEqual(r['split'],'unassigned')
        for k in ['training_eligible','generation_input_allowed','public_release_approved']:self.assertFalse(r[k])
    def test_unknown_duplicate_hash_and_metadata_tampering_rejected(self):
        for key,value in [('id','unknown'),('source_sha256','bad'),('review_schema','old'),('received_at','2027-01-01'),
                          ('privacy_checked','false'),('text',''),('note',''),('reviewer',''),('label','spam')]:
            with self.subTest(key=key),self.assertRaises(ValueError):self.run_import([dict(self.row,**{key:value})])
        with self.assertRaises(ValueError):self.run_import([self.row,self.row])
    def test_deferred_and_excluded_are_not_labels(self):
        for decision in ['hold','exclude']:
            r=self.run_import([dict(self.row,label=decision,privacy_checked='false')])[0]
            self.assertIsNone(r['label']);self.assertFalse(r['human_label_provided'])
    def test_formula_escape_preserves_ambiguous_edits(self):
        self.assertEqual(decode_cell("'=source",'=source'),('=source',False))
        self.assertEqual(decode_cell("'=literal","'=literal"),("'=literal",False))
        self.assertEqual(decode_cell("'=edited",'other'),("'=edited",True))
        r=self.run_import([dict(self.row,text="'=edited")])[0]
        self.assertEqual(r['csv_encoding_fields_needing_review'],['text'])
        self.assertEqual(r['raw_export_cells']['text'],"'=edited")
    def test_empty_export_rejected(self):
        with self.assertRaises(ValueError):self.run_import([])
    def test_multiline_unicode_and_csv_quotes_survive(self):
        text='Fictional Hebrew: שלום, "quoted"\nsecond line'
        self.assertEqual(self.run_import([dict(self.row,text=text)])[0]['text'],text)
    def test_source_must_be_pending_and_generation_forbidden(self):
        r=json.loads(self.source);r['generation_input_allowed']=True
        self.source=json.dumps(r).encode();self.row['source_sha256']=hashlib.sha256(self.source).hexdigest()
        with self.assertRaises(ValueError):self.run_import()


if __name__=='__main__':unittest.main()
