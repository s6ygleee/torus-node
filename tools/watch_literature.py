#!/usr/bin/env python3
"""Weekly literature watch for the logic-chain predictions.

Queries the public arXiv API for each watch query in data/public/experiments.json
and writes data/public/literature-watch.json. Entries seen for the first time are
flagged as new, so the logic-chain page and the update log can show them. A failed
query keeps the previous entries and records the failure; nothing is invented.
"""

import json
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "data/public/experiments.json"
OUT = ROOT / "data/public/literature-watch.json"
API = "https://export.arxiv.org/api/query?"
NS = {"a": "http://www.w3.org/2005/Atom"}
PER_QUERY = 6


def fetch(query):
    url = API + urllib.parse.urlencode({"search_query": query, "sortBy": "submittedDate", "sortOrder": "descending", "max_results": PER_QUERY})
    req = urllib.request.Request(url, headers={"User-Agent": "torus-node-portal-literature-watch"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    out = []
    for e in root.findall("a:entry", NS):
        link = e.findtext("a:id", default="", namespaces=NS).strip().replace("http://", "https://")
        out.append({
            "arxiv": link.rsplit("/abs/", 1)[-1],
            "title": " ".join(e.findtext("a:title", default="", namespaces=NS).split()),
            "published": e.findtext("a:published", default="", namespaces=NS)[:10],
            "url": link,
        })
    return out


def main():
    cfg = json.loads(EXP.read_text(encoding="utf-8"))
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"queries": []}
    seen = {e["arxiv"] for q in old.get("queries", []) for e in q.get("entries", [])}
    prev = {q["id"]: q for q in old.get("queries", [])}
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    queries = []
    for w in cfg["watch_queries"]:
        try:
            entries = fetch(w["query"])
            for e in entries:
                e["new"] = bool(seen) and e["arxiv"] not in seen
            queries.append({"id": w["id"], "predictions": w["predictions"], "query": w["query"], "checked": now, "ok": True, "entries": entries})
        except Exception as exc:  # keep the last good record
            keep = prev.get(w["id"], {"entries": []})
            queries.append({"id": w["id"], "predictions": w["predictions"], "query": w["query"], "checked": now, "ok": False, "error": type(exc).__name__, "entries": keep.get("entries", [])})
        time.sleep(3)  # arXiv API courtesy delay
    data = {"schema_version": "1.0.0", "updated_at": now, "source": "arXiv API", "queries": queries}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    new = sum(e.get("new", False) for q in queries for e in q["entries"])
    print(f"LITERATURE WATCH: {len(queries)} queries, {new} new entries, failures: {sum(not q['ok'] for q in queries)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
