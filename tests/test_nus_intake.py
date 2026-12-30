import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from audit_nus_real import country_allowed, normalize, apply_exposure, normalized_body_hash

class NusIntakeTests(unittest.TestCase):
    def test_exposure_follows_id_and_duplicate_body_without_approval(self):
        rows = [dict(id='seen', text='changed body', label=None, training_eligible=False),
                dict(id='new-id', text='  PLEASE\n PAY Today ', label=None, training_eligible=False),
                dict(id='unseen', text='different', label=None, training_eligible=False)]
        ledger = [dict(id='seen', body_sha256=normalized_body_hash('Please pay today'))]
        apply_exposure(rows, ledger)
        self.assertEqual([r['development_exposed'] for r in rows], [True, True, False])
        self.assertTrue(all(r['label'] is None and not r['training_eligible'] for r in rows))

    def test_country_exclusion_handles_case_and_missing(self):
        for value in [None,'','unknown',' India ','INDIA','india','IN']:
            self.assertFalse(country_allowed(value))
        self.assertTrue(country_allowed('Singapore'))

    def test_source_timestamp_is_not_receipt_or_label(self):
        x=ET.fromstring('<message id="1"><text>Please submit today</text><source><userProfile><country>SG</country><userID>2</userID></userProfile></source><messageProfile time="2011.01.01 12:00"/></message>')
        r=normalize(x,'revision')
        self.assertEqual(r['source_message_time'],'2011.01.01 12:00')
        self.assertIsNone(r['received_at'])
        self.assertIsNone(r['label'])
        self.assertFalse(r['training_eligible'])
        self.assertFalse(r['generation_input_allowed'])
        self.assertTrue(r['keyword_action_match'])
        self.assertTrue(r['keyword_time_match'])

if __name__=='__main__': unittest.main()
