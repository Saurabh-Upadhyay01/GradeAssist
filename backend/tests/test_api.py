import os
import sys
import unittest
from pathlib import Path

_BACKEND_DIR = str(Path(__file__).resolve().parent.parent)
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)

from fastapi.testclient import TestClient
from main import app
from database.db import init_db
from utils.helpers import SAMPLE_RUBRICS, SAMPLE_SUBMISSIONS

client = TestClient(app)

class TestGradeAssistAPI(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        init_db()

    def test_health_endpoint(self):
        res = client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "healthy")
        self.assertTrue(data["demo_mode_available"])

    def test_sample_data_endpoint(self):
        res = client.get("/api/submissions/samples")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("rubrics", data)
        self.assertIn("submissions", data)

    def test_static_code_validation(self):
        py_code = SAMPLE_SUBMISSIONS["python"]["content"]
        res = client.post("/api/submissions/validate-code", data={"code_str": py_code})
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue(data["valid_syntax"])
        self.assertIn("FibonacciAnalyzer", data["classes"])

    def test_full_evaluation_and_review_workflow(self):
        # 1. Start Evaluation in Demo Mode
        criteria = SAMPLE_RUBRICS["Written Essay / Technical Report"]
        submission_text = SAMPLE_SUBMISSIONS["written"]["content"]

        payload = {
            "assignment_title": "Ethics in Automated Systems",
            "assignment_instructions": "Analyze ethical decision-making in autonomous machines.",
            "assignment_type": "written",
            "student_identifier": "Student Morgan",
            "raw_content": submission_text,
            "rubric_name": "Essay Rubric",
            "rubric_criteria": criteria,
            "is_demo": True
        }

        res = client.post("/api/evaluations/create", json=payload)
        self.assertEqual(res.status_code, 200, res.text)
        eval_data = res.json()
        eval_id = eval_data["id"]
        self.assertIsNotNone(eval_id)
        self.assertGreater(eval_data["suggested_score"], 0)
        self.assertEqual(len(eval_data["criterion_scores"]), len(criteria))
        self.assertEqual(eval_data["teacher_status"], "pending_review")

        # 2. Get Single Evaluation
        res_get = client.get(f"/api/evaluations/{eval_id}")
        self.assertEqual(res_get.status_code, 200)
        self.assertEqual(res_get.json()["id"], eval_id)

        # 3. Teacher Review Update: Approve
        rev_payload = {
            "teacher_status": "approved",
            "teacher_approved_score": 93.5,
            "teacher_notes": "Well formulated thesis and robust ethical argumentation."
        }
        res_rev = client.put(f"/api/review/{eval_id}", json=rev_payload)
        self.assertEqual(res_rev.status_code, 200)
        rev_data = res_rev.json()
        self.assertTrue(rev_data["success"])
        self.assertEqual(rev_data["evaluation"]["teacher_status"], "approved")
        self.assertEqual(rev_data["evaluation"]["teacher_approved_score"], 93.5)

        # 4. Export PDF Report
        res_pdf = client.get(f"/api/reports/{eval_id}/pdf")
        self.assertEqual(res_pdf.status_code, 200)
        self.assertEqual(res_pdf.headers["content-type"], "application/pdf")
        self.assertGreater(len(res_pdf.content), 1000)

        # 5. Dashboard Stats reflect record
        res_dash = client.get("/api/dashboard/stats")
        self.assertEqual(res_dash.status_code, 200)
        stats = res_dash.json()
        self.assertGreaterEqual(stats["total_evaluations"], 1)
        self.assertGreaterEqual(stats["approved_evaluations"], 1)

if __name__ == "__main__":
    unittest.main()
