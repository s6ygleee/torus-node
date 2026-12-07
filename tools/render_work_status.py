#!/usr/bin/env python3
"""Publish an allowlisted mirror of the private Linear work board.

Usage: python tools/render_work_status.py PATH_TO_PRIVATE_LINEAR_EXPORT.json

Only issues whose title starts with a public ID in brackets ([PRED-001], [BR-3],
[P0-01], [TN-C002], ...) are published, and only these fields: public ID, the
title text after the bracket, status, priority, project name and the update date.
Internal Linear identifiers, URLs, descriptions, assignees and comments are never
written. Public CI never reads Linear; the maintainer runs this script and commits
the result through a reviewed pull request.
"""

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/public/work-status.json"
PUBLIC_ID = re.compile(r"^\[((?:PRED-\d{3}|BR-\d|LC-\d{2}|P[01]-\d{2}|TN-[A-Z]\d{3}))\]\s+(.+)$")
STATUS = {"backlog": "backlog", "unstarted": "ready", "started": "in_progress", "completed": "done", "triage": "triage"}
PRIORITY = {0: "none", 1: "urgent", 2: "high", 3: "medium", 4: "low"}


def build(export):
    items = []
    for issue in export["issues"]:
        m = PUBLIC_ID.match(issue.get("title", ""))
        kind = issue.get("statusType")
        if not m or kind not in STATUS:
            continue  # unlabelled or canceled work stays private
        items.append({
            "public_id": m.group(1),
            "title": m.group(2).strip(),
            "status": STATUS[kind],
            "priority": PRIORITY.get(issue.get("priority", {}).get("value", 0), "none"),
            "project": issue.get("project") or "",
            "updated": (issue.get("updatedAt") or "")[:10],
        })
    items.sort(key=lambda x: (["urgent", "high", "medium", "low", "none"].index(x["priority"]), x["public_id"]))
    return {
        "schema_version": "1.0.0",
        "updated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "source": "Maintainer work board (allowlisted public fields only)",
        "items": items,
    }


def main(path):
    data = build(json.loads(Path(path).read_text(encoding="utf-8")))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"WORK STATUS: {len(data['items'])} public items")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
