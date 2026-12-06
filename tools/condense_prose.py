#!/usr/bin/env python3
"""Turn long research-item sections into an icon overview plus collapsible detail.

For every page with <section class="research-item" id=...> blocks:
  * an icon card grid is generated before the article (icon, title, status tags,
    first sentence, link to the section);
  * inside each section the first paragraph stays visible and the remaining
    paragraphs move into <details class="more">.
No text is removed: everything stays in the HTML (and in search indexing).
Idempotent: generated blocks sit between markers and are rebuilt on each run.
"""

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["research.html", "open-problems.html", "research-briefs.html"]
OV_RE = re.compile(r'\s*<!-- overview:start -->.*?<!-- overview:end -->', re.S)
SEC_RE = re.compile(r'(<section class="research-item" id="([^"]+)">)(.*?)(</section>)', re.S)

# Simple 24x24 line icons keyed by a word in the section id; "default" otherwise.
ICONS = {
    "unification": '<circle cx="8" cy="12" r="4"/><circle cx="16" cy="12" r="4"/>',
    "terminology": '<path d="M5 5h14M5 10h14M5 15h9M5 20h6"/>',
    "geometry": '<ellipse cx="12" cy="12" rx="9" ry="5"/><ellipse cx="12" cy="12" rx="3.5" ry="1.6"/>',
    "d4": '<path d="M12 3v18M3 12h18M5.6 5.6l12.8 12.8M18.4 5.6L5.6 18.4"/>',
    "level": '<path d="M12 4l8 15H4z"/>',
    "s4": '<path d="M5 7h10l-3-3M19 17H9l3 3"/>',
    "spacetime": '<path d="M4 20V4M4 20h16M4 20l12-12"/>',
    "gauge": '<circle cx="12" cy="12" r="8"/><path d="M12 4v16M4 12h16"/>',
    "matter": '<path d="M7 4c6 0 10 4 10 8s-4 8-10 8"/><path d="M11 8c2 1 3 2.5 3 4s-1 3-3 4"/>',
    "gravity": '<path d="M3 8c4 0 5 9 9 9s5-9 9-9"/>',
    "poisson": '<circle cx="6" cy="7" r="1.5"/><circle cx="15" cy="5" r="1.5"/><circle cx="10" cy="13" r="1.5"/><circle cx="18" cy="15" r="1.5"/><circle cx="7" cy="19" r="1.5"/>',
    "continuum": '<path d="M3 12c3-6 6-6 9 0s6 6 9 0"/>',
    "reflection": '<path d="M12 3v18M8 7l-4 5 4 5M16 7l4 5-4 5"/>',
    "lean": '<path d="M5 12l4 4 10-10"/>',
    "default": '<circle cx="12" cy="12" r="8"/><path d="M12 8v5M12 16v.5"/>',
}


def icon_for(sid):
    for key, path in ICONS.items():
        if key in sid.lower():
            return path
    return ICONS["default"]


def first_sentence(text):
    plain = html.unescape(re.sub(r"<[^>]+>", "", text)).strip()
    m = re.match(r"(.{20,220}?[.!?])(\s|$)", plain)
    return (m.group(1) if m else plain[:200]).strip()


def condense_section(inner):
    if '<details class="more">' in inner:
        return inner
    paras = list(re.finditer(r"<p\b.*?</p>", inner, re.S))
    if len(paras) < 2:
        return inner
    start, end = paras[1].start(), paras[-1].end()
    return inner[:start] + '<details class="more"><summary>Full statement</summary>' + inner[start:end] + "</details>" + inner[end:]


def process(path):
    text = path.read_bytes().decode("utf-8")
    text = OV_RE.sub("", text)
    cards = []

    def repl(m):
        open_tag, sid, inner, close = m.groups()
        title = re.search(r"<h2[^>]*>(.*?)</h2>", inner, re.S)
        tags = re.search(r'<div class="meta">(.*?)</div>', inner, re.S)
        para = re.search(r"<p\b[^>]*>(.*?)</p>", inner, re.S)
        if title:
            cards.append(
                f'<a class="ov-card" href="#{sid}"><svg viewBox="0 0 24 24" aria-hidden="true">{icon_for(sid)}</svg>'
                f'<span class="ov-title">{re.sub(r"<[^>]+>", "", title.group(1)).strip()}</span>'
                f'<span class="ov-tags">{tags.group(1) if tags else ""}</span>'
                f'<span class="ov-line">{html.escape(first_sentence(para.group(1))) if para else ""}</span></a>')
        return open_tag + condense_section(inner) + close

    text = SEC_RE.sub(repl, text)
    if cards:
        grid = '\n<!-- overview:start --><div class="ov-grid" aria-label="Overview">' + "".join(cards) + "</div><!-- overview:end -->"
        anchor = re.search(r'<article class="prose">', text)
        if anchor:
            text = text[:anchor.start()] + grid + "\n    " + text[anchor.start():]
    path.write_bytes(text.encode("utf-8"))
    return len(cards)


if __name__ == "__main__":
    for name in PAGES:
        p = ROOT / name
        if p.exists() and 'class="research-item"' in p.read_text(encoding="utf-8"):
            print(name, process(p), "sections")
    sys.exit(0)
