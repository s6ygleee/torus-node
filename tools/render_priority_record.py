#!/usr/bin/env python3
"""Render the dated public timeline on priority-record.html from the record registries."""
from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "priority-record.html"
TORUS = ROOT / "assets/data/research-records.json"
HP = ROOT / "assets/data/hilbert-polya-records.json"
START = "<!-- AUTO:PRIORITY_TIMELINE:START -->"
END = "<!-- AUTO:PRIORITY_TIMELINE:END -->"
SERIES_NAMES = {"torus-node-preprint": "Torus-Node paper", "torus-node-lean": "Torus-Node Lean 4 archive"}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def entries() -> list[dict]:
    rows = []
    torus = json.loads(TORUS.read_text(encoding="utf-8-sig"))
    for series in torus["series"]:
        for version in series["versions"]:
            rows.append({
                "date": version["published_at"][:10],
                "work": SERIES_NAMES.get(series["id"], series["title"]),
                "version": version["version"],
                "venue": version.get("venue") or ("Zenodo" if "zenodo" in version["doi"] else ""),
                "doi": version["doi"],
            })
    for record in json.loads(HP.read_text(encoding="utf-8-sig"))["records"]:
        label = "Hilbert–Pólya paper" if record["kind"] == "paper" else "Hilbert–Pólya Lean 4 code"
        rows.append({
            "date": record["date"][:10],
            "work": label,
            "version": record.get("version") or "1",
            "venue": "Zenodo",
            "doi": record["doi"],
        })
    rows.sort(key=lambda row: (row["date"], row["work"], row["version"]))
    return rows


def render() -> str:
    body = "\n".join(
        f'      <tr><td>{esc(row["date"])}</td><td>{esc(row["work"])}</td><td>{esc(row["version"])}</td>'
        f'<td>{esc(row["venue"])}</td><td><a href="https://doi.org/{esc(row["doi"])}">{esc(row["doi"])}</a></td></tr>'
        for row in entries()
    )
    return (f'{START}\n<div class="table-scroll"><table class="cit-table">\n'
            '    <thead><tr><th scope="col">Date</th><th scope="col">Work</th><th scope="col">Version</th>'
            '<th scope="col">Venue</th><th scope="col">DOI</th></tr></thead>\n'
            f'    <tbody>\n{body}\n    </tbody>\n</table></div>\n{END}')


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if the page is out of date")
    args = parser.parse_args()
    page = PAGE.read_text(encoding="utf-8")
    pattern = re.escape(START) + ".*?" + re.escape(END)
    new, count = re.subn(pattern, lambda _: render(), page, count=1, flags=re.S)
    if count != 1:
        raise RuntimeError("Priority timeline render target was not found")
    if args.check:
        if new != page:
            print("priority-record.html timeline is out of date; run tools/render_priority_record.py")
            return 1
        print("Priority timeline is current")
        return 0
    PAGE.write_text(new, encoding="utf-8", newline="\n")
    print(f"Rendered {len(entries())} dated records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
