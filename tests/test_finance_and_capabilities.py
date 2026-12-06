import json, tempfile, unittest
from pathlib import Path
from tools.unit_economics import calculate
from tools.revenue_ledger import add_entry, summary

class FinanceAndCapabilityTests(unittest.TestCase):
    def test_unit_economics_break_even(self):
        result=calculate({"selling_price":100,"variable_cost_per_sale":20,"fixed_cost_per_period":160})
        self.assertEqual(result["contribution_per_sale_estimate"],80)
        self.assertEqual(result["break_even_sales_estimate"],2)
        self.assertEqual(result["status"],"scenario_estimate_not_actual_financial_result")

    def test_negative_cost_rejected(self):
        with self.assertRaises(ValueError):
            calculate({"selling_price":100,"variable_cost_per_sale":-1})

    def test_unverified_receipt_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path=str(Path(folder)/"ledger.jsonl")
            with self.assertRaises(ValueError):
                add_entry(path,{"type":"receipt","amount":50,"currency":"USD","description":"unverified"})

    def test_projection_not_counted_as_revenue(self):
        with tempfile.TemporaryDirectory() as folder:
            path=str(Path(folder)/"ledger.jsonl")
            add_entry(path,{"type":"projection","amount":100,"currency":"USD","description":"forecast"})
            result=summary(path)
            self.assertEqual(result["by_currency"]["USD"]["verified_receipts"],0)
            self.assertEqual(result["by_currency"]["USD"]["projections"],100)

if __name__ == "__main__": unittest.main()
