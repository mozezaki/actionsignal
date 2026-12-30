import csv
import io
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from audit_sappelli_annotations import audit


class SappelliAuditTests(unittest.TestCase):
    def fixture(self):
        header=['Id1','REA1','REA2','NumTA1','NumTA2']+[f'T{n}TA{a}' for n in (1,2,3) for a in (1,2)]+['','']
        stream=io.StringIO();writer=csv.writer(stream,delimiter=';');writer.writerow(header)
        for source_id in ['1','1','2']:
            writer.writerow([source_id,'immediate reply','immediate reply','comment','1']+['']*8)
        return stream.getvalue().encode()

    def test_repeated_ids_and_invalid_counts_not_promoted(self):
        report=audit(self.fixture())
        self.assertEqual(report['source_rows'],3)
        self.assertEqual(report['rows_with_repeated_id'],2)
        self.assertEqual(report['non_repeated_id_rows']['both_immediate_reply'],1)
        self.assertEqual(report['all_rows']['invalid_task_count_cells']['A1'],3)
        self.assertEqual(report['accepted_urgency_labels'],0)
        self.assertFalse(report['training_eligible'])

    def test_malformed_width_fails(self):
        with self.assertRaises(ValueError):audit(self.fixture()+b'3;broken\n')
