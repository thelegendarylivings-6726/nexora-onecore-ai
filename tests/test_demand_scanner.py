import unittest

from tools.demand_scanner import is_relevant_signal, score


class DemandScannerRelevanceTests(unittest.TestCase):
    def test_accepts_restaurant_staffing_shortage(self):
        item = {"title": "Australian restaurants face chef shortage as hiring demand rises"}
        self.assertTrue(is_relevant_signal(item))
        self.assertGreaterEqual(score(item), 50)

    def test_accepts_business_service_need(self):
        item = {"title": "Small businesses seeking outsourced bookkeeping services"}
        self.assertTrue(is_relevant_signal(item))

    def test_rejects_consumer_product_shortage(self):
        item = {"title": "Looking for Uncrustables? Why there is a shortage of the snack food"}
        self.assertFalse(is_relevant_signal(item))

    def test_rejects_police_budget_headline(self):
        item = {"title": "Moose Jaw Police Service seeking budget increase"}
        self.assertFalse(is_relevant_signal(item))

    def test_rejects_headline_without_business_need(self):
        item = {"title": "Restaurant owners celebrate new menu launch"}
        self.assertFalse(is_relevant_signal(item))


if __name__ == "__main__":
    unittest.main()
