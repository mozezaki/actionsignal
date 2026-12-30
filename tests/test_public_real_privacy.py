import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from prepare_public_real_privacy import redact,prepare

class PublicRealPrivacyTests(unittest.TestCase):
    def test_deadlines_amounts_and_action_survive(self):
        text='Please pay $1,250.50 by 12:00 on 2001-10-30. Call (713) 555-1234 or mail test@example.org.'
        result,counts=redact(text)
        self.assertIn('Please pay $1,250.50 by 12:00 on 2001-10-30.',result)
        self.assertNotIn('test@example.org',result)
        self.assertNotIn('555-1234',result)
        self.assertEqual(counts,{'phone':1,'email':1})

    def test_booking_ticket_and_access_markers(self):
        result,counts=redact('BOOKING REF ABC123; TICKET: 005 7033101297; passcode is 26060#; FREQUENT FLYER XX123456')
        for value in ['ABC123','7033101297','26060#','XX123456']:self.assertNotIn(value,result)
        self.assertEqual(sum(counts.values()),4)
        result,counts=redact('RESERVATION NUMBER(S)  CO/ABC123')
        self.assertEqual(result,'RESERVATION NUMBER(S)  [BOOKING]')

    def test_redaction_never_grants_approval_or_changes_label(self):
        row={'id':'fixture','text':'Call 713-555-1234','subject':'Request','label':None,'received_at':None}
        revised,counts=prepare(row)
        self.assertEqual(row['text'],'Call 713-555-1234')
        self.assertIsNone(revised['label'])
        self.assertIsNone(revised['received_at'])
        for field in ('human_approved','public_release_approved','training_eligible','generation_input_allowed'):
            self.assertFalse(revised[field])

if __name__=='__main__':unittest.main()
