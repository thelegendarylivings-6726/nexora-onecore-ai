import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class OneCoreModuleContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.api = (ROOT / "api" / "onecore.js").read_text(encoding="utf-8")
        cls.page = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.api_names = set(re.findall(r'^\\s{2}"([^"]+)":', cls.api, re.M))
        block = re.search(r'const businesses=\\[(.*?)\\n\\];', cls.page, re.S)
        if not block:
            raise AssertionError("Frontend business registry was not found")
        cls.page_names = set(re.findall(r'^\\s*\\["([^"]+)"\\s*,', block.group(1), re.M))

    def test_backend_has_exactly_50_unique_modules(self):
        self.assertEqual(len(self.api_names), 50)

    def test_frontend_has_exactly_50_unique_modules(self):
        self.assertEqual(len(self.page_names), 50)

    def test_frontend_and_backend_module_names_match(self):
        self.assertEqual(self.page_names, self.api_names,
                         "Frontend cards and API module registry must match exactly")

    def test_api_does_not_claim_external_execution(self):
        self.assertIn("AI_ASSISTED_RESPONSE_NOT_EXTERNAL_EXECUTION", self.api)
        self.assertIn("connected_integrations:[]", self.api)

    def test_api_rejects_unknown_modules(self):
        self.assertIn("Unknown business module", self.api)

if __name__ == "__main__":
    unittest.main()
