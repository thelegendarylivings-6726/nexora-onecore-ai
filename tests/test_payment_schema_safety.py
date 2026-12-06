import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class PaymentSchemaSafetyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sql = (ROOT / "db" / "schema.sql").read_text(encoding="utf-8").lower()

    def test_order_creation_has_unique_idempotency_key(self):
        self.assertRegex(self.sql, r"idempotency_key\s+text\s+not null unique")

    def test_one_successful_payment_per_order(self):
        self.assertIn("onecore_one_successful_payment_per_order", self.sql)
        self.assertIn("where status = 'succeeded'", self.sql)

    def test_webhook_event_deduplication(self):
        self.assertIn("unique (provider, provider_event_id)", self.sql)

    def test_email_outbox_deduplication(self):
        self.assertIn("dedupe_key text not null unique", self.sql)

    def test_browser_redirect_is_not_payment_proof(self):
        self.assertIn("browser redirect is never proof of payment", self.sql)

    def test_all_payment_states_are_explicit(self):
        for state in ("created", "pending", "succeeded", "failed", "cancelled", "expired", "refunded"):
            self.assertIn("'" + state + "'", self.sql)

if __name__ == "__main__":
    unittest.main()
