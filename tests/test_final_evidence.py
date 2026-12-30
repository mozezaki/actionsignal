import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from check_final_evidence import check_run


class FinalEvidenceTests(unittest.TestCase):
    def fixture(self):
        return dict(confusion_matrix=[[1,0,0],[0,1,0],[0,0,1]],macro_f1=1,accuracy=1,
            per_class={x:dict(precision=1,recall=1,**{'f1-score':1},support=1) for x in ['urgent','non_urgent','unclear']})
    def test_correct(self): check_run(self.fixture(),[1,1,1])
    def test_reject_corrupt_score(self):
        row=self.fixture();row['macro_f1']=0.9
        with self.assertRaises(ValueError):check_run(row,[1,1,1])
    def test_reject_wrong_class_support(self):
        with self.assertRaises(ValueError):check_run(self.fixture(),[1,2,0])
    def test_reject_incorrect_class_precision(self):
        row=self.fixture();row['per_class']['urgent']['precision']=0
        with self.assertRaises(ValueError):check_run(row,[1,1,1])


if __name__=='__main__':unittest.main()
