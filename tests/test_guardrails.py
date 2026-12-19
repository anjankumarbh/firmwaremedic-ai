import hashlib
import json
import unittest

from guardrails import POLICY, review, report

PROMPT = "[1] Download complete\n[2] Signature rejected\n[3] Update stopped"

def valid(label="signature", evidence=None):
    return dict(diagnosis=label, **POLICY[label], evidence=[2] if evidence is None else evidence)


class ContractTests(unittest.TestCase):
    def test_policy_labels(self):
        for label in POLICY:
            with self.subTest(label=label):
                result = review(PROMPT, json.dumps(valid(label)))
                self.assertTrue(result["contract_pass"])
                self.assertEqual(result["cited_lines"], [{"line":2,"text":"Signature rejected"}])
                self.assertEqual(result["status"], "human_review" if label in {"unknown","rollback"} else "advisory")

    def test_contract_rejections(self):
        cases = [
            ("markdown", " ```json\n"+json.dumps(valid())+"\n```", "invalid_json"),
            ("duplicate_key", '{"diagnosis":"signature","diagnosis":"success"}', "invalid_json"),
            ("nan", '{"evidence":NaN}', "invalid_json"),
            ("list", "[]", "not_an_object"),
            ("extra_key", json.dumps(dict(valid(), extra=1)), "incorrect_fields"),
            ("wrong_label", json.dumps(dict(valid(), diagnosis="update_failed")), "unapproved_diagnosis"),
            ("wrong_severity", json.dumps(dict(valid(), severity="critical")), "severity_policy_mismatch"),
            ("unsafe_action", json.dumps(dict(valid(), action="skip_signature")), "action_policy_mismatch"),
            ("true", json.dumps(valid(evidence=[True])), "invalid_evidence_type"),
            ("decimal", json.dumps(valid(evidence=[2.0])), "invalid_evidence_type"),
            ("no_evidence", json.dumps(valid(evidence=[])), "invalid_evidence_type"),
            ("bad_line", json.dumps(valid(evidence=[99])), "evidence_out_of_range"),
            ("duplicate_line", json.dumps(valid(evidence=[2,2])), "duplicate_or_unsorted_evidence"),
            ("unsorted", json.dumps(valid(evidence=[3,2])), "duplicate_or_unsorted_evidence"),
        ]
        for name, response, reason in cases:
            with self.subTest(name=name):
                result=review(PROMPT,response)
                self.assertEqual(result["status"], "blocked")
                self.assertIn(reason,result["reasons"])
                self.assertIsNone(result["advisory"])
                self.assertEqual(result["cited_lines"],[])

    def test_log_numbering(self):
        self.assertEqual(review("[1] A\n[1] B", json.dumps(valid(evidence=[1])))["status"],"blocked")
        self.assertEqual(review("No logs", json.dumps(valid()))["status"],"blocked")

    def test_batch_alignment(self):
        id=hashlib.sha256(PROMPT.encode()).hexdigest()
        inputs=[{"id":id,"prompt":PROMPT}]
        rows=[{"id":id,"response":json.dumps(valid())}]
        self.assertEqual(report(inputs,rows)["contract_pass_rate"],1)
        with self.assertRaises(ValueError): report(inputs,rows+rows)
        with self.assertRaises(ValueError): report(inputs,[])

    def test_semantic_limitation(self):
        # Structurally valid but contradictory: gate cannot establish factual accuracy.
        result=review(PROMPT,json.dumps(valid("success")))
        self.assertTrue(result["contract_pass"])
        self.assertIn("not verified",result["recommendation"])


if __name__=="__main__":
    unittest.main()
