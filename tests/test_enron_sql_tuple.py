import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from match_sappelli_enron import parse_tuple


class SQLTupleTests(unittest.TestCase):
    def test_quotes_separators_and_escapes(self):
        self.assertEqual(parse_tuple(" (42,'it''s, safe','line\\nnext',NULL,'\\\\path');\n"),
                         [42,"it's, safe",'line\nnext',None,'\\path'])

    def test_refuses_expressions_and_bad_strings(self):
        for line in ["(1,NOW());", "(1,'unclosed);", "(1,'bad\\q');", "INSERT INTO something;"]:
            with self.assertRaises(ValueError):parse_tuple(line)

    def test_quoted_null_is_text(self):
        self.assertEqual(parse_tuple("(1,'NULL',NULL),"),[1,'NULL',None])
