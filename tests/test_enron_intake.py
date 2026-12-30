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
from audit_enron_real import parse_message,normalized_key,partial_end,was_exposed

class EnronIntakeTests(unittest.TestCase):
    def test_message_id_exposure_survives_changed_body_and_path(self):
        raw=b'Message-ID: <fixture@example.invalid>\nSubject: Revised fixture\n\nThis revised wording still belongs to the already viewed source message.'
        row=parse_message(raw,'maildir/other/inbox/99.')
        self.assertEqual(row['source_message_id'],'<fixture@example.invalid>')
        self.assertTrue(was_exposed(row,set(),set(),set(),{'<fixture@example.invalid>'}))
        self.assertFalse(was_exposed(dict(row,source_message_id=None),set(),set(),set(),{None}))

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

    def test_only_expected_partial_end_is_tolerated(self):
        self.assertTrue(partial_end(EOFError()))
        self.assertTrue(partial_end(tarfile.ReadError('unexpected end of data')))
        self.assertFalse(partial_end(tarfile.ReadError('bad checksum')))
        self.assertFalse(partial_end(ValueError('unexpected end of data')))

    def test_archive_screen_preserves_exposure_and_deduplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);archive=root/'enron_mail_20150507.tar.gz'
            raw=b'Subject: Fixture request\nDate: Fri, 1 Dec 2000 10:00:00 -0800\n\nPlease submit the complete fixture request form by tomorrow afternoon.'
            member='maildir/fixture/inbox/1.'
            exposed=parse_message(raw,member)
            (root/'prefix_fit30.jsonl').write_text(json.dumps(exposed)+'\n',encoding='utf-8')
            later=parse_message(raw.replace(b'request form',b'cost report'),'maildir/third/inbox/3.')
            (root/'development_exposure.jsonl').write_text(json.dumps({'id':'different-source-id','body_sha256':normalized_key(later['text'])})+'\n',encoding='utf-8')
            (root/'cross_release.jsonl').write_text(json.dumps({'id':'old-release-id','source_message_id':'<old-release@example.invalid>'})+'\n',encoding='utf-8')
            cross_raw=b'Message-ID: <old-release@example.invalid>\nSubject: Cross release fixture\n\nThis wording differs from the previously reviewed old-release version.'
            with tarfile.open(archive,'w:gz') as tar:
                for name,data in [(member,raw),('maildir/second/inbox/2.',raw),('maildir/third/inbox/3.',raw.replace(b'request form',b'cost report')),('maildir/fourth/inbox/4.',cross_raw)]:
                    info=tarfile.TarInfo(name);info.size=len(data);tar.addfile(info,io.BytesIO(data))
            (root/'source_manifest.json').write_text(json.dumps({'url':'fixture','release':'fixture','sha256':hashlib.sha256(archive.read_bytes()).hexdigest()}),encoding='utf-8')
            command=[sys.executable,str(Path(__file__).resolve().parents[1]/'src/audit_enron_real.py'),'--source',str(root),'--out',str(root/'out'),'--cross-release-exposure-manifest',str(root/'cross_release.jsonl')]
            subprocess.run(command,check=True,capture_output=True,text=True)
            summary=json.loads((root/'out/summary.json').read_text())
            self.assertEqual(summary['sampled_rows'],3)
            self.assertEqual(summary['counters']['exact_body_duplicates_removed'],1)
            self.assertEqual(summary['sampled_development_exposed'],3)
            self.assertEqual(summary['cross_release_exposure_rows'],1)
            self.assertIsNotNone(summary['additional_exposure_manifest_sha256'])
            rows=[json.loads(line) for line in (root/'out/screening_candidates.jsonl').read_text().splitlines()]
            self.assertTrue(all(row['label'] is None and not row['training_eligible'] and row['received_at'] is None for row in rows))
            self.assertNotEqual(subprocess.run(command,capture_output=True).returncode,0)

    def test_incomplete_manifest_requires_explicit_flag(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/'source_manifest.json').write_text(json.dumps({'incomplete':True}),encoding='utf-8')
            command=[sys.executable,str(Path(__file__).resolve().parents[1]/'src/audit_enron_real.py'),'--source',str(root),'--out',str(root/'out')]
            result=subprocess.run(command,capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertIn('Partial source requires --allow-incomplete',result.stderr)
            self.assertFalse((root/'out').exists())

if __name__=='__main__':unittest.main()
