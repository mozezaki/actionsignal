import sys
import unittest
import tempfile
import tarfile
import io
import hashlib
import json
import subprocess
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

    def test_archive_screen_preserves_exposure_and_deduplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);archive=root/'enron_mail_20150507.tar.gz'
            raw=b'Subject: Fixture request\nDate: Fri, 1 Dec 2000 10:00:00 -0800\n\nPlease submit the complete fixture request form by tomorrow afternoon.'
            member='maildir/fixture/inbox/1.'
            exposed=parse_message(raw,member)
            (root/'prefix_fit30.jsonl').write_text(json.dumps(exposed)+'\n',encoding='utf-8')
            with tarfile.open(archive,'w:gz') as tar:
                for name,data in [(member,raw),('maildir/second/inbox/2.',raw),('maildir/third/inbox/3.',raw.replace(b'request form',b'cost report'))]:
                    info=tarfile.TarInfo(name);info.size=len(data);tar.addfile(info,io.BytesIO(data))
            (root/'source_manifest.json').write_text(json.dumps({'url':'fixture','release':'fixture','sha256':hashlib.sha256(archive.read_bytes()).hexdigest()}),encoding='utf-8')
            command=[sys.executable,str(Path(__file__).resolve().parents[1]/'src/audit_enron_real.py'),'--source',str(root),'--out',str(root/'out')]
            subprocess.run(command,check=True,capture_output=True,text=True)
            summary=json.loads((root/'out/summary.json').read_text())
            self.assertEqual(summary['sampled_rows'],2)
            self.assertEqual(summary['counters']['exact_body_duplicates_removed'],1)
            self.assertEqual(summary['sampled_development_exposed'],1)
            rows=[json.loads(line) for line in (root/'out/screening_candidates.jsonl').read_text().splitlines()]
            self.assertTrue(all(row['label'] is None and not row['training_eligible'] and row['received_at'] is None for row in rows))
            self.assertNotEqual(subprocess.run(command,capture_output=True).returncode,0)

if __name__=='__main__':unittest.main()
