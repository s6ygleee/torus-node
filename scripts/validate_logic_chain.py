#!/usr/bin/env python3
"""Validate the public logic-chain snapshot (axioms -> predictions, branches, experimental status)."""

import json
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "data/public/logic-chain.json"

TOP = {"schema_version", "source_version", "updated_at", "manuscript", "reading_rule", "nodes", "edges", "predictions", "junctions", "sources"}
NODE = {"id", "title", "lines", "status", "x", "y", "w", "h", "what", "evidence", "branches", "importance", "track"}
EDGE = {"from", "to", "status", "label"}
PRED = {"id", "from", "y", "title", "status", "path", "value", "comparison", "verdict", "experiment", "experiments"}
JUNC = {"id", "x", "y", "at", "arms", "selector", "status", "importance"}
IMPORTANCE = {"critical", "high", "medium", "low"}
TRACKS = ROOT / "data/public/control-center.json"
EXPERIMENTS = ROOT / "data/public/experiments.json"
CHAIN_STATUS = {"proved", "conditional", "open", "internal"}
PRED_STATUS = {"consistent", "untested", "refuted", "failed", "internal"}
BLOCKED_KEYS = {"email", "assignee", "assignees", "linear_id", "internal_id", "comments", "private_url", "raw_payload", "token", "secret"}
BLOCKED_TEXT = [re.compile(v, re.I) for v in (
    r"obsidian://", r"file://", r"private://", r"app\.linear\.app", r"linear\.app/[^/]+/issue/",
    r"[A-Z]:[/\\]Users[/\\]", r"BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY", r"(?:gh[opusu]|sk)-[A-Za-z0-9_-]{20,}")]
# A claim of proof or confirmation for a prediction is not allowed in this snapshot.
OVERCLAIM = re.compile(r"\b(?:confirmed|verified prediction|proves the model|parameter-free prediction of)\b", re.I)


def walk(value, path, errors):
    if isinstance(value, dict):
        for key, child in value.items():
            if key.lower() in BLOCKED_KEYS:
                errors.append(f"{path}: blocked key {key}")
            walk(child, f"{path}.{key}", errors)
    elif isinstance(value, list):
        for i, child in enumerate(value):
            walk(child, f"{path}[{i}]", errors)
    elif isinstance(value, str):
        if any(p.search(value) for p in BLOCKED_TEXT):
            errors.append(f"{path}: blocked private or secret-like value")
        if OVERCLAIM.search(value):
            errors.append(f"{path}: overclaiming wording")


def keys(obj, expected, path, errors):
    if not isinstance(obj, dict) or set(obj) != expected:
        errors.append(f"{path}: expected keys {sorted(expected)}")
        return False
    return True


def https(url):
    parts = urlsplit(url)
    return parts.scheme == "https" and bool(parts.netloc)


def check(data):
    errors = []
    if not keys(data, TOP, "root", errors):
        return errors
    try:
        if datetime.fromisoformat(data["updated_at"]).utcoffset() is None:
            errors.append("updated_at: timezone required")
    except ValueError:
        errors.append("updated_at: not ISO 8601")
    if not https(data["manuscript"].get("url", "")):
        errors.append("manuscript.url: https required")

    tracks = {w["id"] for w in json.loads(TRACKS.read_text(encoding="utf-8"))["workstreams"]}
    exps = {e["id"] for e in json.loads(EXPERIMENTS.read_text(encoding="utf-8"))["experiments"]}
    ids = set()
    for i, n in enumerate(data["nodes"]):
        if keys(n, NODE, f"nodes[{i}]", errors):
            if not re.fullmatch(r"LC-\d{2}", n["id"]):
                errors.append(f"nodes[{i}].id: LC-NN required")
            if n["status"] not in CHAIN_STATUS:
                errors.append(f"nodes[{i}].status: {n['status']}")
            if n["importance"] not in IMPORTANCE:
                errors.append(f"nodes[{i}].importance: {n['importance']}")
            if n["track"] and n["track"] not in tracks:
                errors.append(f"nodes[{i}].track: unknown research track")
            ids.add(n["id"])
    for i, e in enumerate(data["edges"]):
        if keys(e, EDGE, f"edges[{i}]", errors):
            if e["from"] not in ids or e["to"] not in ids:
                errors.append(f"edges[{i}]: unknown endpoint")
            if e["status"] not in CHAIN_STATUS:
                errors.append(f"edges[{i}].status: {e['status']}")
    pids = set()
    for i, p in enumerate(data["predictions"]):
        if keys(p, PRED, f"predictions[{i}]", errors):
            if not re.fullmatch(r"PRED-\d{3}", p["id"]) or p["id"] in pids:
                errors.append(f"predictions[{i}].id: unique PRED-NNN required")
            pids.add(p["id"])
            if p["from"] not in ids:
                errors.append(f"predictions[{i}].from: unknown node")
            if any(x not in exps for x in p["experiments"]):
                errors.append(f"predictions[{i}].experiments: unknown experiment")
            if p["status"] not in PRED_STATUS:
                errors.append(f"predictions[{i}].status: {p['status']}")
    for i, j in enumerate(data["junctions"]):
        if keys(j, JUNC, f"junctions[{i}]", errors):
            if not re.fullmatch(r"BR-\d", j["id"]):
                errors.append(f"junctions[{i}].id: BR-N required")
            if j["importance"] not in IMPORTANCE:
                errors.append(f"junctions[{i}].importance: {j['importance']}")
            if j["status"] not in CHAIN_STATUS:
                errors.append(f"junctions[{i}].status: {j['status']}")
    for i, s in enumerate(data["sources"]):
        if not https(s.get("url", "")):
            errors.append(f"sources[{i}].url: https required")
    page = (ROOT / "logic-chain.html").read_text(encoding="utf-8")
    for anchor in [n["id"] for n in data["nodes"]] + [p["id"] for p in data["predictions"]] + [j["id"] for j in data["junctions"]]:
        if f'id="{anchor}"' not in page:
            errors.append(f"logic-chain.html: missing deep-link anchor {anchor}")
    walk(data, "root", errors)
    return errors


def main():
    data = json.loads(PATH.read_text(encoding="utf-8"))
    errors = check(data)
    if errors:
        print("LOGIC CHAIN CHECK FAILED")
        for e in errors:
            print(" -", e)
        return 1
    print(f"LOGIC CHAIN CHECK PASSED: {len(data['nodes'])} nodes, {len(data['predictions'])} predictions, {len(data['junctions'])} branch points")
    return 0


if __name__ == "__main__":
    sys.exit(main())
