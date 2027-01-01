import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from intake_spamassassin_real import parse

class OfflineIntakeTests(unittest.TestCase):
    def test_date_is_not_promoted_to_receipt(self):
        raw=b'From: sender@example.org\r\nSubject: Task\r\nDate: Wed, 1 Jan 2025 10:00:00 +0000\r\nContent-Type: text/plain\r\n\r\nPlease return the required signed consent form immediately. The team needs your reply.'
        r=parse(raw,'easy_ham/00001.x','fixture')
        self.assertIsNone(r['received_at']);self.assertIsNotNone(r['source_sent_at'])
        self.assertIsNone(r['label']);self.assertFalse(r['training_eligible'])

    def test_html_only_rejected(self):
        raw=b'Content-Type: text/html\r\n\r\n<html><script>alert(1)</script><p>Please respond immediately to this required task.</p></html>'
        self.assertIsNone(parse(raw,'x','fixture'))

    def test_attachment_not_a_message_body(self):
        raw=b'Content-Type: text/plain\r\nContent-Disposition: attachment; filename="task.txt"\r\n\r\nPlease return this required document immediately to complete your request.'
        self.assertIsNone(parse(raw,'x','fixture'))

    def test_quoted_time_is_not_current_request(self):
        raw=b'Content-Type: text/plain\r\n\r\nThanks, I have completed everything and the request is now closed.\r\n> Please return the form immediately.'
        r=parse(raw,'x','fixture');self.assertEqual(r['sampling_stratum'],'other')

if __name__=='__main__':unittest.main()
