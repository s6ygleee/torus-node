import json
import re
import unittest
from pathlib import Path

from tools import render_work_status as rw

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {"public_id", "title", "status", "priority", "project", "updated"}


class WorkStatusTests(unittest.TestCase):
    def test_published_mirror_has_only_allowlisted_fields(self):
        data = json.loads((ROOT / "data/public/work-status.json").read_text(encoding="utf-8"))
        text = json.dumps(data)
        self.assertIsNone(re.search(r"\bTOR-\d+|linear\.app|@", text))
        for item in data["items"]:
            self.assertEqual(set(item), ALLOWED)

    def test_private_and_unlabelled_issues_are_dropped(self):
        export = {"issues": [
            {"id": "TOR-1", "title": "Internal chore", "statusType": "started", "priority": {"value": 1}},
            {"id": "TOR-2", "title": "[PRED-001] Public task", "statusType": "canceled", "priority": {"value": 1}},
            {"id": "TOR-3", "title": "[PRED-001] Public task", "statusType": "started", "priority": {"value": 2},
             "description": "private", "assignee": "someone", "url": "https://linear.app/x/issue/TOR-3", "updatedAt": "2026-12-08T00:00:00Z"},
        ]}
        items = rw.build(export)["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(set(items[0]), ALLOWED)
        self.assertEqual(items[0]["public_id"], "PRED-001")


if __name__ == "__main__":
    unittest.main()
