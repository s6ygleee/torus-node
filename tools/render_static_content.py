#!/usr/bin/env python3
"""Write the data-driven text of three pages into their HTML.

The logic chain, related research and research notes pages are drawn in the browser
from data/public/*.json. This tool renders the same rows into the HTML, so readers
without JavaScript and search engines see them too. The page scripts replace the
rows with identical ones. Run it after changing any of those data files.

Usage: python tools/render_static_content.py [--check]
"""

import json
import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/public"
NAME = {"proved": "Proved (finite)", "conditional": "Conditional", "open": "Open", "consistent": "Consistent",
        "untested": "Untested", "failed": "Not reproduced", "internal": "Internal or declared"}
RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}
KIND = {"guide": "Start", "chain-step": "Chain steps", "branch-point": "Branch points",
        "prediction": "Predictions", "experiment": "Experiments"}


def load(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def text(value):
    return escape(str(value), quote=False)


def link(label, href):
    return f'<a href="{escape(href)}">{text(label)}</a>'


def row(cells, labels):
    """One table row; a cell given as a (class, html) pair is already escaped."""
    out = []
    for cell, label in zip(cells, labels, strict=True):
        cls, body = cell if isinstance(cell, tuple) else ("", text(cell))
        out.append(f'<td{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} data-l="{label}">{body}</td>')
    return "<tr>" + "".join(out) + "</tr>"


def status(kind, label):
    return ("nowrap", f'<span class="lc-dot" style="background:var(--{kind})"></span>{text(label)}')


def logic_chain():
    d, exps, watch = load("logic-chain"), load("experiments"), load("literature-watch")
    weak = [(n["importance"], n["id"], n["title"], n["evidence"], n["status"], n.get("track", ""))
            for n in d["nodes"] if n["status"] in ("open", "conditional")]
    weak += [(j["importance"], j["id"], j["at"], j["selector"], j["status"], "")
             for j in d["junctions"] if j["status"] != "internal"]
    weak.sort(key=lambda w: (RANK[w[0]], w[1]))
    weak_rows = []
    for importance, ident, title, why, st, track in weak:
        cls, body = status(st, NAME[st])
        if track:
            # The track cards get their own anchors only after control-center.js runs.
            body += " · " + link(track, "control-center.html#research-tracks")
        weak_rows.append(row([importance, ident, title, why, (cls, body)],
                             ["Importance", "ID", "Weak point", "Why it is weak", "Status"]))
    exp_rows = [row([x["name"], x["location"], f'{x["status"]} (checked {x["checked"]})', x["coverage"],
                     ", ".join(x["predictions"]), ("", "".join(link(s["label"], s["url"]) + "<br>" for s in x["sources"]))],
                    ["Experiment", "Where", "Status", "Coverage", "Predictions", "Source"]) for x in exps["experiments"]]
    pred_rows = [row([p["id"], p["title"], p["path"], p["value"], p["comparison"], status(p["status"], p["verdict"])],
                     ["ID", "Output", "Route", "Model value", "Comparison", "Verdict"]) for p in d["predictions"]]
    junction_rows = [row([j["id"] + " " + j["at"], j["arms"], j["selector"], status(j["status"], NAME[j["status"]])],
                         ["Branch", "Arms", "What selects", "Status"]) for j in d["junctions"]]

    def count(kind):
        return sum(p["status"] == kind for p in d["predictions"])

    verdict = [(count("refuted"), "refuted predictions"), (count("consistent"), "consistent, not refuted"),
               (count("untested"), "untested"), (count("failed"), "sectors not reproduced or without prediction"),
               (len(d["junctions"]), "branch points"), (sum(n["status"] == "open" for n in d["nodes"]), "open bridges")]
    new = sum(bool(e.get("new")) for q in watch["queries"] for e in q["entries"])
    return {
        "lc-status": text(f'Snapshot {d["source_version"]}, based on {d["manuscript"]["label"]}'),
        "lc-verdict": "".join(f"<div><strong>{v}</strong><span>{text(c)}</span></div>" for v, c in verdict),
        "lc-weak": "".join(weak_rows), "lc-exp": "".join(exp_rows), "lc-predictions": "".join(pred_rows),
        "lc-junctions": "".join(junction_rows), "lc-rule": text(d["reading_rule"]),
        "lc-watch": text(f'Literature watch last run {watch["updated_at"][:10]} ({new} new papers since the previous run).'),
        "lc-sources": "".join(f'<li>{link(s["label"], s["url"])}</li>' for s in d["sources"]),
    }


def connections():
    exps, watch = load("experiments"), load("literature-watch")
    rows = [row([("", link(e["title"], e["url"])), e["published"], ", ".join(q["predictions"]), "new" if e.get("new") else ""],
                ["Paper", "Date", "Related to", "Since last run"]) for q in watch["queries"] for e in q["entries"]]
    checked = max(x["checked"] for x in exps["experiments"])
    return {
        "cx-meta": text(f'Literature watch {watch["updated_at"][:10]} via the arXiv API; experiments checked {checked}.'),
        "cx-papers": "".join(rows),
    }


def plain(markup):
    joined = re.sub(r"</t[dr]>|</li>|</p>|</h\d>", " ", markup)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", joined)).strip()


def note_index():
    """Every note, grouped by kind, with its opening paragraph."""
    groups = {kind: [] for kind in KIND}
    outcome = {p["id"]: f'{p["verdict"]}. {p["value"]}' for p in load("logic-chain")["predictions"]}
    for note in load("notes")["notes"]:
        if note["kind"] == "guide":
            continue
        paragraphs = [plain(p) for p in re.findall(r"<p>(.*?)</p>", note["html"], flags=re.S)]
        summary = text(outcome[note["id"]]) if note["id"] in outcome else next((p for p in paragraphs if len(p.split()) > 3), "")
        groups[note["kind"]].append(
            f'<li><a href="#{escape(note["id"])}">{text(note["title"])}</a>' + (f"<span>{summary}</span>" if summary else "") + "</li>")
    anchors = "".join(f'<span id="{escape(n["id"])}"></span>' for n in load("notes")["notes"] if n["kind"] != "guide")
    return {
        "notes-anchors": anchors,
        "notes-index": "".join(f'<h3>{KIND[kind]}</h3><ul class="notes-index-list">{"".join(items)}</ul>'
                               for kind, items in groups.items() if items),
    }


PAGES = {"logic-chain.html": logic_chain, "connections.html": connections, "notes.html": note_index}


def fill(page, blocks):
    for name, body in blocks.items():
        start, end = f"<!-- static:{name}:start -->", f"<!-- static:{name}:end -->"
        if page.count(start) != 1 or page.count(end) != 1:
            raise SystemExit(f"Marker {name} is missing or repeated")
        head, rest = page.split(start)
        page = head + start + body + end + rest.split(end)[1]
    return page


def main(check):
    stale = []
    for name, build in PAGES.items():
        path = ROOT / name
        old = path.read_text(encoding="utf-8")
        new = fill(old, build())
        if new != old:
            stale.append(name)
            if not check:
                path.write_text(new, encoding="utf-8", newline="\n")
    if check and stale:
        print("STATIC CONTENT OUT OF DATE: " + ", ".join(stale) + "; run tools/render_static_content.py")
        return 1
    print(f"STATIC CONTENT {'CHECK PASSED' if check else 'RENDERED'}: {len(PAGES)} pages")
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
