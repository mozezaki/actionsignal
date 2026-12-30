import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from audit_nus_real import country_allowed, normalize

class NusIntakeTests(unittest.TestCase):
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
