import json
import tempfile
import unittest
from pathlib import Path

from tools.business_launch_planner import classify, make_plan

class BusinessLaunchPlannerTests(unittest.TestCase):
    def test_classifies_ai_automation(self):
        self.assertEqual(classify("AI chatbot automation workflow"), "AI & automation")

    def test_unknown_is_not_guessed(self):
        self.assertEqual(classify("unrelated headline with no category terms"), "Needs manual classification")

    def test_plan_preserves_evidence_and_gates(self):
        signal = {"title": "Small business needs AI automation", "market": "Canada", "url": "https://example.com",
                  "signal_score": 66, "validation_status": "unvalidated_public_signal"}
        plan = make_plan(signal, 1)
        self.assertEqual(plan["demand_evidence"]["url"], "https://example.com")
        self.assertEqual(plan["delivery_capability"], "not_yet_verified")
        self.assertIn("owner_approval_required", plan)
        self.assertIn("launch-ready", plan["launch_gate"])

if __name__ == "__main__":
    unittest.main()
