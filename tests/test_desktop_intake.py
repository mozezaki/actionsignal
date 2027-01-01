import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from audit_downloaded_message_sources import sql_rows

class SqlLiteralTests(unittest.TestCase):
    def test_quoted_punctuation_and_escapes(self):
        values=["'hello, (there); don\\'t\\nstop'",'NULL']+['0']*17
        rows=list(sql_rows('INSERT INTO `new_sms_download` VALUES ('+','.join(values)+');'))
        self.assertEqual(rows[0][0],"hello, (there); don't\nstop")
        self.assertIsNone(rows[0][1])
    def test_expression_is_rejected(self):
        with self.assertRaises(ValueError):
            list(sql_rows('INSERT INTO `new_sms_download` VALUES (evil(),'+','.join(['0']*18)+');'))
    def test_wrong_schema_is_rejected(self):
        with self.assertRaises(ValueError):
            list(sql_rows('INSERT INTO `new_sms_download` VALUES (1,2);'))
