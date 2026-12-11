import unittest
from pathlib import Path

import pandas as pd

from app import decide_shipments, load_attempts


class DeliveryTriageTests(unittest.TestCase):
    def test_dataset_applies_row_specific_decisions(self):
        attempts = load_attempts()
        decisions = decide_shipments(attempts).set_index("shipment_id")

        self.assertEqual(attempts["shipment_id"].eq("SF1001").sum(), 1)
        self.assertEqual(decisions.loc["SF2001", "decision"], "Escalate to support")
        self.assertEqual(decisions.loc["SF2001", "failed_attempts"], 4)
        self.assertEqual(decisions.loc["SF1007", "decision"], "Retry tomorrow")
        self.assertEqual(decisions.loc["SF1007", "hub"], "BLR-WHFD")
        self.assertEqual(
            decisions.loc["SF2004", "latest_outcome"], "CUSTOMER_UNREACHABLE"
        )
        self.assertEqual(decisions.loc["SF2004", "decision"], "Retry tomorrow")
        self.assertEqual(decisions.loc["SF1017", "decision"], "Escalate to support")
        self.assertEqual(decisions.loc["SF1017", "latest_outcome"], "DAMAGED")
        self.assertEqual(decisions.loc["SF1010", "decision"], "Return to seller")
        self.assertEqual(decisions.loc["SF2006", "decision"], "Escalate to support")
        self.assertEqual(decisions.loc["SF2005", "hub"], "Unknown hub")
        self.assertNotIn("SF2002", decisions.index)
        self.assertNotIn("SF1022", decisions.index)

    def test_retry_limit_is_three_retries_after_initial_attempt(self):
        attempts = pd.DataFrame(
            [
                ["SF3001", "2026-12-01 09:00", "CUSTOMER_UNREACHABLE", "H1"],
                ["SF3001", "2026-12-02 09:00", "CUSTOMER_UNREACHABLE", "H1"],
                ["SF3001", "2026-12-03 09:00", "CUSTOMER_UNREACHABLE", "H1"],
                ["SF3001", "2026-12-04 09:00", "CUSTOMER_UNREACHABLE", "H1"],
                ["SF3002", "2026-12-01 09:00", "ADDRESS_ISSUE", "H1"],
                ["SF3002", "2026-12-02 09:00", "ADDRESS_ISSUE", "H1"],
                ["SF3002", "2026-12-03 09:00", "ADDRESS_ISSUE", "H1"],
            ],
            columns=["shipment_id", "attempted_at", "outcome", "hub"],
        )
        attempts["attempted_at"] = pd.to_datetime(attempts["attempted_at"])

        decisions = decide_shipments(attempts).set_index("shipment_id")

        self.assertEqual(decisions.loc["SF3001", "decision"], "Escalate to support")
        self.assertEqual(decisions.loc["SF3002", "decision"], "Retry tomorrow")

    def test_default_data_file_is_in_repository_folder(self):
        attempts = load_attempts()

        self.assertTrue(Path(__file__).with_name("p1_delivery_attempts.csv").is_file())
        self.assertGreater(len(attempts), 0)


if __name__ == "__main__":
    unittest.main()
