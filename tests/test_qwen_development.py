import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from evaluate_qwen_development import LABELS, choose_examples, messages_for, parse_label


class QwenEvaluationTests(unittest.TestCase):
    def test_exact_valid_labels(self):
        for label in LABELS:
            self.assertEqual(parse_label(json.dumps({'label':label})),label)

    def test_invalid_outputs_are_not_coerced(self):
        for raw in ['urgent', '```json\n{"label":"urgent"}\n```',
                    '{"label":"URGENT"}', '{"label":null}',
                    '{"label":"urgent","reason":"now"}', '[]']:
            with self.subTest(raw=raw): self.assertEqual(parse_label(raw),'invalid')

    def test_examples_are_fixed_one_per_class(self):
        rows=[dict(id=str(i),label=label) for i,label in enumerate(LABELS*2)]
        self.assertEqual([r['id'] for r in choose_examples(rows)],['0','1','2'])

    def test_target_label_not_in_prompt(self):
        row=dict(text='A fictional message.',label='secret_gold_label',id='private-id')
        prompt=json.dumps(messages_for(row,[]))
        self.assertNotIn('secret_gold_label',prompt)
        self.assertNotIn('private-id',prompt)
        self.assertEqual(len(messages_for(row,[])),2)


if __name__ == '__main__': unittest.main()
