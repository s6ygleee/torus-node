"""Refresh the two curated Zenodo version families from public DataCite metadata."""
import datetime
import json
from pathlib import Path
from urllib.request import Request, urlopen

from update_research_metadata import plain_title

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/data/hilbert-polya-records.json"
FAMILIES = {
    "paper": "10.5281/zenodo.24651294",
    "software": "10.5281/zenodo.24657362",
}


def metadata(doi):
    request = Request("https://api.datacite.org/dois/" + doi,
                      headers={"User-Agent": "Torus-Node-research-portal/1.0"})
    with urlopen(request, timeout=20) as response:
        return json.load(response)["data"]["attributes"]


def related(record, kind):
    return sorted({r["relatedIdentifier"].lower() for r in record["relatedIdentifiers"]
                   if r["relationType"] == kind and r["relatedIdentifierType"] == "DOI"})


def collect():
    records = []
    for kind, family in FAMILIES.items():
        versions = related(metadata(family), "HasVersion")
        if not versions:
            raise ValueError(f"Missing versions for {family}")
        for doi in versions:
            record = metadata(doi)
            if family not in related(record, "IsVersionOf"):
                raise ValueError(f"Version family mismatch for {doi}")
            date = next(d["date"] for d in record["dates"] if d["dateType"] == "Issued")
            datetime.date.fromisoformat(date)
            records.append({
                "id": f"hp-{doi.rsplit('.', 1)[1]}", "kind": kind,
                "doi": doi, "family": family, "date": date,
                "version": record.get("version"), "title": plain_title(record["titles"][0]["title"]),
                "authors": [a["name"] for a in record["creators"]],
                "supplements": related(record, "IsSupplementTo"),
            })
    return sorted(records, key=lambda r: (r["kind"], r["date"], r["doi"]))


if __name__ == "__main__":
    # A failed read leaves the last complete snapshot on disk.
    records = collect()
    snapshot = json.dumps({"records": records}, indent=2, ensure_ascii=False) + "\n"
    OUT.write_text(snapshot, encoding="utf-8")
    print(f"Collected {len(records)} version records from DataCite")
