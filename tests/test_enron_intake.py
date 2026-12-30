import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from audit_enron_real import parse_message,normalized_key

class EnronIntakeTests(unittest.TestCase):
    def test_sent_time_is_never_receipt_or_urgency(self):
        raw=b'Subject: Form request\nDate: Fri, 1 Dec 2000 10:00:00 -0800\nContent-Type: text/plain\n\nPlease submit the complete request form by tomorrow afternoon.'
        row=parse_message(raw,'maildir/fixture/inbox/1.')
        self.assertEqual(row['source_sent_at'],'2000-12-01T10:00:00-08:00')
        self.assertIsNone(row['received_at'])
        self.assertIsNone(row['label'])
        self.assertFalse(row['training_eligible'])
        self.assertFalse(row['generation_input_allowed'])
        self.assertEqual(row['source_mailbox'],'fixture')
        self.assertEqual(row['sampling_stratum'],'action_and_time')

    def test_long_messages_are_excluded_not_silently_truncated(self):
        self.assertIsNone(parse_message(b'Subject: test\n\n'+b'x'*4001,'maildir/fixture/1.'))

    def test_malformed_date_remains_missing(self):
        row=parse_message(b'Date: invalid\n\nThis is an informational message without any date metadata.','maildir/fixture/1.')
        self.assertIsNone(row['source_sent_at'])

    def test_dedup_normalizes_case_and_whitespace(self):
        self.assertEqual(normalized_key('Please SEND\n form'),normalized_key('please send form'))

if __name__=='__main__':unittest.main()
