#!/usr/bin/env python3
"""Apply one navigation bar and one footer sitemap to every HTML page.

The structure below is the single source of the site map. Run after adding a
page; tests/test_site_nav.py fails when a page drifts from it.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# (top-level label, landing page, [(page, label), ...])
SECTIONS = [
    ("Logic Chain", "logic-chain.html", [("logic-chain.html", "Axioms to predictions"), ("control-center.html", "Research map and gaps"), ("roadmap.html", "Roadmap")]),
    ("Theory", "research.html", [("research.html", "The theory"), ("research-briefs.html", "Research briefs"), ("open-problems.html", "Open problems"), ("knowledge.html", "Knowledge graph")]),
    ("Lab", "lab.html", [("lab.html", "Interactive lab")]),
    ("Participate", "workflow.html", [("workflow.html", "How it works"), ("challenges.html", "Open work"), ("projects.html", "Projects"), ("contribute.html", "Submit a result"), ("community.html", "Community")]),
    ("Records", "publications.html", [("publications.html", "Publications"), ("verification.html", "Verification"), ("research-record.html", "Research record"), ("connections.html", "Related research"), ("updates.html", "Updates")]),
    ("About", "about.html", [("about.html", "About")]),
]
SKIP = {"404.html"}
NAV_RE = re.compile(r'<nav class="site-nav"[^>]*>.*?</nav>', re.S)
MAP_RE = re.compile(r'\s*<!-- sitemap:start -->.*?<!-- sitemap:end -->', re.S)
FOOTER_RE = re.compile(r'(<footer class="site-footer"><div class="shell">)')


def section_of(page):
    for label, _, pages in SECTIONS:
        if page in [p for p, _ in pages]:
            return label
    return None


def nav_html(page):
    current = section_of(page)
    links = []
    for label, landing, _ in SECTIONS:
        attr = (' aria-current="page"' if page == landing else ' aria-current="true"') if label == current else ''
        links.append(f'<a href="{landing}"{attr}>{label}</a>')
    return '<nav class="site-nav" id="site-nav" aria-label="Primary navigation">' + ''.join(links) + '</nav>'


def sitemap_html():
    cols = []
    for label, _, pages in SECTIONS:
        items = ''.join(f'<li><a href="{p}">{t}</a></li>' for p, t in pages)
        cols.append(f'<div><h2>{label}</h2><ul>{items}</ul></div>')
    return ('\n<!-- sitemap:start --><nav class="footer-sitemap" aria-label="Site map">'
            + ''.join(cols) + '</nav><!-- sitemap:end -->')


def pages():
    return sorted(p for p in ROOT.glob('*.html') if p.name not in SKIP)


def apply(check_only=False):
    drift = []
    for path in pages():
        text = path.read_bytes().decode('utf-8')
        new = text
        if NAV_RE.search(new):
            new = NAV_RE.sub(lambda _: nav_html(path.name), new, count=1)
        new = MAP_RE.sub('', new)
        if FOOTER_RE.search(new):
            new = FOOTER_RE.sub(lambda m: m.group(1) + sitemap_html(), new, count=1)
        if new != text:
            drift.append(path.name)
            if not check_only:
                path.write_bytes(new.encode('utf-8'))
    return drift


def all_pages():
    return [p for _, _, ps in SECTIONS for p, _ in ps]


if __name__ == '__main__':
    check = '--check' in sys.argv
    missing = [p for p in all_pages() if not (ROOT / p).exists()]
    if missing:
        print('Missing pages in site map:', ', '.join(missing))
        sys.exit(1)
    changed = apply(check_only=check)
    if check and changed:
        print('Navigation drift:', ', '.join(changed))
        sys.exit(1)
    print(('NAV CHECK PASSED' if check else 'NAV APPLIED') + f': {len(pages())} pages')
