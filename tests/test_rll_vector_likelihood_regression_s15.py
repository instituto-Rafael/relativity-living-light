"""S15 tests reject silent likelihood corruption without changing physics."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from tools.desi_dr2_vector_likelihood_adapter import evaluate, VectorLikelihoodError


def write_csv(p,headers,rows):
    with Path(p).open('w',newline='',encoding='utf-8') as h:
        w=csv.writer(h); w.writerow(headers); w.writerows(rows)


class CovarianceGuard(TestCase):
    def run_case(self,order=None,columns=None,matrix=None,pred=None):
        with TemporaryDirectory() as d:
            d=Path(d)
            write_csv(d/'o.csv',['index','value'],order if order is not None else [[0,1],[1,2]])
            write_csv(d/'c.csv',['row']+(columns if columns is not None else ['obs_00','obs_01']),matrix if matrix is not None else [['obs_00',1,.5],['obs_01',.5,1]])
            write_csv(d/'p.csv',['index','prediction'],pred if pred is not None else [[0,0],[1,1]])
            return evaluate(d/'o.csv',d/'c.csv',d/'p.csv')

    def test_baseline_preserved(self):
        a=self.run_case()
        self.assertAlmostEqual(a['chi2_full'],4/3)
        self.assertAlmostEqual(a['chi2_diagonal'],2)
        self.assertEqual(a['observable_count'],2)
        self.assertIs(a['claim_allowed'],False)

    def test_covariance_row_swap_rejected(self):
        with self.assertRaises(VectorLikelihoodError):
            self.run_case(matrix=[['obs_01',.5,1],['obs_00',1,.5]])

    def test_covariance_column_swap_rejected(self):
        with self.assertRaises(VectorLikelihoodError):
            self.run_case(columns=['obs_01','obs_00'])

    def test_asymmetric_matrix_rejected(self):
        with self.assertRaisesRegex(VectorLikelihoodError,'symmetric'):
            self.run_case(matrix=[['obs_00',1,.5],['obs_01',.4,1]])

    def test_indefinite_matrix_rejected(self):
        with self.assertRaisesRegex(VectorLikelihoodError,'positive definite'):
            self.run_case(matrix=[['obs_00',1,2],['obs_01',2,1]])

    def test_singular_matrix_rejected(self):
        with self.assertRaises(VectorLikelihoodError):
            self.run_case(matrix=[['obs_00',1,1],['obs_01',1,1]])

    def test_nonfinite_matrix_rejected(self):
        with self.assertRaisesRegex(VectorLikelihoodError,'finite'):
            self.run_case(matrix=[['obs_00',1,float('nan')],['obs_01',float('nan'),1]])

    def test_duplicate_prediction_index_rejected(self):
        with self.assertRaises(VectorLikelihoodError):
            self.run_case(pred=[[0,0],[0,1]])

    def test_duplicate_observation_index_rejected(self):
        with self.assertRaises(VectorLikelihoodError):
            self.run_case(order=[[0,1],[0,2]])

    def test_reordered_observation_index_rejected(self):
        with self.assertRaises(VectorLikelihoodError):
            self.run_case(order=[[1,1],[0,2]])

    def test_nan_observation_rejected(self):
        with self.assertRaises(VectorLikelihoodError):
            self.run_case(order=[[0,'nan'],[1,2]])

    def test_overflow_chi2_rejected(self):
        with self.assertRaises(VectorLikelihoodError):
            self.run_case(order=[[0,1e300],[1,1e300]])
