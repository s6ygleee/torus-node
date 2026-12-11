#!/usr/bin/env python3
"""Render the versioned, multi-author Research Record from verified JSON data."""
from __future__ import annotations

import datetime as dt
import html
import json
import re
from pathlib import Path

from version_history import work_cards

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "assets/data/research-records.json"
PAGE = ROOT / "research-record.html"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def format_date(value: str, precision: str) -> tuple[str, str]:
    if "T" in value:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        label = f"{parsed.day} {parsed.strftime('%B %Y')}, {parsed.strftime('%H:%M')} UTC"
        return value, label
    parsed_date = dt.date.fromisoformat(value)
    label = f"{parsed_date.day} {parsed_date.strftime('%B %Y')}"
    if precision == "date":
        label += " (date supplied by source)"
    return value, label


def render_series(series: dict) -> str:
    cards = work_cards(series["versions"], fallback_title=series["title"],
                       label=series["label"], primary=series.get("primary", False))
    return f'<div id="{esc(series["id"])}">{cards}</div>'


def render_external_work(work: dict) -> str:
    published_value, published_label = format_date(work["published_at"], work.get("date_precision", "date"))
    relations = "".join(f'<span class="relation-badge">{esc(item["type"])} → {esc(item["target"])}</span>' for item in work.get("relations", []))
    version = f' · v{esc(work["version"])}' if work.get("version") else ""
    doi = f'<p class="external-doi">DOI: {esc(work["doi"])}</p>' if work.get("doi") else ""
    return f'''<article class="external-work" id="{esc(work["id"])}">
      <div class="version-badges">{relations}</div>
      <h3>{esc(work["title"])}</h3>
      <p><strong>{esc(", ".join(work["authors"]))}</strong>{version}</p>
      <p>{esc(work["venue"])} · <time datetime="{esc(published_value)}">{esc(published_label)}</time></p>
      {doi}
      <a class="version-link" href="{esc(work["url"])}">Open independent record</a>
    </article>'''


def record_map(data: dict, records: list[dict]) -> str:
    series = {s["id"]: s for s in data["series"]}

    def versions(items):
        return '<ul class="map-versions">' + "".join(
            f'<li><a href="#{esc(v["id"])}">{esc("v" + v["version"] if v.get("version") else "First deposit")}</a></li>'
            for v in items) + "</ul>"

    def node(label, heading, versions_html, style=""):
        return (f'<div class="map-node {style}"><span>{label}</span>'
                f'<h3>{heading}</h3>{versions_html}</div>')

    paper = series["torus-node-preprint"]
    formal = series["torus-node-lean"]
    primary = node("Primary manuscript", "Torus-Node model", versions(paper["versions"]), "map-primary")
    lean = node("Formal verification", "Torus-Node Lean 4 archive", versions(formal["versions"]))
    papers = [r for r in records if r["kind"] == "paper"]
    software = [r for r in records if r["kind"] == "software"]
    hp = node("Related manuscripts", "Hilbert–Pólya operator in the torus-node model", versions(papers))
    code = node("Companion software", "Hilbert–Pólya Lean 4 and reproduction scripts", versions(software))
    ids = {r["doi"]: r for r in papers}
    edges = []
    for item in software:
        for target in item["supplements"]:
            if target in ids:
                edges.append(f'<li><a href="#{esc(item["id"])}">Code v{esc(item["version"])}</a>'
                             f' supplements the <a href="#{esc(ids[target]["id"])}">paper of {esc(ids[target]["date"])}</a>'
                             f' · <a href="https://api.datacite.org/dois/{esc(item["doi"])}">DOI metadata</a></li>')
    independent = []
    for work in data["external_works"]:
        for edge in work.get("relations", []):
            independent.append(f'<li><a href="#{esc(work["id"])}">{esc(work["title"])}</a> '
                               f'{esc(edge["type"])} <a href="#{esc(edge["target"])}">{esc(edge["target"])}</a></li>')
    independent_html = '<h3>Independent work</h3><ul>' + "".join(independent) + "</ul>" if independent else ""
    return f'''<figure class="work-map" id="relationship-map" aria-labelledby="map-title">
      <figcaption><h2 id="map-title">How the research connects</h2>
      <p>Select a version to see its title, authors, date and DOI.</p></figcaption>
      {primary}
      <ul class="map-branches">
        <li><p class="map-edge">Finite constructions formalised in</p>{lean}</li>
        <li><p class="map-edge">Model used in a follow-up study · <a href="https://doi.org/{esc(papers[0]["doi"])}">paper abstract</a></p>{hp}
        <div class="map-child"><p class="map-edge">Accompanied by software</p>{code}</div></li>
      </ul>
      <details open><summary>Version-specific software links</summary><ul>{"".join(edges)}</ul></details>
      {independent_html}</figure>'''


def render_followups(records: list[dict]) -> str:
    families = {}
    aliases = {"hp-24651295": "hilbert-polya-paper-zenodo-24651295",
               "hp-24657363": "hilbert-polya-code-zenodo-24657363"}
    for record in records:
        row = dict(record, published_at=record["date"], venue="Zenodo",
                   url="https://doi.org/" + record["doi"], legacy_id=aliases.get(record["id"]))
        families.setdefault((record["family"], record["kind"]), []).append(row)
    cards = [work_cards(rows, fallback_title="", family_url="https://doi.org/" + family,
                        label="Manuscript" if kind == "paper" else "Software archive")
             for (family, kind), rows in families.items()]
    return ('<section class="follow-up-records" id="follow-up-records-title"><h2>Hilbert–Pólya papers and software</h2>'
            '<p id="hilbert-polya-related-zenodo-24657362">The <a href="https://doi.org/10.5281/zenodo.24657362">software collection DOI</a> links all archived releases. Source code and release tags: <a href="https://github.com/s6ygleee/hilbert-polya-lean4">github.com/s6ygleee/hilbert-polya-lean4</a>.</p>'
            '<div class="grid two">' + "".join(cards) + "</div></section>")


def render(data: dict) -> str:
    records = json.loads((ROOT / "assets/data/hilbert-polya-records.json").read_text(encoding="utf-8"))["records"]
    series_html = "\n".join(render_series(series) for series in data["series"])
    relation = data["series_relations"][0]
    series_labels = {series["id"]: series["label"] for series in data["series"]}
    if data["external_works"]:
        external_html = '<div class="external-grid">' + "\n".join(render_external_work(work) for work in data["external_works"]) + "</div>"
    else:
        external_html = '''<div class="reference-empty">
          <span class="empty-symbol" aria-hidden="true">+</span>
          <div><h3>No independently authored records are listed yet</h3><p>This area is reserved for verified papers, formal checks, extensions, critiques, and counterexamples by other researchers. No researcher or publication is added without a traceable public record.</p></div>
          <a class="button" href="https://github.com/s6ygleee/torus-node/issues/new?template=independent-research-result.yml">Submit a research record</a>
        </div>'''
    return f'''<section class="record-network section compact" aria-labelledby="record-network-title">
      <div class="shell">
        {record_map(data, records)}
        <div class="section-head">
          <div><h2 id="record-network-title">Manuscripts and release histories</h2></div>
          <p>Versions are listed by publication date, newest first. Cite the DOI of the version you used.</p>
        </div>
        <div class="series-grid">{series_html}</div>
        <div class="series-relation" aria-label="Relation between the software and manuscript series">
          <span>{esc(series_labels[relation["source"]])}</span><strong>{esc(relation["type"])}</strong><span>{esc(series_labels[relation["target"]])}</span>
          <p>{esc(relation["label"])}</p>
        </div>
        {render_followups(records)}
      </div>
    </section>
    <section class="section external-records" aria-labelledby="external-records-title">
      <div class="shell">
        <div class="section-head">
          <div><span class="kicker">Independent and related research</span><h2 id="external-records-title">Research by other authors</h2></div>
          <p>Future records can reference any version above and one another. Inclusion records provenance and relevance; it is not an endorsement of a conclusion.</p>
        </div>
        {external_html}
        <div class="relation-legend" aria-label="Supported reference relation types">
          <strong>Supported relations</strong>
          {"".join(f"<span>{esc(relation_type)}</span>" for relation_type in data["relation_types"])}
        </div>
      </div>
    </section>'''


def validate_data(data: dict) -> None:
    version_ids = [version["id"] for series in data["series"] for version in series["versions"]]
    external_ids = [work["id"] for work in data["external_works"]]
    all_ids = version_ids + external_ids
    if len(all_ids) != len(set(all_ids)):
        raise ValueError("Research record IDs must be unique")
    for series in data["series"]:
        for version in series["versions"]:
            if not version.get("authors") or not version.get("published_at") or not version.get("url"):
                raise ValueError(f"Incomplete version record: {version.get('id')}")
    known_targets = set(all_ids)
    for work in data["external_works"]:
        if not work.get("authors") or not work.get("published_at") or not work.get("url"):
            raise ValueError(f"Incomplete external work: {work.get('id')}")
        for relation in work.get("relations", []):
            if relation.get("type") not in data["relation_types"]:
                raise ValueError(f"Unsupported relation type: {relation.get('type')}")
            if relation.get("target") not in known_targets:
                raise ValueError(f"Unknown relation target: {relation.get('target')}")


def main() -> int:
    data = json.loads(DATA.read_text(encoding="utf-8-sig"))
    validate_data(data)
    page = PAGE.read_text(encoding="utf-8")
    generated = render(data)
    block = f"<!-- AUTO:RESEARCH_NETWORK:START -->\n{generated}\n<!-- AUTO:RESEARCH_NETWORK:END -->"
    pattern = r"<!-- AUTO:(?:RESEARCH_NETWORK|RECORD_MAP):START -->.*?<!-- AUTO:(?:RESEARCH_NETWORK|RECORD_MAP):END -->"
    page, count = re.subn(pattern, lambda _: block, page, count=1, flags=re.S)
    if count != 1:
        raise RuntimeError("Research Record render target was not found")
    PAGE.write_text(page, encoding="utf-8")
    print(f"Rendered {sum(len(series['versions']) for series in data['series'])} version nodes and {len(data['external_works'])} external works")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
