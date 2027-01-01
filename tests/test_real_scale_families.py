import contextlib,io,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import audit_real_scale_families as audit

class FamilyAuditTests(unittest.TestCase):
    def test_partial_block_does_not_treat_reserved_rows_as_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);pool=root/'pool';pool.mkdir();(root/'results').mkdir()
            reserved=root/'data/private/fresh_public_review_v1';reserved.mkdir(parents=True)
            rows=[dict(id='fictional-a',text='Please pay invoice 123.',source_group='a'),dict(id='fictional-b',text='Please pay invoice 456.',source_group='b'),dict(id='fictional-c',text='The fictional weather bulletin is available.',source_group='c')]
            (pool/'candidates.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows),encoding='utf-8')
            (reserved/'candidates.jsonl').write_text(json.dumps(dict(id='fictional-reserved',text='Please pay invoice 789.'))+'\n',encoding='utf-8')
            with patch.object(audit,'ROOT',root),patch.object(sys,'argv',['audit','--pool',str(pool)]),contextlib.redirect_stdout(io.StringIO()):audit.main()
            summary=json.loads((pool/'family_audit/summary.json').read_text())
            self.assertEqual(summary['rows'],3);self.assertEqual(summary['similarity_components'],2)
            self.assertEqual(summary['reserved_linked_component_rows'],2);self.assertFalse(summary['reserved_semantic_review'])
