import json
import unittest
from scripts import validate_control_center

class ControlCenterTests(unittest.TestCase):
    def test_committed_snapshot_is_safe(self):
        self.assertEqual(validate_control_center.main(), 0)

    def test_private_linear_value_is_rejected(self):
        data = json.loads(validate_control_center.PATH.read_text(encoding="utf-8"))
        data["workstreams"][0]["public_summary"] = "https://linear.app/example/issue/TOR-1"
        errors = []
        validate_control_center.walk(data, "fixture", errors)
        self.assertTrue(errors)

    def test_internal_assignee_key_is_rejected(self):
        data = json.loads(validate_control_center.PATH.read_text(encoding="utf-8"))
        data["workstreams"][0]["assignee"] = "private"
        errors = []
        validate_control_center.walk(data, "fixture", errors)
        self.assertTrue(errors)

    def test_progress_is_checklist_derived(self):
        data = json.loads(validate_control_center.PATH.read_text(encoding="utf-8"))
        for item in data["workstreams"]:
            self.assertEqual(len(item["checklist"]), 4)
            self.assertNotIn("progress_percent", item)

if __name__ == "__main__":
    unittest.main()
