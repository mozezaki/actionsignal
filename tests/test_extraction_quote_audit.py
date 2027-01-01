import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from audit_qwen_extraction_failures import quote_difference, classify_rejected_quotes


class QuoteAuditTests(unittest.TestCase):
    def test_literal_and_absent_evidence(self):
        self.assertEqual(quote_difference('submit today', ['Please submit today.']), 'strict_match')
        self.assertEqual(quote_difference(None, ['No action needed.']), 'strict_match')

    def test_whitespace_changes_only(self):
        self.assertEqual(quote_difference('submit today', ['Please submit\n  today.']), 'whitespace_only')
        self.assertEqual(quote_difference('submit today', ['Please submittoday.']), 'not_matched_after_normalization')

    def test_unicode_and_case_are_separate(self):
        self.assertEqual(quote_difference('FILE', ['File this.']), 'unicode_or_case_normalization')
        self.assertEqual(quote_difference('fee', ['Pay the ｆｅｅ.']), 'unicode_or_case_normalization')

    def test_no_paraphrase_or_subject_body_join(self):
        self.assertEqual(quote_difference('pay immediately', ['Payment due today.']), 'not_matched_after_normalization')
        self.assertEqual(quote_difference('submit today', ['Please submit', 'today']), 'not_matched_after_normalization')
        for value in ['', '   ', 42]:
            self.assertEqual(quote_difference(value, ['text']), 'not_matched_after_normalization')

    def test_worst_field_determines_row_category(self):
        facts=dict(action_evidence='submit today', deadline_evidence='next Monday', immediate_evidence=None)
        category, fields=classify_rejected_quotes(facts, dict(subject='',text='Please submit\n today.'))
        self.assertEqual(category, 'not_matched_after_normalization')
        self.assertEqual(fields['action_evidence'], 'whitespace_only')

    def test_already_valid_row_is_not_a_rejection(self):
        with self.assertRaises(ValueError):
            classify_rejected_quotes(dict(action_evidence='submit',deadline_evidence=None,immediate_evidence=None),dict(text='submit today'))


if __name__ == '__main__':
    unittest.main()
