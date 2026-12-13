#!/usr/bin/env python3
"""Render the author page (author.html) from data/public/citations.json.

Every work, date and server comes from the weekly ORCID-based discovery in
tools/track_citations.py; nothing on the page is typed by hand except the area
names, which are assigned from the work titles by the rules in AREAS.
"""

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/public/citations.json"
PAGE = ROOT / "author.html"
START, END = "<!-- AUTO:AUTHOR:START -->", "<!-- AUTO:AUTHOR:END -->"

# (key, label, one-line scope, colour, title pattern); first match wins
AREAS = [
    ("hp", "Hilbert–Pólya operator model",
     "A geometric operator model for the zeros of the zeta function, with Lean 4 code and interval certificates.",
     "var(--violet)", r"hilbert"),
    ("susy", "Supersymmetry and adinkras",
     "Adinkra graphs, holoraumy and supermultiplet structure, with S. James Gates Jr. and co-authors.",
     "#ff9f6b", r"susy|adinkra|holoraumy|supermultiplet"),
    ("torus", "Emergent spacetime and gauge structure",
     "A discrete torus-node model for spacetime, gravity and gauge groups, with a Lean 4 formal core.",
     "var(--cyan)", r"torus-node model|torus-node: |^torus-node"),
    ("nt", "Computational number theory",
     "Numerical studies of the Collatz map, Fermat's last theorem and Catalan–Mersenne primality.",
     "var(--gold)", r"collatz|fermat|mersenne|primality"),
    ("qp", "Quantum and mathematical physics",
     "Inverse scattering in one dimension and a fermionic wave equation on the ring.",
     "var(--green)", r"scattering|fermionic|wave equation"),
    ("graph", "Graph algorithms",
     "A spectral (normal-frequency) test for the maximum clique of a clique complex.",
     "var(--rose)", r"clique"),
    ("astro", "Astronomical data analysis",
     "Multi-Gaussian fitting of multi-band photometry and photometric redshifts.",
     "#8fb3ff", r"photometr|redshift"),
]
OTHER = ("other", "Other work", "", "var(--muted)", None)
LINKS = [
    ("ORCID", "https://orcid.org/{orcid}"),
    ("INSPIRE-HEP", "https://inspirehep.net/authors/2806404"),
    ("ResearchGate", "https://www.researchgate.net/profile/Youngik-Lee"),
    ("SciProfiles", "https://sciprofiles.com/profile/3534191"),
    ("GitHub", "https://github.com/s6ygleee"),
    ("arXiv", "https://arxiv.org/search/?searchtype=author&query=Lee%2C+Youngik"),
    ("Zenodo", "https://zenodo.org/search?q=metadata.creators.person_or_org.identifiers.identifier%3A{orcid}"),
]
CODE = [
    ("Torus-Node Lean 4", "https://github.com/s6ygleee/torus-node-lean4", "Formal core of the Torus-Node model"),
    ("Hilbert–Pólya Lean 4", "https://github.com/s6ygleee/hilbert-polya-lean4", "Partial formalisation and interval certificates"),
]

esc = lambda s: html.escape(str(s), quote=True)


def area_of(work):
    t = work["title"].lower()
    return next((a for a in AREAS if re.search(a[4], t)), OTHER)


def coauthors(work):
    names = {n for r in work["records"] for n in r.get("authors", [])}
    names = [n for n in sorted(names) if n.lower() not in ("youngik", "lee") and "youngik" not in n.lower()]
    return ("with " + ", ".join(names)) if names else ""


def link_of(work):
    r = work["records"][-1]
    return "https://doi.org/" + r["doi"]


def timeline(works, years):
    used = [a for a in AREAS + [OTHER] if any(area_of(w) is a for w in works)]
    left, top, row, w_ = 250, 34, 34, 960
    span = max(years[-1] - years[0], 1)
    x = lambda d: left + (int(d[:4]) - years[0] + (int(d[5:7]) - 0.5) / 12) / (span + 1) * (w_ - left - 70)
    h = top + row * len(used) + 10
    out = [f'<svg class="au-timeline" viewBox="0 0 {w_} {h}" role="img" aria-labelledby="au-tl-title">',
           '<title id="au-tl-title">Works by research area and year</title>']
    for y in range(years[0], years[-1] + 2):
        gx = left + (y - years[0]) / (span + 1) * (w_ - left - 70)
        out.append(f'<line class="au-grid" x1="{gx:.1f}" y1="{top - 12}" x2="{gx:.1f}" y2="{h - 6}"/>')
        if y <= years[-1]:
            out.append(f'<text class="au-year" x="{gx + 4:.1f}" y="{top - 18}">{y}</text>')
    for i, a in enumerate(used):
        cy = top + row * i + row / 2
        out.append(f'<text class="au-area" x="{left - 14}" y="{cy + 4:.1f}" text-anchor="end">{esc(a[1])}</text>')
        out.append(f'<line class="au-lane" x1="{left}" y1="{cy:.1f}" x2="{w_ - 20}" y2="{cy:.1f}"/>')
        seen = {}
        for w in sorted((w for w in works if area_of(w) is a), key=lambda w: w["first"]):
            base = x(w["first"])
            k = round(base / 16)
            cx = base + seen.get(k, 0) * 16  # nudge marks that share a month
            seen[k] = seen.get(k, 0) + 1
            shape = (f'<rect x="{cx - 6:.1f}" y="{cy - 6:.1f}" width="12" height="12" rx="2" transform="rotate(45 {cx:.1f} {cy:.1f})"/>'
                     if w["cls"] == "software" else f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7"/>')
            out.append(f'<a href="{esc(link_of(w))}" style="--c:{a[3]}"><title>{esc(w["title"])} ({w["first"][:4]})</title>{shape}</a>')
    out.append("</svg>")
    return "".join(out)


def render(data):
    works = sorted(data["works"], key=lambda w: (w["first"], w["title"]))
    years = sorted({int(w["first"][:4]) for w in works})
    years = list(range(years[0], max(years[-1], int(data["updated_at"][:4])) + 1))
    servers = sorted({s for w in works for s in w["servers"]})
    papers = [w for w in works if w["cls"] != "software"]
    stats = [
        (len(papers), "Papers", "Merged across versions and servers"),
        (len(works) - len(papers), "Software records", "Lean 4 and reproduction data"),
        (f"{years[0]}–{years[-1]}", "Active years", "First to latest public record"),
        (len(servers), "Publication servers", " · ".join(servers)),
        (sum(w["citations"] for w in works), "External citations", "Tracked weekly"),
    ]
    chips = "".join(f'<a class="au-id" href="{esc(u.format(orcid=data["orcid"]))}">{esc(n)}</a>' for n, u in LINKS)
    area_cards = []
    for a in AREAS + [OTHER]:
        mine = [w for w in works if area_of(w) is a]
        if not mine:
            continue
        items = "".join(f'<li><a href="{esc(link_of(w))}">{esc(w["title"])}</a> <small>{w["first"][:4]} · {esc(" · ".join(w["servers"]))}{" · software" if w["cls"] == "software" else ""}{" · " + esc(coauthors(w)) if coauthors(w) else ""}</small></li>'
                        for w in sorted(mine, key=lambda w: w["first"], reverse=True))
        area_cards.append(f'<article class="card au-card" style="--c:{a[3]}"><h3><span class="au-dot" aria-hidden="true"></span>{esc(a[1])}</h3>'
                          f'{f"<p>{esc(a[2])}</p>" if a[2] else ""}<ul>{items}</ul></article>')
    rows = []
    for w in sorted(works, key=lambda w: (w["first"], w["title"]), reverse=True):
        recs = {}
        for r in w["records"]:
            recs[r["server"]] = r
        chips_w = "".join(f'<a class="cit-chip" href="https://doi.org/{esc(r["doi"])}">{esc(s)}</a>' for s, r in recs.items())
        rows.append(f'<tr><td>{w["first"][:4]}</td><th scope="row"><span class="au-dot" style="--c:{area_of(w)[3]}" aria-hidden="true"></span>'
                    f'<a href="{esc(link_of(w))}">{esc(w["title"])}</a></th><td>{"Software" if w["cls"] == "software" else "Paper"}</td>'
                    f'<td><div class="cit-chips">{chips_w}</div></td><td class="cit-num">{w["citations"]}</td></tr>')
    code = "".join(f'<a class="tool-tile" href="{esc(u)}"><b>{esc(n)}</b><span>{esc(d)}</span></a>' for n, u, d in CODE)
    return f'''{START}
<section class="section compact" aria-labelledby="au-profile"><div class="shell">
  <h2 class="visually-hidden" id="au-profile">Profile</h2>
  <div class="au-ids" aria-label="Author identifiers">{chips}</div>
  <div class="glance-stats au-stats">{"".join(f"<div><strong>{esc(v)}</strong><span>{esc(k)}</span><small>{esc(d)}</small></div>" for v, k, d in stats)}</div>
</div></section>
<section class="section compact" aria-labelledby="au-timeline-title"><div class="shell">
  <div class="section-head"><div><span class="kicker">Timeline</span><h2 id="au-timeline-title">Research areas over time</h2></div><p>Each mark is one work at its first public date: circles are papers, diamonds are software records. Select a mark to open it.</p></div>
  <div class="au-timeline-wrap" tabindex="0" aria-label="Timeline, scrolls sideways on small screens">{timeline(works, years)}</div>
  <script>(function(){{var t=document.querySelector('.au-timeline-wrap');if(t)t.scrollLeft=t.scrollWidth;}})();</script>
</div></section>
<section class="section compact" aria-labelledby="au-areas-title"><div class="shell">
  <div class="section-head"><div><span class="kicker">Research areas</span><h2 id="au-areas-title">What the work covers</h2></div></div>
  <div class="grid three">{"".join(area_cards)}</div>
</div></section>
<section class="section compact" aria-labelledby="au-works-title"><div class="shell">
  <div class="section-head"><div><span class="kicker">All works</span><h2 id="au-works-title">Publication list</h2></div><p>Versions and copies on several servers are merged into one line. Citation counts exclude self-citations; details are in the <a href="research-record.html#citations">citation tracker</a>.</p></div>
  <div class="table-scroll"><table class="cit-table au-table"><thead><tr><th scope="col">Year</th><th scope="col">Title</th><th scope="col">Type</th><th scope="col">Where</th><th scope="col">Cited</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
</div></section>
<section class="section compact" aria-labelledby="au-code-title"><div class="shell">
  <div class="section-head"><div><span class="kicker">Code</span><h2 id="au-code-title">Formal verification repositories</h2></div></div>
  <div class="tool-tiles au-code">{code}</div>
  <p class="cit-note">Generated from ORCID-linked public records (Crossref, DataCite, arXiv), last checked {esc(data["updated_at"][:10])}. Affiliations and roles are not listed here; see the ORCID record.</p>
</div></section>
{END}'''


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    text = PAGE.read_text(encoding="utf-8").replace("\r\n", "\n")
    block = render(data)
    pattern = re.escape(START) + ".*?" + re.escape(END)
    if not re.search(pattern, text, flags=re.S):
        raise SystemExit("author.html has no AUTO:AUTHOR block")
    PAGE.write_text(re.sub(pattern, lambda _: block, text, flags=re.S), encoding="utf-8")
    print(f"AUTHOR PAGE: {len(data['works'])} works rendered")
    return 0


if __name__ == "__main__":
    sys.exit(main())
