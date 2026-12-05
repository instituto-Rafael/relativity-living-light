import json
import unittest
from pathlib import Path
from tools.ci.rll_source_overlap_gate_s15 import SourceOverlapError,inspect,validate_manifest

MANIFEST=Path(__file__).resolve().parents[1]/'data/governance/rll_science_source_lineage_20261129_s15.json'

class SourceLineageGate(unittest.TestCase):
    def setUp(self):
        self.m=json.loads(MANIFEST.read_text(encoding='utf-8'))
    def test_manifest_valid(self):
        self.assertEqual(len(validate_manifest(self.m)),6)
    def test_no_selection_is_metadata_only_pass(self):
        result=inspect(self.m)
        self.assertEqual(result['state'],'PASS_SCOPED_LINEAGE_ONLY')
        self.assertIs(result['claim_allowed'],False)
        self.assertIs(result['scientific_fit_executed'],False)
    def test_single_2025_desi_structural(self):
        self.assertEqual(inspect(self.m,['DESI_DR2_BAO_2025_13OBS'])['state'],'PASS_SCOPED_LINEAGE_ONLY')
    def test_2026_lya_not_numerically_ready(self):
        r=inspect(self.m,['DESI_DR2_LYA_AP_BAO_2026'])
        self.assertEqual(r['state'],'BLOCKED')
        self.assertEqual(r['blockers'][0]['kind'],'DATA_NOT_READY_FOR_STRUCTURAL_FIT')
    def test_lya_2025_2026_overlap(self):
        r=inspect(self.m,['DESI_DR2_BAO_2025_13OBS','DESI_DR2_LYA_AP_BAO_2026'])
        self.assertIn('OVERLAPPING_SOURCE_SAMPLES_NO_VALIDATED_CROSS_COVARIANCE',[b['kind'] for b in r['blockers']])
    def test_unite_pantheon_overlap(self):
        r=inspect(self.m,['PANTHEON_PLUS_SN','SUPERNOVA_UNITE_2026'])
        self.assertIn('OVERLAPPING_SOURCE_SAMPLES_NO_VALIDATED_CROSS_COVARIANCE',[b['kind'] for b in r['blockers']])
    def test_novoexport_not_observation(self):
        self.assertEqual(inspect(self.m,['NOVOEXPORT_FORMULAS_PRIVATE'])['state'],'BLOCKED')
    def test_duplicate_selection_fails(self):
        with self.assertRaises(SourceOverlapError): inspect(self.m,['DESI_DR2_BAO_2025_13OBS']*2)
    def test_unknown_fails(self):
        with self.assertRaises(SourceOverlapError): inspect(self.m,['NO_DATA'])
    def test_duplicate_manifest_fails(self):
        self.m['datasets'].append(dict(self.m['datasets'][0]))
        with self.assertRaises(SourceOverlapError): validate_manifest(self.m)
    def test_promoted_claim_fails(self):
        self.m['datasets'][0]['claim_allowed']=True
        with self.assertRaises(SourceOverlapError): validate_manifest(self.m)
    def test_null_not_zero(self):
        self.m['datasets'][0]['source_readiness']=None
        with self.assertRaises(SourceOverlapError): validate_manifest(self.m)
    def test_broken_risk_ref_fails(self):
        self.m['risk_evidence'][0]['sources'].append('GHOST')
        with self.assertRaises(SourceOverlapError): validate_manifest(self.m)


    def test_structural_data_without_lineage_fails(self):
        self.m['datasets'][0]['lineage_groups']=[]
        with self.assertRaises(SourceOverlapError): validate_manifest(self.m)

    def test_ambiguous_lineage_labels_fail(self):
        for label in (' ', ' DESI_DR2_LYA_FOREST', 'DESI_DR2_LYA_FOREST '):
            self.m['datasets'][0]['lineage_groups']=[label]
            with self.assertRaises(SourceOverlapError): validate_manifest(self.m)

    def test_malformed_risk_sources_fail_closed(self):
        for refs in (None, [], {}, 'DESI_DR2_BAO_2025_13OBS',
                     [[]], ['DESI_DR2_BAO_2025_13OBS']*2):
            self.m['risk_evidence'][0]['sources']=refs
            with self.assertRaises(SourceOverlapError): validate_manifest(self.m)

    def test_malformed_selection_fails_closed(self):
        for ids in (None, 3, [None], [[]]):
            with self.assertRaises(SourceOverlapError): inspect(self.m,ids)
