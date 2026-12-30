import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from evaluate_extraction_development import parse_facts
from action_policy import decide


class ExtractionTests(unittest.TestCase):
    def setUp(self):
        self.row=dict(text='Please pay by tomorrow at noon.',subject='Payment',received_at='2027-01-01T09:00:00+02:00')
        self.facts=dict(action_status='required',action_evidence='Please pay',deadline_at='2027-01-02T12:00:00+02:00',
                        deadline_evidence='tomorrow at noon',explicit_immediate=False,immediate_evidence=None,contradictory=False)

    def parse(self):return parse_facts(json.dumps(self.facts),self.row)

    def test_valid_fact_policy_and_host_receipt(self):
        facts=self.parse()
        self.assertEqual(facts['received_at'],self.row['received_at'])
        self.assertEqual(decide(facts),'urgent')

    def test_model_cannot_replace_receipt(self):
        self.facts['received_at']='2020-01-01T00:00:00Z'
        with self.assertRaisesRegex(ValueError,'wrong_fields'):self.parse()

    def test_paraphrased_evidence_rejected(self):
        self.facts['action_evidence']='Payment is required'
        with self.assertRaisesRegex(ValueError,'nonliteral_evidence'):self.parse()

    def test_unzoned_deadline_rejected(self):
        self.facts['deadline_at']='2027-01-02T12:00:00'
        with self.assertRaisesRegex(ValueError,'invalid_deadline'):self.parse()

    def test_string_boolean_rejected(self):
        self.facts['explicit_immediate']='false'
        with self.assertRaisesRegex(ValueError,'invalid_boolean'):self.parse()

    def test_missing_action_evidence_rejected(self):
        self.facts['action_evidence']=None
        with self.assertRaisesRegex(ValueError,'required_action_without_evidence'):self.parse()

    def test_missing_deadline_evidence_rejected(self):
        self.facts['deadline_evidence']=None
        with self.assertRaisesRegex(ValueError,'deadline_evidence_mismatch'):self.parse()

    def test_missing_immediate_evidence_rejected(self):
        self.facts['explicit_immediate']=True
        with self.assertRaisesRegex(ValueError,'immediate_evidence_mismatch'):self.parse()


if __name__=='__main__':unittest.main()
