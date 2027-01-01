import json
import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from evaluate_whitespace_parser_ablation import parse_whitespace_facts


class WhitespaceParserTests(unittest.TestCase):
    def facts(self, **changes):
        f=dict(action_status='required',action_evidence='submit today',deadline_at=None,
               deadline_evidence=None,explicit_immediate=False,immediate_evidence=None,contradictory=False)
        f.update(changes)
        return json.dumps(f)

    def test_line_breaks_and_receipt_preserved(self):
        row=dict(text='Please submit\n today.',subject='',received_at='2027-01-01T10:00:00+02:00')
        result=parse_whitespace_facts(self.facts(),row)
        self.assertEqual(result['received_at'],row['received_at'])
        self.assertEqual(row['text'],'Please submit\n today.')

    def test_case_and_paraphrase_still_rejected(self):
        for text in ['SUBMIT TODAY','Send it immediately.']:
            with self.assertRaisesRegex(ValueError,'nonliteral_evidence'):
                parse_whitespace_facts(self.facts(),dict(text=text))

    def test_other_validation_still_runs(self):
        with self.assertRaisesRegex(ValueError,'invalid_deadline'):
            parse_whitespace_facts(self.facts(deadline_at='2027-01-02'),dict(text='submit\n today'))
        with self.assertRaisesRegex(ValueError,'invalid_boolean'):
            parse_whitespace_facts(self.facts(explicit_immediate='true'),dict(text='submit today'))
        with self.assertRaisesRegex(ValueError,'invalid_json'):
            parse_whitespace_facts('bad json',dict(text='submit today'))


if __name__=='__main__':
    unittest.main()
