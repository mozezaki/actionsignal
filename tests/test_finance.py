import copy, json, tempfile, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import finance as f

class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.rows=f.read_rows(f.ROOT/"data/pilot.jsonl")
    def test_pilot_integrity(self):
        self.assertEqual(f.validate(self.rows),[])
        self.assertEqual(len(self.rows),54)
        self.assertTrue(all(r["human_status"]=="pending" for r in self.rows))
    def test_related_split_leakage_rejected(self):
        rows=copy.deepcopy(self.rows)
        rows[0]["split"]="test"
        self.assertTrue(any("group leakage" in p for p in f.validate(rows)))
    def test_duplicate_detected(self):
        rows=copy.deepcopy(self.rows); rows[1]["text"]=rows[0]["text"].upper()
        self.assertTrue(any("duplicate text" in p for p in f.validate(rows)))
    def test_review_requires_literal_evidence(self):
        row=self.rows[0]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"review.csv"
            review={"id":row["id"],"decision":"accept","reviewer":"Test","realism":"pass","corrected_label":row["label"],"evidence_span":"NOT PRESENT"}
            f.csv_write(p,[review],list(review))
            with self.assertRaisesRegex(ValueError,"Literal evidence"):
                f.apply_reviews([row],p)
    def test_review_preserves_original_and_records_approval(self):
        row=self.rows[0]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"review.csv"
            review={"id":row["id"],"decision":"accept","reviewer":"Test","realism":"pass","corrected_label":row["label"],"evidence_span":row["text"]}
            f.csv_write(p,[review],list(review))
            approved=f.apply_reviews([row],p)[0]
            self.assertEqual(approved["human_status"],"approved")
            self.assertEqual(row["human_status"],"pending")
    def test_macro_f1_and_count_guard(self):
        labels=list(f.LABELS)
        self.assertEqual(f.metrics(labels,labels)["macro_f1"],1)
        with self.assertRaises(ValueError): f.metrics(labels,labels[:-1])
    def test_generator_ids_must_match(self):
        batch=f.manifest()[0]
        with self.assertRaises(ValueError):
            f.parse_output(batch,json.dumps({"messages":[]}),"test-model")
    def test_arms_have_equal_specifications_and_group_splits(self):
        batches=f.manifest()
        a=[b for b in batches if b["arm"]=="generic"]
        b=[b for b in batches if b["arm"]=="targeted"]
        self.assertEqual(len(a),len(b))
        for x,y in zip(a,b):
            self.assertEqual(x["attributes"],y["attributes"])
            self.assertEqual(x["group_id"],y["group_id"])
            self.assertEqual(x["split"],y["split"])
            self.assertEqual([s["label"] for s in x["specs"]],[s["label"] for s in y["specs"]])

if __name__=="__main__": unittest.main()

