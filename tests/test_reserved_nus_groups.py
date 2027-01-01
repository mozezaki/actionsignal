import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from audit_reserved_nus_groups import audit_groups, resolve_exposures


class ReservedGroupTests(unittest.TestCase):
    def test_full_metadata_finds_exposure_outside_screen(self):
        result = audit_groups({'seen_outside_screen':{'a'},'reserved':{'a'}}, ['seen_outside_screen'],
                              [{'id':'reserved','source_contributor':'a'}])
        self.assertEqual(result['affected_reserved_ids'], ['reserved'])
        self.assertFalse(result['group_audit_passed'])

    def test_missing_exposure_mapping_does_not_pass(self):
        result = audit_groups({'reserved':{'b'}}, ['unknown_id'],
                              [{'id':'reserved','source_contributor':'b'}])
        self.assertFalse(result['group_audit_passed'])
        self.assertEqual(result['unmapped_exposure_ids'], ['unknown_id'])

    def test_repeated_source_ids_keep_every_possible_contributor(self):
        result = audit_groups({'repeated':{'a','b'}}, ['repeated'],
                              [{'id':'reserved','source_contributor':'a'}])
        self.assertEqual(result['affected_reserved_ids'], ['reserved'])
        self.assertEqual(result['exposed_contributors'], 2)

    def test_body_hash_disambiguates_repeated_identifier(self):
        result = resolve_exposures({('id','hash_a'):{'a'}, ('id','hash_b'):{'b'}},
                                   [{'id':'id','body_sha256':'hash_b'}])
        self.assertEqual(result, dict(groups={'b'}, unmatched=0, ambiguous=0))

    def test_unmatched_and_ambiguous_hashes_are_reported(self):
        result = resolve_exposures({('id','hash'):{'a','b'}},
                                   [{'id':'id','body_sha256':'hash'}, {'id':'missing'}])
        self.assertEqual(result['unmatched'], 1)
        self.assertEqual(result['ambiguous'], 1)
