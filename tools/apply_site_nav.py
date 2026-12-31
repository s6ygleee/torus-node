#!/usr/bin/env python3
"""Apply one navigation bar and one footer sitemap to every HTML page.

The structure below is the single source of the site map. Run after adding a
page; tests/test_site_nav.py fails when a page drifts from it.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from page_purpose import ICONS, PURPOSE  # noqa: E402

# (top-level label, landing page, [(page, label), ...])
SECTIONS = [
    ("Status", "logic-chain.html", [("logic-chain.html", "Logic chain"), ("control-center.html", "Research map, milestones and work board"), ("notes.html", "Research notes")]),
    ("Theory", "research.html", [("research.html", "The theory"), ("hilbert-polya.html", "Hilbert–Pólya operator"), ("open-problems.html", "Open problems"), ("knowledge.html", "Knowledge graph"), ("terminology.html", "Terminology")]),
    ("Lab", "lab.html", [("lab.html", "Interactive lab")]),
    ("Contribute", "contribute.html", [("contribute.html", "How to contribute"), ("for-researchers.html", "For researchers"), ("challenges.html", "Open work and projects"), ("community.html", "Community")]),
    ("Records", "publications.html", [("publications.html", "Publications"), ("verification.html", "Verification"), ("research-record.html", "Research record"), ("priority-record.html", "Priority record"), ("connections.html", "Related research"), ("updates.html", "Updates")]),
    ("About", "about.html", [("about.html", "About"), ("author.html", "Author")]),
]
SKIP = {"404.html", "research-briefs.html", "projects.html", "roadmap.html"}  # moved-page stubs
NAV_RE = re.compile(r'<nav class="site-nav"[^>]*>.*?</nav>', re.S)
MAP_RE = re.compile(r'\s*<!-- sitemap:start -->.*?<!-- sitemap:end -->', re.S)
TABS_RE = re.compile(r'\s*<!-- tabs:start -->.*?<!-- tabs:end -->', re.S)
PURPOSE_RE = re.compile(r'\s*<!-- purpose:start -->.*?<!-- purpose:end -->', re.S)
HEADER_END_RE = re.compile(r'(<header class="site-header">.*?</header>)', re.S)
SCRIPTS = ['<script src="assets/js/page-index.js" defer></script>',
           '<script src="assets/js/id-glossary.js" defer></script>']
FULL_FOOTER_RE = re.compile(r'<footer class="site-footer">.*?</footer>', re.S)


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
    rows = []
    for label, _, pages in SECTIONS:
        links = ' '.join(f'<a href="{p}">{t}</a>' for p, t in pages)
        rows.append(f'<p><b>{label}</b> {links}</p>')
    rows.append('<p><b>Tools</b> <a href="https://github.com/s6ygleee/torus-node">GitHub</a> '
                '<a href="notes.html">Obsidian notes</a> '
                '<a href="control-center.html#work-board">Linear work board</a></p>')
    return ('\n<!-- sitemap:start --><nav class="footer-sitemap" aria-label="Site map">'
            + ''.join(rows) + '</nav><!-- sitemap:end -->')


def footer_html():
    return ('<footer class="site-footer"><div class="shell">' + sitemap_html() +
            '\n<p class="footer-cite">The Torus-Node model and this portal are the work of Youngik (Tom) Lee '
            '(<a href="https://orcid.org/0000-0002-8993-7726">ORCID 0000-0002-8993-7726</a>). '
            'Cite as: Lee, Y. (2026). A Torus-Node Model for Emergent Spacetime, Gravity, and Gauge Structure. '
            'Preprints.org, <a href="https://www.preprints.org/manuscript/202611.0941">preprints202611.0941</a>; '
            'Lean 4 archive <a href="https://doi.org/10.5281/zenodo.23863513">doi:10.5281/zenodo.23863513</a>. '
            'Reuse of text and data requires this attribution.</p>'
            '\n<div class="footer-note"><span>&copy; <span data-year></span> Youngik (Tom) Lee · Independent theoretical research; '
            'no unverified affiliations or endorsements. Text and data <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, code MIT.</span><span><a href="data/public/logic-chain.json">Public data</a> · '
            '<a href="https://github.com/s6ygleee/torus-node">Source</a> · <a href="CITATION.cff">Cite</a></span></div>'
            '</div></footer>')


def purpose_html(page):
    if page not in PURPOSE:
        return ''
    icon, what, do = PURPOSE[page]
    return ('\n<!-- purpose:start --><div class="page-purpose"><div class="shell"><svg viewBox="0 0 24 24" aria-hidden="true">'
            + ICONS[icon] + f'</svg><p><b>{what}</b> <span>{do}</span></p></div></div><!-- purpose:end -->')


def tabs_html(page):
    for label, _, pages in SECTIONS:
        names = [p for p, _ in pages]
        if page in names:
            links = ''.join(f'<a href="{p}"' + (' aria-current="page"' if p == page else '') + f'>{t}</a>' for p, t in pages)
            return f'\n<!-- tabs:start --><nav class="section-tabs" aria-label="{label} pages"><div class="shell">{links}</div></nav><!-- tabs:end -->'
    return ''


def pages():
    return sorted(p for p in ROOT.glob('*.html') if p.name not in SKIP)


def apply(check_only=False):
    drift = []
    for path in pages():
        raw = path.read_bytes().decode('utf-8')
        text = raw.replace('\r\n', '\n')
        new = text
        if NAV_RE.search(new):
            new = NAV_RE.sub(lambda _: nav_html(path.name), new, count=1)
        new = MAP_RE.sub('', new)
        new = TABS_RE.sub('', new)
        new = PURPOSE_RE.sub('', new)
        tabs = tabs_html(path.name) + purpose_html(path.name)
        if tabs and HEADER_END_RE.search(new):
            new = HEADER_END_RE.sub(lambda m: m.group(1) + tabs, new, count=1)
        for script in SCRIPTS:
            if script not in new and '</head>' in new:
                new = new.replace('</head>', '  ' + script + '\n</head>', 1)
        new = FULL_FOOTER_RE.sub(lambda _: footer_html(), new, count=1)
        if new != text:
            drift.append(path.name)
        if new != raw and not check_only:
            if True:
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
