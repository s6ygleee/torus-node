#!/usr/bin/env python3
"""Validate the public research control-center snapshot."""

import json
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "data/public/control-center.json"
TOP = {"schema_version", "source_version", "updated_at", "sync_state", "progress_definition", "workstreams", "verification_feed"}
WORKSTREAM = {"id", "title", "priority", "area", "status", "public_owner", "public_summary", "proof_gap", "blocked_by", "updated_at", "checklist", "verification", "public_links", "submission_url"}
FEED = {"id", "subject_id", "kind", "status", "automated_checks", "semantic_review", "independent_reproduction", "updated_at", "summary", "evidence_url"}
BLOCKED_KEYS = {"email", "assignee", "assignees", "linear_id", "internal_id", "comments", "private_url", "raw_payload", "token", "secret"}
BLOCKED_TEXT = [re.compile(value, re.I) for value in (r"obsidian://", r"file://", r"private://", r"app\.linear\.app", r"linear\.app/[^/]+/issue/", r"[A-Z]:[/\\]Users[/\\]", r"BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY", r"(?:gh[opusu]|sk)-[A-Za-z0-9_-]{20,}")]

def timestamp(value):
    try:
        return isinstance(value, str) and datetime.fromisoformat(value).utcoffset() is not None
    except ValueError:
        return False

def walk(value, path, errors):
    if isinstance(value, dict):
        for key, child in value.items():
            if key.lower() in BLOCKED_KEYS:
                errors.append(f"{path}: blocked key {key}")
            walk(child, f"{path}.{key}", errors)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            walk(child, f"{path}[{index}]", errors)
    elif isinstance(value, str):
        if any(pattern.search(value) for pattern in BLOCKED_TEXT):
            errors.append(f"{path}: blocked private or secret-like value")

def valid_link(value):
    parts = urlsplit(value)
    if not parts.scheme:
        return bool(re.fullmatch(r"[A-Za-z0-9_./#?=&-]+", value)) and ".." not in value and not value.startswith("/")
    return parts.scheme == "https" and parts.hostname == "github.com" and not parts.username and not parts.password

def main():
    errors = []
    try:
        data = json.loads(PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"CONTROL CENTER CHECK FAILED\n- {exc}")
        return 1
    if set(data) != TOP:
        errors.append("unexpected top-level fields")
    if data.get("schema_version") != "1.0.0":
        errors.append("unsupported schema version")
    if data.get("sync_state") not in {"candidate_snapshot", "approved_snapshot", "stale_snapshot"}:
        errors.append("invalid sync state")
    if not timestamp(data.get("updated_at")):
        errors.append("updated_at must include an offset")
    if "not a probability" not in data.get("progress_definition", ""):
        errors.append("progress must reject scientific-truth percentages")

    workstreams = data.get("workstreams", [])
    known = set()
    if not isinstance(workstreams, list) or not workstreams:
        errors.append("workstreams must be nonempty")
        workstreams = []
    for index, item in enumerate(workstreams):
        where = f"workstreams[{index}]"
        if not isinstance(item, dict) or set(item) != WORKSTREAM:
            errors.append(f"{where}: unexpected fields")
            continue
        if not re.fullmatch(r"P[01]-[0-9]{2}", item["id"]) or item["id"] in known:
            errors.append(f"{where}: invalid or duplicate ID")
        known.add(item["id"])
        if item["priority"] not in {"P0", "P1", "P2"} or item["status"] not in {"active", "queued", "blocked", "review", "verification", "closed"}:
            errors.append(f"{where}: invalid priority or status")
        if not timestamp(item["updated_at"]):
            errors.append(f"{where}: invalid timestamp")
        if not isinstance(item["public_owner"], str) or "@" in item["public_owner"]:
            errors.append(f"{where}: invalid public owner")
        checks = item["checklist"]
        if not isinstance(checks, list) or len(checks) != 4:
            errors.append(f"{where}: expected four progress checks")
        elif any(not isinstance(check, dict) or set(check) != {"label", "status"} or check.get("status") not in {"done", "in_progress", "not_started", "blocked"} for check in checks):
            errors.append(f"{where}: invalid checklist")
        if not isinstance(item["verification"], dict) or set(item["verification"]) != {"formal", "semantic", "independent", "empirical"}:
            errors.append(f"{where}: invalid verification axes")
        if not isinstance(item["public_links"], list) or not all(isinstance(link, dict) and set(link) == {"label", "url"} and valid_link(link["url"]) for link in item["public_links"]):
            errors.append(f"{where}: invalid public links")
        if not valid_link(item["submission_url"]):
            errors.append(f"{where}: invalid submission URL")

    for index, item in enumerate(workstreams):
        for blocker in item.get("blocked_by", []) if isinstance(item, dict) else []:
            if blocker not in known or blocker == item.get("id"):
                errors.append(f"workstreams[{index}]: unknown or self blocker")

    feed = data.get("verification_feed", [])
    feed_ids = set()
    if not isinstance(feed, list):
        errors.append("verification_feed must be an array")
        feed = []
    for index, item in enumerate(feed):
        where = f"verification_feed[{index}]"
        if not isinstance(item, dict) or set(item) != FEED:
            errors.append(f"{where}: unexpected fields")
            continue
        if not re.fullmatch(r"VF-[0-9]{3}", item["id"]) or item["id"] in feed_ids:
            errors.append(f"{where}: invalid or duplicate ID")
        feed_ids.add(item["id"])
        if item["status"] not in {"awaiting_submission", "checks_running", "checks_failed", "needs_review", "needs_reproduction", "accepted", "disputed", "refuted", "withdrawn"}:
            errors.append(f"{where}: invalid status")
        if not timestamp(item["updated_at"]) or not valid_link(item["evidence_url"]):
            errors.append(f"{where}: invalid timestamp or evidence URL")

    walk(data, "control_center", errors)
    if errors:
        print("CONTROL CENTER CHECK FAILED")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"CONTROL CENTER CHECK PASSED: {len(workstreams)} tracks, {len(feed)} verification records")
    return 0

if __name__ == "__main__":
    sys.exit(main())
