import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from train_urgency import validate, model_input, LABELS
from audit_urgency import audit

def rows(prefix):
    return [dict(id=prefix+l, text=prefix+' '+l, template_group=prefix+l, source_type='synthetic_test_fixture', reviewer='test_fixture', label=l, annotation_status='approved') for l in LABELS]

class UrgencyTests(unittest.TestCase):
    def test_unreviewed_labels_rejected(self):
        train=rows('a'); train[0]['annotation_status']='pending'
        with self.assertRaises(ValueError): validate(train,rows('b'))
    def test_template_leakage_rejected(self):
        evaluation=rows('b'); evaluation[0]['template_group']='aurgent'
        with self.assertRaises(ValueError): validate(rows('a'),evaluation)
    def test_missing_class_rejected(self):
        with self.assertRaises(ValueError): validate(rows('a'),rows('b')[:2])
    def test_annotations_not_model_input(self):
        r=rows('a')[0]; r['label']='SECRET_LABEL'; r['evidence']='SECRET_EVIDENCE'
        self.assertNotIn('SECRET',model_input(r))
    def test_missing_label_not_auto_unclear(self):
        result=audit([{'text':'example','proposed_label':None}])
        self.assertEqual(result['proposed_labels_not_gold'], {'unassigned':1})
    def test_valid_disjoint_data(self): validate(rows('a'),rows('b'))
    def test_ai_training_requires_explicit_flag(self):
        train=rows('a')
        for r in train: r.update(source_type='synthetic',annotation_status='ai_reviewed',reviewer_type='ai',human_approved=False,training_eligible=True)
        with self.assertRaises(ValueError): validate(train,rows('b'))
        validate(train,rows('b'),True)
    def test_ai_opt_in_requires_training_eligibility_and_attribution(self):
        for field, value in [('training_eligible',False),('reviewer_type','human'),('human_approved',True)]:
            train=rows('a')
            for r in train:r.update(source_type='synthetic',annotation_status='ai_reviewed',reviewer_type='ai',human_approved=False,training_eligible=True)
            train[0][field]=value
            with self.assertRaises(ValueError):validate(train,rows('b'),True)
    def test_ai_flag_cannot_approve_evaluation(self):
        evaluation=rows('b'); evaluation[0]['annotation_status']='ai_reviewed'
        with self.assertRaises(ValueError): validate(rows('a'),evaluation,True)

if __name__ == '__main__': unittest.main()
