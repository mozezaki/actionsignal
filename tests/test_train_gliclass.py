import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from train_gliclass import LABELS, load_checked


class TrainingDataGuardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.train = self.rows('train')
        self.dev = self.rows('development')

    def rows(self, prefix):
        return [dict(id=f'{prefix}-{i}', text=f'{prefix} fictional message {i}',
                     template_group=f'{prefix}-family-{i}', label=label,
                     annotation_status='approved', reviewer='fixture reviewer', split=prefix)
                for i, label in enumerate(LABELS)]

    def load(self):
        paths = [self.root / name for name in ['train.jsonl', 'dev.jsonl']]
        for path, rows in zip(paths, [self.train, self.dev]):
            path.write_text('\n'.join(json.dumps(r) for r in rows), encoding='utf-8')
        return load_checked(*paths)

    def test_approved_disjoint_rows_load(self):
        self.assertEqual(self.load(), (self.train, self.dev))

    def test_unreviewed_data_rejected(self):
        for field, value in [('annotation_status', 'proposed'), ('reviewer', '')]:
            with self.subTest(field=field):
                original = self.train[0][field]
                self.train[0][field] = value
                with self.assertRaises(ValueError): self.load()
                self.train[0][field] = original

    def test_reserved_data_rejected_in_either_input(self):
        for rows in [self.train, self.dev]:
            for split in ['locked_test', 'holdout_candidate']:
                with self.subTest(split=split):
                    original = rows[0]['split']; rows[0]['split'] = split
                    with self.assertRaises(ValueError): self.load()
                    rows[0]['split'] = original

    def test_cross_partition_overlap_rejected(self):
        for field in ['id', 'text', 'template_group']:
            with self.subTest(field=field):
                original = self.dev[0][field]
                self.dev[0][field] = self.train[0][field]
                if field == 'text': self.dev[0][field] = '  ' + self.dev[0][field].upper() + '  '
                with self.assertRaises(ValueError): self.load()
                self.dev[0][field] = original

    def test_duplicate_rows_rejected(self):
        self.train.append(copy.deepcopy(self.train[0]))
        with self.assertRaises(ValueError): self.load()

    def test_missing_class_rejected(self):
        self.dev.pop()
        with self.assertRaises(ValueError): self.load()


if __name__ == '__main__': unittest.main()
