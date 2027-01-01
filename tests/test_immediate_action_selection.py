"""Candidate screening must not confuse quoted history with current requests."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from prepare_immediate_action_candidates import current_part, priority


class ImmediateSelectionTests(unittest.TestCase):
    def test_quote_and_subject_alone_do_not_qualify(self):
        self.assertEqual(priority(dict(subject='URGENT', text='The report is complete.')), 0)
        self.assertEqual(priority(dict(text='Completed, thanks.\n-----Original Message-----\nPlease reply ASAP.')), 0)
        self.assertEqual(priority(dict(text='Confirmed.\nFrom: Example\nPlease send immediately.')), 0)

    def test_live_request_qualifies_as_candidate_only(self):
        row = dict(text='Please call me immediately about the delivery.')
        self.assertEqual(priority(row), 2)
        self.assertNotIn('label', row)
        self.assertEqual(current_part(row['text']), row['text'])

    def test_urgent_keyword_without_action_is_insufficient(self):
        self.assertEqual(priority(dict(text='The urgent situation was resolved.')), 0)
        self.assertEqual(priority(dict(text='Please check the schedule.')), 0)


if __name__ == '__main__':
    unittest.main()
