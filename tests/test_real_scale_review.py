import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from label_real_scale_pool import parse
from audit_real_scale_labels import flags
from record_remaining_desktop_review import load_decisions
from build_synthetic_extension_600 import generate
from action_policy import decide
from merge_real_scale_screen_parts import validate
from datetime import datetime,timedelta

class ReviewTests(unittest.TestCase):
    def test_inference_merge_rejects_gap_and_prompt_change(self):
        contract={k:'fixed' for k in ['candidate_sha256','model','revision','prompt_sha256','max_input_tokens','max_new_tokens','do_sample','seed']}
        rows=[dict(id='a'),dict(id='b')]
        self.assertEqual(validate(rows,[(contract,[rows[0]]),({**contract,'start_index':1},[rows[1]])]),rows)
        with self.assertRaises(ValueError):validate(rows,[(contract,[rows[0]]),({**contract,'start_index':2},[rows[1]])])
        with self.assertRaises(ValueError):validate(rows,[(contract,[rows[0]]),({**contract,'start_index':1,'prompt_sha256':'changed'},[rows[1]])])
    def item(self,**changes):
        row=dict(label='unclear',quality='usable',domain='work',language='en',reason='A task has no deadline.');row.update(changes);return json.dumps(row)
    def test_invalid_and_nonenglish_not_silently_accepted(self):
        for changes in [dict(label='null'),dict(language='other'),dict(quality='approved')]:
            with self.assertRaises(ValueError):parse(self.item(**changes))
    def test_hold_and_exclusion_are_not_keep(self):
        self.assertEqual(parse(self.item(quality='cancellation_hold'))['decision'],'hold')
        self.assertEqual(parse(self.item(quality='sensitive_private'))['decision'],'exclude')
    def test_annotation_gap_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp);(folder/'decisions_002_002.txt').write_text('N|work|Information only.\n')
            with self.assertRaises(ValueError):load_decisions(folder)
    def test_false_urgency_risk_flag(self):
        self.assertIn('urgent_without_explicit_immediate_phrase',flags(dict(text='Please pay the invoice.'),dict(label='urgent')))
    def test_synthetic_family_policy_and_provenance(self):
        rows=generate();self.assertEqual(len(rows),600);self.assertEqual(len({r['scenario_family'] for r in rows}),50)
        for r in rows:
            self.assertFalse(r['real_message_input']);self.assertFalse(r['training_eligible']);self.assertFalse(r['included_in_frozen_2400'])
            c=r['condition'];facts=dict(action_status='resolved' if c=='resolved' else 'required',received_at=r['received_at'],explicit_immediate=c=='immediate')
            if c in ['near_deadline','later_deadline']:
                facts['deadline_at']=(datetime.fromisoformat(r['received_at'])+timedelta(hours=24 if c=='near_deadline' else 96)).isoformat()
            elif c=='missing_receipt':facts['deadline_at']='2027-02-04T09:00:00+02:00'
            self.assertEqual(decide(facts),r['label'])
