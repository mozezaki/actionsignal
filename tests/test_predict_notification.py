import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from predict_notification import read_notification


class InferenceInputTests(unittest.TestCase):
    def read(self, row):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'input.json'
            path.write_text(json.dumps(row, ensure_ascii=False),encoding='utf-8-sig')
            return read_notification(path)

    def test_hebrew_unknown_receipt(self):
        row={'text':'התשלום התקבל. אין צורך בפעולה נוספת.','received_at':None}
        self.assertEqual(self.read(row),row)

    def test_timezone_required_for_supplied_receipt(self):
        with self.assertRaises(ValueError):
            self.read({'text':'Notice','received_at':'2027-01-01T10:00:00'})

    def test_label_metadata_is_not_an_input_field(self):
        with self.assertRaises(ValueError):
            self.read({'text':'Notice','label':'urgent'})

    def test_empty_message_rejected(self):
        with self.assertRaises(ValueError):self.read({'text':' '})
