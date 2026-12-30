from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from audit_final_families import audit,normalize


def row(id,text,subject='Different',split='unassigned'):
    return dict(id=id,text=text,subject=subject,split=split,received_at='2026-12-30T09:00:00Z')


class FamilyAuditTests(unittest.TestCase):
    def test_normalization_retains_hebrew(self):
        self.assertEqual(normalize(' שלום  123 ',True),'שלום #')

    def test_exact_overlap_is_linked_but_not_assigned(self):
        private,summary=audit({'historical_development':[row('old','Same fictional message')],
                               'reviewed_recent':[row('new','SAME  fictional message')]})
        self.assertEqual(summary['pending_rows_linked_to_seen_development'],1)
        self.assertEqual(private['pending'][0]['split'],'unassigned')
        self.assertFalse(private['pending'][0]['training_eligible'])

    def test_variable_masking_links_template_variants(self):
        _,summary=audit({'historical_development':[row('old','Please pay invoice 123 by the date shown on your attached bill.','old subject')],
                         'reviewed_recent':[row('new','Please pay invoice 456 by the date shown on your attached bill.','new subject')]})
        self.assertEqual(summary['pending_rows_linked_to_seen_development'],1)

    def test_reserved_data_rejected(self):
        with self.assertRaises(ValueError):audit({'reviewed_recent':[row('a','Fixture','Subject','locked_test')]})

    def test_unrelated_row_is_unassigned_not_independent(self):
        private,summary=audit({'historical_development':[row('old','AAAAAAAAAAA','AAAA')],
                               'reviewed_recent':[row('new','BBBBBBBBBBB','BBBB')]})
        self.assertEqual(summary['pending_rows_linked_to_seen_development'],0)
        self.assertIsNone(private['groups'][-1]['split_assignment'])
        self.assertFalse(private['groups'][-1]['human_family_confirmed'])

    def test_privacy_flags_do_not_change_labels(self):
        item=row('a','Contact fictional@example.com with code 123456789.');item['label']='unclear'
        _,summary=audit({'reviewed_recent':[item]})
        self.assertEqual(summary['pending_rows_with_screening_flags'],1)
        self.assertEqual(item['label'],'unclear')

    def test_empty_subjects_do_not_create_links(self):
        private,_=audit({'reviewed_recent':[row('a','Alpha',''),row('b','Beta','')]})
        self.assertEqual(len(private['groups']),2)


if __name__=='__main__':unittest.main()
