import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from evaluate_receipt_ablation import masked_row


class ReceiptMaskingTests(unittest.TestCase):
    def test_only_receipt_changes_without_mutating_source_or_gold(self):
        row=dict(id='fixture',received_at='2026-12-30T09:00:00+02:00',text='Required by 31 December.',label='urgent')
        masked=masked_row(row)
        self.assertIsNone(masked['received_at'])
        self.assertEqual(row['received_at'],'2026-12-30T09:00:00+02:00')
        self.assertEqual({k:v for k,v in row.items() if k!='received_at'},
                         {k:v for k,v in masked.items() if k!='received_at'})


if __name__=='__main__':unittest.main()
