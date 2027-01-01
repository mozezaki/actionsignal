"""Review provenance checks using fictional fixtures only."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ReviewBatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'src').mkdir()
        (self.root / 'results').mkdir()
        for name in ['review_real_inventory_batch.py', 'record_remaining_desktop_review.py']:
            (self.root / 'src' / name).write_bytes((ROOT / 'src' / name).read_bytes())
        self.input = self.root / 'input.jsonl'
        rows = [dict(id=str(i), source='NUS English 2015 XML', label='non_urgent',
                     label_origin='local_model_suggestion', text='Fictional fixture '+str(i))
                for i in range(3)]
        self.input.write_text(''.join(json.dumps(r)+'\n' for r in rows), encoding='utf-8')
        self.out = self.root / 'batch'

    def run_batch(self, mode):
        return subprocess.run([sys.executable, str(self.root / 'src/review_real_inventory_batch.py'),
                               mode, '--input', str(self.input), '--out', str(self.out),
                               '--batch-id', 'fixture'], capture_output=True, text=True)

    def test_record_preserves_input_and_blocks_gold_promotion(self):
        before = self.input.read_bytes()
        self.assertEqual(self.run_batch('prepare').returncode, 0)
        (self.out / 'decisions_001_003.txt').write_text(
            'U|work|Explicit immediate request.\nN|work|Completed action.\nH|work|Policy unresolved.\n', encoding='utf-8')
        result = self.run_batch('record')
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = [json.loads(s) for s in (self.out / 'updated_inventory.jsonl').read_text().splitlines()]
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertTrue(row['assistant_semantic_review'])
            self.assertEqual(row['review_status'], 'assistant_reviewed_development_only')
            for key in ['human_approved', 'training_eligible', 'final_test_eligible',
                        'generation_input_allowed', 'public_release_approved', 'independent_human_gold']:
                self.assertFalse(row[key])
        self.assertEqual(self.input.read_bytes(), before)
        self.assertNotEqual(self.run_batch('record').returncode, 0)

    def test_changed_input_and_missing_decisions_are_rejected(self):
        self.assertEqual(self.run_batch('prepare').returncode, 0)
        self.assertNotEqual(self.run_batch('record').returncode, 0)
        self.assertFalse((self.out / 'updated_inventory.jsonl').exists())
        self.input.write_text(self.input.read_text()+'\n', encoding='utf-8')
        result = self.run_batch('record')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Input changed', result.stderr)

    def test_duplicate_ids_are_rejected(self):
        line = self.input.read_text().splitlines()[0]
        self.input.write_text(line+'\n'+line+'\n', encoding='utf-8')
        result = self.run_batch('prepare')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Duplicate input ids', result.stderr)


if __name__ == '__main__':
    unittest.main()
