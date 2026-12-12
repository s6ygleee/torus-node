"""Embed readable public catalog entries in the Pages HTML. Use --check in CI."""

import argparse
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlencode, urlsplit

ROOT = Path(__file__).resolve().parents[1]
# kind: (data file, list key, host page). Projects and milestones share a page with another catalog.
CATALOGS = {
    "projects": ("projects", "items", "challenges"),
    "challenges": ("challenges", "items", "challenges"),
    "knowledge": ("graph", "nodes", "knowledge"),
    "roadmap": ("roadmap", "milestones", "control-center"),
}
START = "<!-- public catalog start -->"
END = "<!-- public catalog end -->"


def link(target, label):
    url = urlsplit(target)
    if url.scheme:
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError("expected a public HTTPS link")
    elif url.netloc or not re.fullmatch(r"[\w./#?=-]+", target) or target.startswith("/") or ".." in target:
        raise ValueError("expected a repository-relative reference")
    return f'<a href="{escape(target, quote=True)}">{escape(label)}</a>'


def relation_map(graph):
    titles = {node["id"]: node["title"] for node in graph["nodes"]}
    labels = {
        "depends_on": "depends on",
        "interpreted_under": "is interpreted under",
        "source_evidence": "has source evidence",
        "not_implied_by": "does not follow from",
    }
    rows = []
    for edge in graph["edges"]:
        source, target = edge["from"], edge["to"]
        if source not in titles or target not in titles or edge["relation"] not in labels:
            raise ValueError("unknown public relation or endpoint")
        left = link("#" + source, titles[source])
        right = link("#" + target, titles[target])
        label = labels[edge["relation"]]
        rows.append(f'<li>{left}<span>{label} <b aria-hidden="true">&rarr;</b></span>{right}</li>')
    return ('<!-- relations start --><section aria-labelledby="relation-heading">'
            '<h2 id="relation-heading">How the records relate</h2>'
            '<ul class="relation-map">' + "".join(rows) + '</ul></section><!-- relations end -->')


def entry(kind, row):
    parts = [f'<article class="card catalog-card" id="{escape(row["id"])}">',
             f'<span class="kicker">{escape(row["id"])}</span>',
             f'<h2>{escape(row["title"])}</h2>', f'<p>{escape(row["public_summary"])}</p>',
             f'<p class="catalog-meta">{escape(row["status"])}</p>']
    if kind == "challenges":
        parts.extend([f'<p>{escape(row["precise_problem"])}</p>',
                      f'<p>Prerequisites: {escape(", ".join(row["prerequisites"]))}</p>',
                      f'<p>{escape(" ".join(row["success_criteria"]))}</p>',
                      f'<p>{escape(row["failure_record"])}</p>'])
        for resource in row["resources"]:
            parts.append("<p>" + link(resource, resource) + "</p>")
        title = urlencode({"title": f'[{row["id"]}] {row["title"]}'})
        join_query = urlencode({"template": "challenge-participation.yml", "challenge": row["id"]})
        join_url = row["submission"].partition("?")[0] + "?" + join_query + "&" + title
        parts.append("<p>" + link(join_url, "Ask a question or join this challenge") + "</p>")
        parts.append(link(row["submission"] + "&" + title, "Submit evidence on GitHub"))
        if row.get("tracking_issue"):
            parts.append("<p>" + link(row["tracking_issue"], "Discussion and progress: issue #" + row["tracking_issue"].rsplit("/", 1)[1]) + "</p>")
    elif kind == "projects":
        parts.append(link("challenges.html?project=" + row["id"], "Browse challenges"))
    elif kind == "knowledge":
        parts.append(link(row["source"], "View source"))
    else:
        parts.append(f'<p>Target date: {escape(row["target_date"])}</p>')
    return "\n".join(parts + ["</article>"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    pending = {}
    for kind, (catalog, key, host) in CATALOGS.items():
        data = json.loads((ROOT / "data/public" / f"{catalog}.json").read_text(encoding="utf-8"))
        page = ROOT / f"{host}.html"
        original = page.read_text(encoding="utf-8")
        before = pending.get(page, original)
        pattern = "(" + re.escape(f'data-catalog="{kind}"') + "[^>]*>)" + re.escape(START) + ".*?" + re.escape(END)
        rendered = "\n".join([START, *(entry(kind, row) for row in data[key]), END])
        after, count = re.subn(pattern, lambda m: m.group(1) + rendered, before, flags=re.S)
        if count != 1:
            raise ValueError(f"{page.name}: expected one static catalog region")
        if kind == "knowledge":
            after, matches = re.subn(r"<!-- relations start -->.*?<!-- relations end -->",
                                     lambda _: relation_map(data), after, flags=re.S)
            if matches != 1:
                raise ValueError("expected one knowledge relation map")
        if kind == host:
            stamp = escape(data["updated_at"])
            after, count = re.subn(r"<p data-catalog-status>[^<]*</p>",
                                   f"<p data-catalog-status>Snapshot updated {stamp}</p>", after)
            if count != 1:
                raise ValueError(f"{page.name}: missing snapshot date")
        pending[page] = after
    stale = {page: text for page, text in pending.items() if text != page.read_text(encoding="utf-8")}
    if args.check and stale:
        parser.exit(1, "Stale static catalogs: " + ", ".join(p.name for p in stale) + "\n")
    for page, after in stale.items():
        page.write_text(after, encoding="utf-8")


if __name__ == "__main__":
    main()
