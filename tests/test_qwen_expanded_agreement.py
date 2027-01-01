import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from run_qwen_expanded_agreement import decode_result


class QwenExpandedParsingTests(unittest.TestCase):
    def test_direct_invalid_output_is_not_repaired_to_unclear(self):
        label,facts,error=decode_result('qwen3_zero','Probably urgent',{'text':'Fixture'})
        self.assertEqual(label,'invalid');self.assertIsNone(facts);self.assertIsNotNone(error)

    def test_extraction_preserves_missing_receipt_and_literal_evidence(self):
        row=dict(text='Please pay the invoice.',received_at=None)
        facts=dict(action_status='required',action_evidence='Please pay',deadline_at=None,deadline_evidence=None,
                   explicit_immediate=False,immediate_evidence=None,contradictory=False)
        label,parsed,error=decode_result('qwen3_extract',json.dumps(facts),row)
        self.assertEqual(label,'unclear');self.assertIsNone(parsed['received_at']);self.assertIsNone(error)
        facts['action_evidence']='Pay immediately'
        label,parsed,error=decode_result('qwen3_extract',json.dumps(facts),row)
        self.assertEqual(label,'invalid');self.assertEqual(error,'nonliteral_evidence')


if __name__=='__main__':unittest.main()
