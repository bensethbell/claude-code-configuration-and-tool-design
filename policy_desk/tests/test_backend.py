"""Tests for the policy system stand-in (backend.py).

Run from the repo root:
    python3 -m unittest discover -s policy_desk/tests -v
"""
import importlib
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


class BackendTestCase(unittest.TestCase):
    def setUp(self):
        # Each test gets its own copy of the demo data in a temporary folder.
        self.tmp = tempfile.mkdtemp()
        os.environ["POLICY_DESK_STORE"] = os.path.join(self.tmp, "store.json")
        import backend
        self.backend = importlib.reload(backend)
        self.backend.reset()

    def tearDown(self):
        os.environ.pop("POLICY_DESK_STORE", None)
        shutil.rmtree(self.tmp)

    def test_seed_data_loads(self):
        self.assertEqual(len(self.backend.list_policies()), 5)

    def test_get_policy_returns_none_for_unknown_number(self):
        self.assertIsNone(self.backend.get_policy("PL-9999"))

    def test_update_policy_changes_status(self):
        updated = self.backend.update_policy("PL-1001", {"status": "lapsed"})
        self.assertEqual(updated["status"], "lapsed")

    def test_open_claim_on_active_policy(self):
        claim = self.backend.open_claim("PL-1001", "Test claim")
        self.assertEqual(claim["status"], "open")
        self.assertEqual(len(self.backend.list_claims("PL-1001")), 1)

    def test_open_claim_on_lapsed_policy_is_refused(self):
        with self.assertRaises(self.backend.RuleViolation):
            self.backend.open_claim("PL-1003", "Test claim")

    def test_second_open_claim_is_refused(self):
        with self.assertRaises(self.backend.RuleViolation):
            self.backend.open_claim("PL-1004", "Test claim")

    def test_offline_flag_makes_calls_fail(self):
        open(self.backend.OFFLINE_FLAG, "w").close()
        with self.assertRaises(self.backend.Unavailable):
            self.backend.list_policies()


if __name__ == "__main__":
    unittest.main()
