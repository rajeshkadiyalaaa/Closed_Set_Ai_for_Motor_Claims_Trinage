import json
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paths import FROZEN_CONFIG  # noqa: E402
from policy import evaluate  # noqa: E402


CONFIG = json.loads(FROZEN_CONFIG.read_text())


class PolicyTest(unittest.TestCase):
    def setUp(self):
        self.row = {
            "incident_severity": "Minor Damage",
            "incident_type": "Single Vehicle Collision",
            "collision_type": "Rear Collision",
            "police_report_available": "NO",
            "policy_deductable": 1000,
        }

    def decision(self, extent="moderate", angle="rear", quality="clear", amount=4370):
        return evaluate(CONFIG, self.row, extent, angle, quality, amount)

    def test_approve(self):
        self.assertEqual(self.decision(), ("eligible_fast_track", []))

    def test_severity_overclaim(self):
        self.row.update(
            incident_severity="Major Damage",
            collision_type="Front Collision",
            police_report_available="YES",
        )
        self.assertEqual(
            self.decision("localized", "front", amount=12000),
            ("severity_overclaim", ["severity_overclaim"]),
        )

    def test_unusable_photo(self):
        self.assertEqual(self.decision(quality="severe"), ("photo_unusable", ["photo_unusable"]))
        self.assertEqual(self.decision(), ("eligible_fast_track", []))

    def test_scope_review_on_mild_photo(self):
        self.row.update(incident_type="Parked Car", collision_type="?")
        self.assertEqual(
            self.decision("extensive", quality="mild"), ("scope_review", ["scope_review"])
        )

    def test_trigger_precedence(self):
        self.row.update(incident_type="Multi-vehicle Collision", police_report_available="?")
        self.assertEqual(
            self.decision("extensive", "front", "severe", 12510),
            (
                "photo_unusable",
                ["photo_unusable", "angle_mismatch", "amount_inflated",
                 "scope_review", "liability_unclear"],
            ),
        )

    def test_amount_thresholds(self):
        for amount, reason, rules in (
            (1190, "appraisal_required", []),
            (1200, "eligible_fast_track", []),
            (10000, "eligible_fast_track", []),
            (10010, "appraisal_required", []),
            (12500, "appraisal_required", []),
            (12510, "amount_inflated", ["amount_inflated"]),
        ):
            with self.subTest(amount=amount):
                self.assertEqual(self.decision(amount=amount), (reason, rules))


if __name__ == "__main__":
    unittest.main()
