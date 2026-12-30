import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from action_policy import decide
class PolicyTests(unittest.TestCase):
    def test_clock_changes_label_for_same_deadline(self):
        base=dict(action_status='required',deadline_at='2027-01-04T12:00:00+02:00')
        self.assertEqual(decide(dict(base,received_at='2027-01-01T12:00:00+02:00')),'non_urgent')
        self.assertEqual(decide(dict(base,received_at='2027-01-03T12:00:00+02:00')),'urgent')
    def test_optionality_overrides_immediacy(self):
        self.assertEqual(decide(dict(action_status='optional',explicit_immediate=True)),'non_urgent')
    def test_missing_deadline_is_not_negative(self):
        self.assertEqual(decide(dict(action_status='required')),'unclear')
    def test_exact_boundary(self):
        self.assertEqual(decide(dict(action_status='required',received_at='2027-01-01T10:00:00Z',deadline_at='2027-01-03T12:00:00+02:00')),'urgent')
    def test_naive_dates_rejected(self):
        self.assertEqual(decide(dict(action_status='required',received_at='2027-01-01T10:00:00',deadline_at='2027-01-02T10:00:00')),'unclear')
    def test_past_deadline_needs_context(self):
        self.assertEqual(decide(dict(action_status='required',received_at='2027-01-03T10:00:00Z',deadline_at='2027-01-02T10:00:00Z')),'unclear')
    def test_asap_required(self):
        self.assertEqual(decide(dict(action_status='required',explicit_immediate=True)),'urgent')
    def test_conflicting_facts(self):
        self.assertEqual(decide(dict(action_status='required',explicit_immediate=True,contradictory=True)),'unclear')
if __name__=='__main__':unittest.main()
