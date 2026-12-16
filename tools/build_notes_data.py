#!/usr/bin/env python3
"""Build data/public/notes.json from the public Obsidian vault (obsidian-vault/).

The web notes view (notes.html) renders this file: every note with its properties,
rendered body, outgoing links and backlinks, so wikilinks, backlinks and the graph
work in a browser without Obsidian. Only the public vault is read.
"""

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAULT = ROOT / "obsidian-vault"
OUT = ROOT / "data/public/notes.json"
WIKI = re.compile(r"\[\[([^\]|#]+)(?:\|([^\]]+))?\]\]")
LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+|[\w./#-]+)\)")


def inline(text):
    out = html.escape(text, quote=False)
    out = WIKI.sub(lambda m: f'<a class="wl" href="#{m.group(1).strip()}">{(m.group(2) or m.group(1)).strip()}</a>', out)
    out = LINK.sub(lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    return out


def render(md):
    lines, out, i = md.split("\n"), [], 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) or c == "" for c in cells):
                    rows.append(cells)
                i += 1
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows if any(r))
            out.append(f"<table>{body}</table>")
            continue
        if line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{inline(lines[i][2:])}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        m = re.match(r"(#{1,4})\s+(.*)", line)
        if m:
            level = min(len(m.group(1)) + 1, 4)
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
        elif line.strip():
            out.append(f"<p>{inline(line)}</p>")
        i += 1
    return "".join(out)


def parse(path):
    text = path.read_text(encoding="utf-8")
    props, body = {}, text
    if text.startswith("---\n"):
        end = text.index("\n---\n", 4)
        key = None
        for raw in text[4:end].split("\n"):
            if raw.startswith("  - ") and key:
                props.setdefault(key, []).append(raw[4:].strip())
            elif ":" in raw:
                key, value = raw.split(":", 1)
                value = value.strip().strip('"')
                props[key] = value if value else []
        body = text[end + 5:]
    body = re.split(r"^## Your notes", body, flags=re.M)[0].rstrip()
    title_line = re.search(r"^# (.+)$", body, re.M)
    return props, body, title_line.group(1) if title_line else path.stem


def main():
    notes = {}
    for path in sorted(VAULT.rglob("*.md"), key=lambda p: p.as_posix()):
        props, body, title = parse(path)
        nid = props.get("chain_id") or path.stem
        links = sorted({m.group(1).strip() for m in WIKI.finditer(body)} - {nid})
        notes[nid] = {"id": nid, "title": title, "kind": props.get("kind", "guide"), "status": props.get("status", ""),
                      "importance": props.get("importance", ""), "tags": props.get("tags", []),
                      "html": render(body), "links": links, "backlinks": []}
    for n in notes.values():
        for target in n["links"]:
            if target in notes and n["id"] not in notes[target]["backlinks"]:
                notes[target]["backlinks"].append(n["id"])
    data = {"schema_version": "1.0.0", "source": "obsidian-vault (public export)", "notes": sorted(notes.values(), key=lambda n: n["id"])}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"NOTES: {len(notes)} notes, {sum(len(n['links']) for n in notes.values())} links")
    return 0


if __name__ == "__main__":
    sys.exit(main())
