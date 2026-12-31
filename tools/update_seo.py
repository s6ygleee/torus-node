#!/usr/bin/env python3
"""Render consistent discoverability metadata into the static pages."""
from __future__ import annotations
import html
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.levakuda.com/torus-node/"
IMAGE = BASE + "assets/images/torus-node-social.png"
PAGE_IMAGES = {  # page-specific share images: (url, alt)
    "index.html": (BASE + "assets/images/home-social.jpg",
                   "Torus-Node in five steps: flat torus cells, four directions, gauge forces, gravity and numbers to test, each with its proof status"),
    "logic-chain.html": (BASE + "assets/images/logic-chain-social.jpg",
                         "The Torus-Node logic chain: 10 steps from axioms to predictions marked proved or conditional, with branch points"),
    "lab.html": (BASE + "assets/images/lab-social.jpg",
                 "Torus-Node interactive lab: a torus with sliders for the top-quark mass bound and the axion mass against haloscope ranges"),
    "hilbert-polya.html": (BASE + "assets/images/hilbert-polya-social.jpg",
                           "A Hilbert-Polya operator from the torus-node model: the first eight zeta zeros on the critical line beside a flat torus"),
}
DATA = json.loads((ROOT / "assets/data/research-metadata.json").read_text(encoding="utf-8-sig"))
AUTHOR_CITATION = "Lee, Youngik (Tom)"
ORCID = "0000-0002-8993-7726"
TORUS_PAPER = {
    "citation_title": DATA["preprint"]["title"],
    "citation_publication_date": "2026/11/16",
    "citation_online_date": DATA["preprint"]["posted_date"].replace("-", "/"),
    "citation_doi": DATA["preprint"]["doi"],
    "citation_publisher": "Preprints.org",
    "citation_abstract_html_url": DATA["preprint"]["landing_url"],
}
HP_PAPER = {
    "citation_title": "A geometric and physical model for the Hilbert–Pólya operator: the torus-node vacuum, the rate of realization and shape resonances",
    "citation_publication_date": "2026/11/30",
    "citation_doi": "10.5281/zenodo.24651294",
    "citation_publisher": "Zenodo",
    "citation_abstract_html_url": "https://doi.org/10.5281/zenodo.24651294",
}
CITATION_PAGES = {"index.html": TORUS_PAPER, "research.html": TORUS_PAPER,
                  "publications.html": TORUS_PAPER, "hilbert-polya.html": HP_PAPER}


def citation_tags(filename: str) -> str:
    paper = CITATION_PAGES.get(filename)
    if not paper:
        return ""
    tags = [("citation_title", paper["citation_title"]), ("citation_author", AUTHOR_CITATION),
            ("citation_author_orcid", "https://orcid.org/" + ORCID)]
    tags += [(k, v) for k, v in paper.items() if k != "citation_title"]
    return "".join(f'\n  <meta name="{k}" content="{html.escape(v, quote=True)}">' for k, v in tags)

SITEMAP = ROOT / "sitemap.xml"


def lastmod(url: str) -> str | None:
    """The page's own modification date, as recorded in the sitemap."""
    found = re.search(re.escape(f"<loc>{url}</loc><lastmod>") + "([0-9-]+)", SITEMAP.read_text(encoding="utf-8"))
    return found.group(1) if found else None


def changed(filename: str) -> bool:
    """True when the page differs from the last commit."""
    result = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", filename], cwd=ROOT, capture_output=True)
    return result.returncode == 1


def stamp(url: str) -> bool:
    """Set today's UTC date on a changed page; report whether the date moved."""
    today = datetime.now(timezone.utc).date().isoformat()
    if lastmod(url) in (None, today):
        return False
    old = SITEMAP.read_text(encoding="utf-8")
    head = f"<loc>{url}</loc><lastmod>"
    new = re.sub(re.escape(head) + "[0-9-]+", lambda _: head + today, old)
    SITEMAP.write_text(new, encoding="utf-8", newline="\n")
    return True


PAGES = {
    "index.html": ("Torus-Node Model | Emergent Spacetime & Quantum Gravity", "The Torus-Node model: independent research on emergent spacetime, quantum gravity, gauge structure and grand unification (GUT, TOE). Finite core checked in Lean 4.", ""),
    "research.html": ("Torus-Node Theory | Torus Theory, Quantum Gravity, GUT & TOE", "The Torus-Node theory, a torus theory of emergent spacetime, quantum gravity and gauge structure, with its grand unified theory (GUT) and theory of everything (TOE) limits.", "research.html"),
    "publications.html": ("Torus-Node Preprint, Lean 4 Archive & Citations", "The Torus-Node model preprint by Youngik (Tom) Lee, archived Lean 4 releases with DOIs, and how to cite them.", "publications.html"),
    "research-record.html": ("Torus-Node Papers & Releases: Versioned Research Record", "Every version of the Torus-Node and Hilbert–Pólya papers, Lean releases and archives, and the independent work they reference.", "research-record.html"),
    "priority-record.html": ("Torus-Node Priority Record: Dated Public Sources and DOIs", "Dated public records of the Torus-Node model and the Hilbert–Pólya operator model by Youngik (Tom) Lee: first record of each core idea, every version with its DOI, and how to check a date.", "priority-record.html"),
    "verification.html": ("Lean 4 Verification of the Torus-Node Model", "What Lean 4 has checked in the Torus-Node model, what it has not, the axioms used, and how to reproduce the formal verification.", "verification.html"),
    "open-problems.html": ("Open Problems in Emergent Spacetime & Quantum Gravity | Torus-Node", "Seven open Torus-Node problems: continuum limit, reflection positivity, D4 stability, S4 gauge representations, emergent gravity, and how to verify a result.", "open-problems.html"),
    "community.html": ("Torus-Node Research Community | Open Physics Collaboration", "GitHub Discussions, Issues, Pull Requests, and evidence-based scientific exchange for the Torus-Node research program.", "community.html"),
    "for-researchers.html": ("For Researchers: Verify, Test or Extend the Torus-Node Model", "Starter tasks with stated time, open problems with exact statements, testable predictions and how contributions to the Torus-Node model are credited.", "for-researchers.html"),
    "contribute.html": ("Submit a Lean Proof, Counterexample or Reproduction | Torus-Node", "Where to submit each kind of result: Lean proofs, reproductions, counterexamples, calculations and new theorems, with one GitHub form per type.", "contribute.html"),
    "updates.html": ("Torus-Node Research Updates | Preprints & Lean Releases", "UTC-dated publication, software, verification, and portal updates for the Torus-Node research initiative.", "updates.html"),
    "about.html": ("About the Torus-Node Research Initiative | Youngik (Tom) Lee", "The Torus-Node Research Initiative is independent theoretical physics research on emergent spacetime and quantum gravity, started by Youngik (Tom) Lee.", "about.html"),
    "hilbert-polya.html": ("Hilbert–Pólya Operator & Riemann Zeta Zeros | Torus-Node Model", "A candidate Hilbert–Pólya operator for the Riemann zeta zeros from the torus-node model: the argument in five steps, Lean 4 code, interval certificates, how to check.", "hilbert-polya.html"),
    "author.html": ("Youngik (Tom) Lee | Torus-Node & Hilbert–Pólya Papers", "Youngik (Tom) Lee: author of the Torus-Node model and the Hilbert–Pólya operator model. Papers, research areas over time and Lean 4 code.", "author.html"),
    "logic-chain.html": ("Torus-Node Predictions & Logic Chain: Top Quark, Axion, Gravity", "The Torus-Node model from axioms to predictions: proved, conditional and open steps, ranked weak points and the experimental status of each prediction.", "logic-chain.html"),
    "control-center.html": ("Torus-Node Research Map: Tracks, Proof Gaps & Milestones", "Torus-Node research tracks, exact proof gaps, dated milestones, the live work board and verification records.", "control-center.html"),
    "knowledge.html": ("Torus-Node Knowledge Graph: Definitions, Axioms & Theorems", "Reviewed Torus-Node definitions, assumptions, theorems, open boundaries and evidence relations.", "knowledge.html"),
    "lab.html": ("Interactive Physics Lab: Axion Mass, Top Quark & Torus Geometry", "Explore Torus-Node branches and predictions interactively: top-mass bounds, axion mass against haloscope ranges, torus geometry and node-to-field stages.", "lab.html"),
    "challenges.html": ("Open Physics & Lean 4 Challenges | Torus-Node", "Three Torus-Node projects and their bounded challenges, with stable IDs, prerequisites and GitHub submission routes.", "challenges.html"),
    "terminology.html": ("Torus-Node Terminology: Emergent Spacetime, D4 & Gauge Terms", "Torus-Node terms explained in English, with Japanese, Russian and German search terms: emergent spacetime, D4, gauge structure, gravity and Lean verification.", "terminology.html"),
    "notes.html": ("Torus-Node Research Notes: Predictions, Proofs & Experiments", "Public Torus-Node research notes in the browser: chain steps, predictions, branch points and experiments with backlinks and a local graph.", "notes.html"),
    "connections.html": ("Related Emergent Spacetime Research & Experiments | Torus-Node", "How Torus-Node predictions connect to running experiments and recent related papers, refreshed weekly from arXiv.", "connections.html"),
}

PAGE_KEYWORDS = {
    "index.html": ["Torus-Node", "Torus-Node model", "Torus-Node theory", "torus theory", "emergent spacetime", "quantum gravity", "grand unified theory", "GUT", "theory of everything", "TOE", "Lean 4 formal verification"],
    "research.html": ["torus theory", "Torus-Node model", "Torus-Node theory", "discrete geometry", "D4 spatial moves", "S4 ordered-history algebra", "emergent gravity", "quantum gravity", "grand unified theory", "GUT", "theory of everything", "TOE", "gauge theory", "chiral matter"],
    "research-briefs.html": ["Torus-Node model", "Torus-Node theory", "torus theory", "D4 spectral stability", "reflection positivity", "S4 gauge representations", "Lean 4 formal verification", "emergent spacetime", "quantum gravity", "grand unified theory", "GUT", "theory of everything", "TOE"],
    "publications.html": ["Torus-Node preprint", "Youngik Tom Lee", "Lean 4 archive", "formal verification"],
    "research-record.html": ["research provenance", "versioned publications", "independent verification", "research citations"],
    "priority-record.html": ["Torus-Node model", "research priority", "first publication date", "DOI", "Youngik Tom Lee", "Hilbert-Polya operator"],
    "verification.html": ["Lean 4", "formal verification", "reproducibility", "axiom audit"],
    "open-problems.html": ["quantum gravity open problems", "continuum limit", "reflection positivity", "grand unification research"],
    "community.html": ["open science", "independent verification", "mathematical research collaboration"],
    "for-researchers.html": ["Torus-Node model", "Lean 4 verification", "reproducibility", "open problems", "research collaboration", "good first issue"],
    "contribute.html": ["research reproducibility", "counterexamples", "Lean 4 contributions"],
    "updates.html": ["Torus-Node research updates", "preprint version 2", "Lean 4 release", "Zenodo v1.1.0", "UTC publication dates"],
    "about.html": ["Torus-Node Research Initiative", "Torus-Node model", "Torus-Node theory", "torus theory", "grand unified theory", "GUT", "theory of everything", "TOE", "Youngik Tom Lee", "independent theoretical physics research"],
    "hilbert-polya.html": ["Hilbert-Polya operator", "Hilbert–Pólya conjecture", "Riemann zeta zeros", "Riemann hypothesis", "Weil positivity", "spectral interpretation of zeta zeros", "Lean 4", "interval arithmetic", "torus-node model"],
    "author.html": ["Youngik Tom Lee", "Youngik Lee", "Torus-Node model author", "Hilbert-Polya operator", "Collatz conjecture numerical approach", "Lean 4 formal verification", "ORCID 0000-0002-8993-7726"],
    "logic-chain.html": ['Torus-Node logic chain', 'Torus-Node predictions', 'top quark mass bound', 'axion dark matter', 'falsification', 'emergent spacetime', 'quantum gravity'],
    "control-center.html": ['Torus-Node research map', 'proof gaps', 'research tracks', 'open science'],
    "roadmap.html": ['Torus-Node roadmap', 'research milestones'],
    "knowledge.html": ['Torus-Node knowledge graph', 'theorem assumption map', 'Lean 4'],
    "lab.html": ['Torus-Node lab', 'interactive physics', 'axion haloscope', 'top quark mass', 'torus geometry'],
    "challenges.html": ['Torus-Node challenges', 'open research problems', 'Lean 4 contributions'],
    "projects.html": ['Torus-Node projects', 'research projects'],
    "terminology.html": ['Torus-Node terminology', 'トーラス・ノードモデル', 'торус-узловая модель', 'Torus-Knoten-Modell', 'emergent spacetime'],
    "notes.html": ['Torus-Node research notes', 'Obsidian', 'linked notes', 'logic chain', 'predictions'],
    "connections.html": ['related research', 'top quark mass', 'axion haloscope', 'fine-structure constant variation', 'Torus-Node'],
}
def graph(filename: str, title: str, description: str, url: str) -> dict:
    person = {
        "@type": "Person",
        "@id": BASE + "#youngik-tom-lee",
        "name": "Youngik (Tom) Lee",
        "url": "https://github.com/s6ygleee",
        "sameAs": ["https://github.com/s6ygleee", "https://orcid.org/0000-0002-8993-7726", "https://inspirehep.net/authors/2806404", "https://www.researchgate.net/profile/Youngik-Lee", "https://sciprofiles.com/profile/3534191"],
        "identifier": "https://orcid.org/0000-0002-8993-7726",
        "mainEntityOfPage": BASE + "author.html",
    }
    website = {
        "@type": "WebSite",
        "@id": BASE + "#website",
        "url": BASE,
        "name": "Torus-Node Research Initiative",
        "description": "Emergent Spacetime, Gravity, and Gauge Structure",
        "inLanguage": "en",
        "publisher": {"@id": BASE + "#youngik-tom-lee"},
        "license": "https://creativecommons.org/licenses/by/4.0/",
    }
    webpage = {
        "@type": "WebPage",
        "@id": url + "#webpage",
        "url": url,
        "name": title,
        "description": description,
        "keywords": PAGE_KEYWORDS[filename],
        "isPartOf": {"@id": BASE + "#website"},
        "about": {"@id": BASE + "#initiative"},
        "dateModified": lastmod(url) or DATA["last_content_update"],
        "inLanguage": "en",
    }
    if filename == "author.html":
        webpage["@type"] = "ProfilePage"
        webpage["mainEntity"] = {"@id": BASE + "#youngik-tom-lee"}
        webpage["about"] = {"@id": BASE + "#youngik-tom-lee"}
    initiative = {
        "@type": "ResearchProject",
        "@id": BASE + "#initiative",
        "name": "Torus-Node Research Initiative",
        "description": "Independent Torus-Node model and torus theory research on emergent spacetime, quantum gravity, gauge structure, grand unified theory, and theory of everything questions. The project does not claim a completed GUT or TOE.",
        "keywords": PAGE_KEYWORDS["index.html"],
        "alternateName": ["Torus-Node model", "Torus-Node theory", "Torus theory research"],
        "url": BASE,
        "sameAs": [DATA["preprint"]["landing_url"], DATA["software"]["repository_url"], "https://doi.org/" + DATA["software"]["doi"]],
        "founder": {"@id": BASE + "#youngik-tom-lee"},
    }
    items = [website, webpage, initiative, person]
    if filename == "hilbert-polya.html":
        article = {
            "@type": "ScholarlyArticle",
            "@id": url + "#paper",
            "headline": "A geometric and physical model for the Hilbert–Pólya operator: the torus-node vacuum, the rate of realization and shape resonances",
            "author": {"@id": BASE + "#youngik-tom-lee"},
            "datePublished": "2026-11-30",
            "identifier": "https://doi.org/10.5281/zenodo.24651294",
            "sameAs": ["https://doi.org/10.5281/zenodo.25623314", "https://doi.org/10.20944/preprints202612.0926.v2"],
            "keywords": PAGE_KEYWORDS[filename],
        }
        code = {
            "@type": "SoftwareSourceCode",
            "@id": url + "#code",
            "name": "Hilbert-Polya operator in the torus-node model: partial Lean 4 formalization, reproduction scripts and interval certificates",
            "author": {"@id": BASE + "#youngik-tom-lee"},
            "codeRepository": "https://github.com/s6ygleee/hilbert-polya-lean4",
            "identifier": "https://doi.org/10.5281/zenodo.24657362",
            "programmingLanguage": ["Lean 4", "Python"],
            "license": "https://opensource.org/licenses/MIT",
            "isBasedOn": {"@id": url + "#paper"},
        }
        webpage["mainEntity"] = {"@id": url + "#paper"}
        items += [article, code]
    breadcrumb_names = {
        "research.html": "Research",
        "research-briefs.html": "Research briefs",
        "publications.html": "Publications",
        "research-record.html": "Research Record",
        "priority-record.html": "Priority record",
        "updates.html": "Updates",
        "verification.html": "Verification",
        "open-problems.html": "Open Research Problems",
        "community.html": "Research Community",
        "contribute.html": "Contribute",
        "for-researchers.html": "For researchers",
        "about.html": "About",
        "author.html": "Author",
        "hilbert-polya.html": "Hilbert–Pólya operator",
        "logic-chain.html": 'Logic Chain',
        "control-center.html": 'Research Map',
        "roadmap.html": 'Roadmap',
        "knowledge.html": 'Knowledge',
        "lab.html": 'Lab',
            "challenges.html": 'Open challenges',
        "projects.html": 'Projects',
        "terminology.html": 'Terminology',
        "notes.html": 'Research notes',
        "connections.html": 'Related research',
    }
    if filename in breadcrumb_names:
        items.append({
            "@type": "BreadcrumbList",
            "@id": url + "#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE},
                {"@type": "ListItem", "position": 2, "name": breadcrumb_names[filename], "item": url},
            ],
        })
    p = DATA["preprint"]
    s = DATA["software"]
    if filename == "publications.html":
        article = {
            "@type": "ScholarlyArticle",
            "@id": p["landing_url"] + f"#v{p['version']}",
            "headline": p["title"],
            "name": p["title"],
            "author": {"@id": BASE + "#youngik-tom-lee"},
            "url": p["landing_url"],
            "datePublished": p["posted_date"],
            "version": str(p["version"]),
            "isAccessibleForFree": True,
            "inLanguage": "en",
            "creativeWorkStatus": "Preprint; not peer reviewed",
        }
        if p.get("doi"):
            article["identifier"] = "https://doi.org/" + p["doi"]
        items.append(article)
    if filename in {"publications.html", "verification.html"}:
        items.append({
            "@type": "SoftwareSourceCode",
            "@id": "https://doi.org/" + s["doi"],
            "name": s["title"],
            "author": {"@id": BASE + "#youngik-tom-lee"},
            "codeRepository": s["repository_url"],
            "downloadUrl": "https://doi.org/" + s["doi"],
            "identifier": "https://doi.org/" + s["doi"],
            "version": s["version"],
            "datePublished": s["published_at"],
            "dateModified": s["modified_at"],
            "programmingLanguage": "Lean",
            "license": "https://opensource.org/license/mit",
            "isAccessibleForFree": True,
        })
    if filename == "research-record.html":
        registry = json.loads((ROOT / "assets/data/research-records.json").read_text(encoding="utf-8-sig"))
        list_items = []
        position = 1
        for series in registry["series"]:
            schema_type = "ScholarlyArticle" if series["record_type"] == "Scholarly preprint" else "SoftwareSourceCode"
            for version_record in series["versions"]:
                work = {
                    "@type": schema_type,
                    "name": f"{series['title']} — version {version_record['version']}",
                    "author": [{"@type": "Person", "name": author} for author in version_record["authors"]],
                    "datePublished": version_record["published_at"],
                    "version": version_record["version"],
                    "url": version_record["url"],
                    "isAccessibleForFree": True,
                }
                if version_record.get("doi"):
                    work["identifier"] = "https://doi.org/" + version_record["doi"]
                list_items.append({"@type": "ListItem", "position": position, "item": work})
                position += 1
        items.append({
            "@type": "ItemList",
            "@id": url + "#versioned-records",
            "name": "Torus-Node versioned research records",
            "numberOfItems": len(list_items),
            "itemListElement": list_items,
        })
    return {"@context": "https://schema.org", "@graph": items}

def render(filename: str, title: str, description: str, suffix: str) -> None:
    path = ROOT / filename
    text = path.read_text(encoding="utf-8")
    url = BASE + suffix
    text = re.sub(r'\s*<meta property="og:[^>]+>', "", text)
    text = re.sub(r'\s*<meta name="twitter:[^>]+>', "", text)
    text = re.sub(r'<title>.*?</title>', lambda _: f'<title>{html.escape(title, quote=False)}</title>', text, count=1, flags=re.S)
    text = re.sub(r'<meta name="description" content="[^"]*">',
                  lambda _: f'<meta name="description" content="{html.escape(description, quote=True)}">', text, count=1)
    marker_pattern = r'\s*<!-- SEO:START -->.*?<!-- SEO:END -->'
    text = re.sub(marker_pattern, "", text, flags=re.S)
    text = re.sub(r'\s*<meta name="citation_[^"]+" content="[^"]*">', "", text)
    image, image_alt = PAGE_IMAGES.get(filename, (IMAGE, "Torus-Node Research Initiative: Emergent Spacetime, Gravity, and Gauge Structure"))
    structured = json.dumps(graph(filename, title, description, url), ensure_ascii=False, separators=(",", ":"))
    block = f'''
  <!-- SEO:START -->
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta property="og:site_name" content="Torus-Node Research Initiative">
  <meta property="og:title" content="{html.escape(title, quote=True)}">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{image}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{html.escape(image_alt, quote=True)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title, quote=True)}">
  <meta name="twitter:description" content="{html.escape(description, quote=True)}">
  <meta name="twitter:image" content="{image}">
  <script type="application/ld+json">{structured}</script>{citation_tags(filename)}
  <!-- SEO:END -->'''
    description_tag = re.search(r'<meta name="description"[^>]*>', text)
    if not description_tag:
        raise RuntimeError(f"Description tag not found in {filename}")
    position = description_tag.end()
    text = text[:position] + block + text[position:]
    path.write_text(text, encoding="utf-8")

for filename, config in PAGES.items():
    render(filename, *config)
    if changed(filename) and stamp(BASE + config[2]):
        render(filename, *config)
print(f"Rendered SEO metadata for {len(PAGES)} pages")
