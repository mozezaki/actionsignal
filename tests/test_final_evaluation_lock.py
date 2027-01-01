import hashlib
import json
import sys
import subprocess
import unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from check_final_evaluation_lock import validate_evaluation_rows,validate_lock,checked_artifact,GATES


class FinalGateTests(unittest.TestCase):
    def row(self,**changes):
        result=dict(id='invented-fixture',text='An invented fixture message.',label='unclear',reviewer_type='human',human_label_provided=True,
            reviewer='Fixture reviewer',review_note='Invented review fixture, not an actual human decision.',
            privacy_checked=True,family_audit_passed=True,scope_audit_passed=True,receipt_audit_passed=True,
            evaluation_approved=True,independent_test_hold=False,development_exposed=False,
            training_eligible=False,generation_input_allowed=False,split='test',content_origin='real',
            context_origin='observed_or_unknown',received_at=None,receipt_time_verified=False,split_group='fixture-family')
        result.update(changes);return result

    def check(self,row,forbidden=None):
        return validate_evaluation_rows([row],split='test',forbidden_groups=forbidden or set())

    def test_unknown_time_allowed_without_fabrication(self):
        self.assertEqual(self.check(self.row())[1],{'fixture-family'})
        self.assertEqual(self.check(self.row(label='urgent'))[0],{'invented-fixture'})

    def test_ai_labels_and_simulated_context_rejected(self):
        for changes in [dict(reviewer_type='assistant'),dict(human_label_provided=False),
                        dict(context_origin='simulated'),dict(content_origin='synthetic')]:
            with self.assertRaises(ValueError):self.check(self.row(**changes))

    def test_receipt_requires_zoned_observation_evidence(self):
        for changes in [dict(received_at='2027-01-01T10:00:00Z'),
                        dict(received_at='2027-01-01',receipt_time_verified=True,receipt_evidence_ref='fixture'),
                        dict(receipt_time_verified=True)]:
            with self.assertRaises(ValueError):self.check(self.row(**changes))
        self.check(self.row(received_at='2027-01-01T10:00:00+02:00',receipt_time_verified=True,receipt_evidence_ref='fixture'))

    def test_hold_overlap_or_approval_gap_rejected(self):
        for changes in [dict(independent_test_hold=True),dict(development_exposed=True),
                        dict(privacy_checked=False),dict(evaluation_approved=False),dict(training_eligible=True)]:
            with self.assertRaises(ValueError):self.check(self.row(**changes))
        with self.assertRaises(ValueError):self.check(self.row(),{'fixture-family'})

    def test_duplicate_empty_and_wrong_split_rejected(self):
        with self.assertRaises(ValueError):validate_evaluation_rows([],split='test',forbidden_groups=set())
        with self.assertRaises(ValueError):validate_evaluation_rows([self.row(),self.row()],split='test',forbidden_groups=set())
        with self.assertRaises(ValueError):self.check(self.row(split='validation'))

    def test_pending_lock_cannot_read_artifacts(self):
        with self.assertRaisesRegex(ValueError,'final_data_lock_not_complete'):
            validate_lock(dict(status='pending',artifacts={'anything':dict(path='missing')}),Path.cwd())

    def test_pending_cli_returns_blocked_without_model_execution(self):
        root=Path(__file__).resolve().parents[1]
        result=subprocess.run([sys.executable,str(root/'src/check_final_evaluation_lock.py'),
            '--manifest',str(root/'config/final_evaluation_pending.json')],capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertEqual(json.loads(result.stdout),dict(status='blocked',reason='final_data_lock_not_complete',models_executed=0))

    def test_missing_hash_and_outside_path_rejected(self):
        with self.assertRaises(ValueError):checked_artifact(Path.cwd(),dict(path='fixture',sha256='pending'))
        with self.assertRaisesRegex(ValueError,'artifact_outside_project'):
            checked_artifact(Path.cwd(),dict(path='../outside.json',sha256='0'*64))

    def test_real_artifact_digest_checked(self):
        path=Path(__file__);raw=path.read_bytes()
        self.assertEqual(checked_artifact(path.parent,dict(path=path.name,sha256=hashlib.sha256(raw).hexdigest())),raw)
        with self.assertRaisesRegex(ValueError,'artifact_hash_mismatch'):
            checked_artifact(path.parent,dict(path=path.name,sha256='0'*64))

    def test_complete_recorded_fixture_and_cross_split_overlap(self):
        names=['human_review','policy','privacy_audit','family_audit','receipt_audit','model_prompt_lock','training_manifest','exposed_group_ledger']
        artifacts={n:dict(path=n) for n in names}
        payload={n:b'{}' for n in names}
        payload['exposed_group_ledger']=json.dumps(dict(training_groups=['train-family'],development_groups=['seen-family'])).encode()
        payload['test']=json.dumps(self.row()).encode()
        manifest=dict(schema_version=1,status='locked',gates={g:True for g in GATES},evaluation_scope='exploratory_human_reviewed',
                      artifacts=artifacts,evaluation_splits={'test':dict(path='test',rows=1)})
        with patch('check_final_evaluation_lock.checked_artifact',side_effect=lambda root,d:payload[d['path']]):
            result=validate_lock(manifest,Path.cwd());self.assertEqual(result['models_executed'],0)
            self.assertFalse(result['semantic_independence_certified_by_this_script'])
            manifest.update(evaluation_scope='independent_final',independence_audit_ref='family_audit')
            with self.assertRaisesRegex(ValueError,'sample_targets_unmet'):
                validate_lock(manifest,Path.cwd())
            manifest['evaluation_scope']='exploratory_human_reviewed'
            payload['validation']=json.dumps(self.row(id='second-fixture',split='validation')).encode()
            manifest['evaluation_splits']['validation']=dict(path='validation',rows=1)
            with self.assertRaisesRegex(ValueError,'group_overlap'):
                validate_lock(manifest,Path.cwd())


if __name__=='__main__':unittest.main()
