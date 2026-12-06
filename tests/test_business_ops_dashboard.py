import tempfile, unittest, json
from pathlib import Path
from tools.business_ops_dashboard import build

class DashboardTests(unittest.TestCase):
 def test_dashboard_labels_signals_and_unverified_revenue(self):
  with tempfile.TemporaryDirectory() as d:
   scan=Path(d)/"scan.json"; plans=Path(d)/"plans.json"; out=Path(d)/"index.html"
   scan.write_text(json.dumps({"signals":[{"title":"Test"}]}))
   plans.write_text(json.dumps({"plans":[{"priority_rank":1,"market":"Canada","category":"AI & automation","status":"hypothesis_needs_customer_validation","demand_evidence":{"headline":"Test","url":"https://example.com"}}]}))
   build(str(scan),str(plans),str(Path(d)/"empty.jsonl"),str(out))
   page=out.read_text()
   self.assertIn("Public signals",page)
   self.assertIn("Verified receipts",page)
   self.assertIn("No ledger entries",page)
   self.assertIn("hypothesis_needs_customer_validation",page)

if __name__=="__main__": unittest.main()
