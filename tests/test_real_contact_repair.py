import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from repair_real_contact_exclusions import redact_contact


class ContactRepairTests(unittest.TestCase):
    def test_credential_repeats_masked_without_changing_urgency(self):
        text='Your One-Time Security Key is FAKE1234\nEnter FAKE1234. You must change it immediately.'
        result,counts=redact_contact(text)
        self.assertNotIn('FAKE1234',result)
        self.assertEqual(counts['credential'],2)
        self.assertIn('must change it immediately',result)

    def test_dates_amounts_and_action_survive_contact_redaction(self):
        text='Please pay $120 by December 31, 2027 at 4:00 pm.\nCall +44 207 000 1234.\n123 Example Street\nLondon'
        result,counts=redact_contact(text)
        self.assertIn('Please pay $120 by December 31, 2027 at 4:00 pm.',result)
        self.assertNotIn('123 Example Street',result)
        self.assertNotIn('207 000 1234',result)
        self.assertGreater(counts['phone'],0)

    def test_access_codes_masked_without_removing_meeting_time(self):
        result,_=redact_contact('Meeting at 4:00 pm.\nHost Code (Host ONLY): 123456\nParticipant Code: 987654')
        self.assertNotIn('123456',result)
        self.assertNotIn('987654',result)
        self.assertIn('4:00 pm',result)


if __name__=='__main__':unittest.main()
