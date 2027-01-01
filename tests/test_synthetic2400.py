import copy
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from audit_synthetic2400 import validate
from expand_synthetic_2400 import render

class ExpansionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=[]
        for arm in ['general','targeted']:
            cls.rows.extend(json.loads(s) for s in (ROOT/f'data/synthetic/matched2400_v1/{arm}.jsonl').read_text(encoding='utf-8').splitlines())

    def test_bundle(self): validate(self.rows)

    def test_wrong_label_rejected(self):
        values=copy.deepcopy(self.rows)
        r=next(r for r in values if 'authored_facts' in r)
        r['label']='unclear' if r['label']=='urgent' else 'urgent'
        with self.assertRaises(AssertionError):validate(values)

    def test_duplicate_rejected(self):
        values=copy.deepcopy(self.rows);values[1]['text']=values[0]['text']
        with self.assertRaises(AssertionError):validate(values)

    def test_human_approval_rejected(self):
        values=copy.deepcopy(self.rows);values[0]['human_approved']=True
        with self.assertRaises(AssertionError):validate(values)

    def test_render_all_specs_is_deterministic(self):
        specs=[json.loads(s) for s in (ROOT/'data/generated/final_v1/generation_specs.jsonl').read_text().splitlines()]
        for s in specs: self.assertEqual(render(s),render(s))

if __name__=='__main__':unittest.main()
