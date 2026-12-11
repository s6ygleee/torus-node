#!/usr/bin/env python3
"""Citation and usage tracker for every public work of the author.

Discovery (no hand-kept list): the author's ORCID is looked up in
  * Crossref  - Preprints.org postings and any journal articles
  * DataCite  - Zenodo papers and software (all versions)
  * arXiv     - name search; hits are kept as candidates until confirmed in
                ARXIV_CONFIRMED, because arXiv carries no ORCID
Versions of one work, and the same manuscript on several servers, are merged into
one entry (same resource class and normalised title).

Citations come from OpenAlex (citing works with titles), DataCite relations and
Crossref counts. A citing record by the same ORCID, or one of the author's own
DOIs, is counted as a self-citation and kept apart. Zenodo views and downloads
are summed over all versions. A failed source keeps the last good value and
records the failure; nothing is estimated. One history point per day.
"""

import html
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/public/citations.json"
ORCID = "0000-0002-8993-7726"
AUTHOR_NAMES = ("youngik lee", "youngik (tom) lee", "lee youngik")
# arXiv ids confirmed by the author as their own (2026-12-12). The co-authored
# hep-th papers list the name split ("Youngik", "Lee"), so they are read by id.
ARXIV_CONFIRMED = {"1910.11431", "1912.02183", "1912.04046", "2312.00835",
                   "2304.09830", "2311.06842", "2408.09342"}
UA = {"User-Agent": "torus-node-portal-citation-tracker"}
HISTORY_LIMIT = 400
ATOM = {"a": "http://www.w3.org/2005/Atom"}


def get(url, raw=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read() if raw else json.load(r)


def clean(title):
    t = html.unescape(html.unescape(title))
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"\\\(\s*(.*?)\s*\\\)", r"\1", t)
    t = t.replace("S_4", "S4")
    t = re.sub(r"\$\\(?:cal|mathcal)\s*\{?(\w)\}?\$", r"\1", t).replace("$", "")
    return re.sub(r"\s*\(v\d+(\.\d+)*\)\s*$", "", " ".join(t.split()))


def norm(title):
    t = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()[:70]


def year_of(date):
    return int(date[:4]) if date else None


# ---------- discovery ----------

def crossref_works():
    q = urllib.parse.urlencode({"filter": "orcid:" + ORCID, "rows": 200,
                                "select": "DOI,title,type,created,is-referenced-by-count,container-title"})
    out = []
    for i in get("https://api.crossref.org/works?" + q)["message"]["items"]:
        doi = i["DOI"].lower()
        server = "Preprints.org" if doi.startswith("10.20944/") else ((i.get("container-title") or ["Journal"])[0])
        out.append({"doi": doi, "title": clean(i["title"][0]), "cls": "text", "server": server,
                    "date": i["created"]["date-time"][:10], "registry": i.get("is-referenced-by-count") or 0,
                    "registry_citing": []})
    return out


def portal_seeds():
    """DOIs the portal already lists; covers records deposited without the ORCID."""
    seeds = set()
    reg = json.loads((ROOT / "assets/data/research-records.json").read_text(encoding="utf-8"))
    seeds |= {v["doi"].lower() for s in reg["series"] for v in s["versions"] if v.get("doi", "").startswith("10.5281/")}
    hp = json.loads((ROOT / "assets/data/hilbert-polya-records.json").read_text(encoding="utf-8"))
    seeds |= {r["doi"].lower() for r in hp["records"]}
    return seeds


def datacite_record(x):
    a = x["attributes"]
    if any(r["relationType"] == "HasVersion" for r in a.get("relatedIdentifiers", [])):
        return None  # concept DOI: its versions are listed on their own
    cls = "software" if a["types"].get("resourceTypeGeneral") == "Software" else "text"
    concept = next((r["relatedIdentifier"].lower() for r in a.get("relatedIdentifiers", [])
                    if r["relationType"] == "IsVersionOf" and r["relatedIdentifierType"] == "DOI"), None)
    date = next((d["date"] for d in a.get("dates", []) if d.get("dateType") == "Issued"), None) or (a.get("created") or "")[:10]
    return {"doi": x["id"].lower(), "title": clean(a["titles"][0]["title"]), "cls": cls, "server": "Zenodo",
            "date": date[:10], "concept": concept, "version": a.get("version"),
            "registry": a.get("citationCount") or 0, "registry_citing": []}


def datacite_works():
    q = urllib.parse.urlencode({"query": f"creators.nameIdentifiers.nameIdentifier:*{ORCID}*",
                                "page[size]": 200})
    found = {x["id"].lower(): x for x in get("https://api.datacite.org/dois?" + q)["data"]}
    for doi in sorted(portal_seeds() - set(found)):
        found[doi] = get("https://api.datacite.org/dois/" + doi)["data"]
        time.sleep(0.15)
    out = []
    for x in found.values():
        r = datacite_record(x)
        if not r:
            continue
        if r["registry"]:  # the list endpoint omits relations; read them per DOI
            one = get("https://api.datacite.org/dois/" + r["doi"])["data"]
            r["registry_citing"] = [c["id"].lower() for c in (one.get("relationships", {}).get("citations", {}).get("data") or [])]
            time.sleep(0.15)
        out.append(r)
    return out


def arxiv_entries(params):
    root = ET.fromstring(get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params), raw=True))
    out = []
    for e in root.findall("a:entry", ATOM):
        names = [" ".join(n.findtext("a:name", "", ATOM).replace(",", " ").split()) for n in e.findall("a:author", ATOM)]
        aid = e.findtext("a:id", "", ATOM).rsplit("/abs/", 1)[-1].split("v")[0]
        cat = e.find("{http://arxiv.org/schemas/atom}primary_category")
        out.append({"arxiv": aid, "title": " ".join(e.findtext("a:title", "", ATOM).split()),
                    "date": e.findtext("a:published", "", ATOM)[:10], "authors": names,
                    "category": cat.get("term") if cat is not None else None})
    return out


def arxiv_candidates():
    """Name matches (to be confirmed) plus every confirmed id."""
    found = [e for e in arxiv_entries({"search_query": 'au:"Youngik Lee"', "max_results": 50})
             if any(n.lower() in AUTHOR_NAMES for n in e["authors"])]
    missing = sorted(ARXIV_CONFIRMED - {e["arxiv"] for e in found})
    if missing:
        time.sleep(3)  # arXiv API courtesy delay
        found += arxiv_entries({"id_list": ",".join(missing), "max_results": len(missing)})
    return found


def group(records):
    """Merge versions (shared concept DOI) and cross-server copies (same main title)."""
    parent = list(range(len(records)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    first = {}
    for i, r in enumerate(records):
        for key in ((r["cls"], "concept", r.get("concept")), (r["cls"], "title", norm(r["title"].split(":")[0]))):
            if key[2]:
                parent[find(i)] = find(first.setdefault(key, i))
    works = {}
    for i, r in enumerate(records):
        works.setdefault(find(i), {"cls": r["cls"], "records": []})["records"].append(r)
    for w in works.values():
        w["records"].sort(key=lambda r: (r["date"], r["doi"]))
        named = ([r for r in w["records"] if "lean" in r["title"].lower()] if w["cls"] == "software" else
                 [r for r in w["records"] if r["server"] != "Zenodo"]) or w["records"]
        w["title"] = named[-1]["title"]  # preprint/journal spelling, else the latest deposit
        w["records"].sort(key=lambda r: (r["date"], r["doi"]))
        w["first"] = w["records"][0]["date"]
        w["latest"] = w["records"][-1]["date"]
        w["id"] = ("sw-" if w["cls"] == "software" else "p-") + norm(w["title"]).replace(" ", "-")[:48].rstrip("-")
    return sorted(works.values(), key=lambda w: (w["latest"], w["title"]), reverse=True)


# ---------- citations ----------

def openalex_citing(dois):
    ids = set()
    for doi in dois:
        try:
            ids.add(get("https://api.openalex.org/works/doi:" + doi)["id"].rsplit("/", 1)[-1])
        except urllib.error.HTTPError as exc:
            if exc.code != 404:  # 404 = not indexed yet
                raise
        time.sleep(0.15)
    if not ids:
        return []
    q = urllib.parse.urlencode({"filter": "cites:" + "|".join(sorted(ids)), "per-page": 200,
                                "select": "id,doi,title,publication_year,primary_location,authorships"})
    out = []
    for w in get("https://api.openalex.org/works?" + q)["results"]:
        orcids = {(a.get("author") or {}).get("orcid") or "" for a in w.get("authorships", [])}
        src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
        out.append({"title": w.get("title") or "Untitled",
                    "doi": (w.get("doi") or "").replace("https://doi.org/", "").lower(),
                    "year": w.get("publication_year"), "venue": src, "key": w["id"],
                    "self": any(ORCID in o for o in orcids)})
    return out


def inspire_citing(dois):
    """Citing records from INSPIRE-HEP for arXiv versions it indexes, else None.

    INSPIRE curates high-energy-physics references, so where it indexes a work its
    list replaces OpenAlex, whose reference matching can attach unrelated papers.
    """
    recids = []
    for doi in dois:
        if not doi.startswith("10.48550/arxiv."):
            continue
        q = urllib.parse.urlencode({"q": "arxiv:" + doi.split("arxiv.", 1)[1], "fields": "control_number"})
        hits = get("https://inspirehep.net/api/literature?" + q)["hits"]["hits"]
        recids += [h["metadata"]["control_number"] for h in hits]
        time.sleep(0.3)
    if not recids:
        return None
    q = urllib.parse.urlencode({"q": " or ".join(f"refersto:recid:{r}" for r in recids), "size": 250,
                                "fields": "titles,authors.full_name,authors.ids,arxiv_eprints,dois,preprint_date,control_number"})
    out = []
    for h in get("https://inspirehep.net/api/literature?" + q)["hits"]["hits"]:
        m = h["metadata"]
        arxiv = (m.get("arxiv_eprints") or [{}])[0].get("value")
        ids = {i.get("value") for a in m.get("authors", []) for i in a.get("ids", [])}
        names = " ".join(a["full_name"] for a in m.get("authors", [])).lower()
        doi = (m.get("dois") or [{}])[0].get("value") or (("10.48550/arxiv." + arxiv) if arxiv else "")
        out.append({"title": m["titles"][0]["title"], "doi": doi.lower(),
                    "year": int(m["preprint_date"][:4]) if m.get("preprint_date") else None,
                    "venue": "arXiv " + arxiv if arxiv else "INSPIRE", "key": "inspire:" + str(m["control_number"]),
                    "self": ORCID in ids or "Youngik.Lee.1" in ids or arxiv in ARXIV_CONFIRMED
                            or "lee, youngik" in names})
    return out


def zenodo_usage(concepts):
    views = downloads = 0
    for c in sorted(concepts):
        s = get("https://zenodo.org/api/records/" + c.rsplit(".", 1)[-1])["stats"]
        views += s["views"]
        downloads += s["downloads"]
        time.sleep(0.2)
    return {"views": views, "downloads": downloads} if concepts else None


def main():
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    prev = {w["id"]: w for w in old.get("works", [])}
    now = datetime.now(timezone.utc).replace(microsecond=0)
    failures, records = [], []
    for name, fn in (("Crossref", crossref_works), ("DataCite", datacite_works)):
        try:
            records += fn()
        except Exception as exc:
            failures.append(f"{name} discovery: {type(exc).__name__}")
    try:
        candidates = arxiv_candidates()
    except Exception as exc:
        candidates = old.get("arxiv_matches", old.get("arxiv_candidates", []))
        failures.append(f"arXiv discovery: {type(exc).__name__}")
    for c in candidates:
        if c["arxiv"] in ARXIV_CONFIRMED and records:
            records.append({"doi": "10.48550/arxiv." + c["arxiv"].lower(), "title": clean(c["title"]), "cls": "text",
                            "server": "arXiv", "date": c["date"], "category": c.get("category"),
                            "authors": c.get("authors", []),
                            "registry": 0, "registry_citing": []})
    if not records:  # nothing discovered: keep the last complete snapshot
        print("CITATIONS: discovery failed, snapshot kept:", failures)
        return 0
    own = {r["doi"] for r in records} | {r["concept"] for r in records if r.get("concept")}
    works = group(records)
    for w in works:
        p = prev.get(w["id"], {})
        dois = [r["doi"] for r in w["records"]]
        concepts = {r["concept"] for r in w["records"] if r.get("concept")}
        w["errors"] = []
        try:
            citing = None
            try:
                citing = inspire_citing(dois)
            except Exception as exc:
                w["errors"].append(f"INSPIRE: {type(exc).__name__}")
            if citing is None:
                citing = openalex_citing(dois)
        except Exception as exc:
            w["errors"].append(f"OpenAlex: {type(exc).__name__}")
            citing = p.get("citing", []) + p.get("self_citing", [])
        # registry relations add citing DOIs that OpenAlex has not indexed yet
        known = {c["doi"] for c in citing}
        for d in sorted({d for r in w["records"] for d in r["registry_citing"]} - known):
            citing.append({"title": d, "doi": d, "year": None, "venue": "DataCite", "key": d, "self": d in own})
        for c in citing:
            c["self"] = c["self"] or c["doi"] in own
        seen = {c["key"] for c in p.get("citing", [])}
        external = sorted((dict(c, new=bool(p) and c["key"] not in seen) for c in citing if not c["self"]),
                          key=lambda c: (-(c["year"] or 0), c["title"]))
        try:
            usage = zenodo_usage(concepts or {r["doi"] for r in w["records"] if r["server"] == "Zenodo"})
        except Exception as exc:
            w["errors"].append(f"Zenodo: {type(exc).__name__}")
            usage = p.get("usage")
        w.update(citing=external, self_citing=[c for c in citing if c["self"]],
                 citations=len(external), self_citations=len({c["key"] for c in citing if c["self"]}),
                 registry_count=sum(r["registry"] for r in w["records"]), usage=usage,
                 servers=sorted({r["server"] for r in w["records"]}))
        for r in w["records"]:
            r.pop("registry_citing", None)
        failures += [w["id"] + " " + e for e in w["errors"]]
    day = now.date().isoformat()
    point = {"date": day, "works": {w["id"]: {"citations": w["citations"], **(w["usage"] or {})} for w in works}}
    history = [h for h in old.get("history", []) if h["date"] != day] + [point]
    data = {"schema_version": "2.0.0", "updated_at": now.isoformat(), "orcid": ORCID,
            "sources": ["Crossref", "DataCite", "Zenodo", "INSPIRE-HEP", "OpenAlex", "arXiv"],
            "failures": failures, "arxiv_matches": candidates,
            "arxiv_candidates": [c for c in candidates if c["arxiv"] not in ARXIV_CONFIRMED],
            "works": works, "history": history[-HISTORY_LIMIT:]}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"CITATIONS: {len(works)} works ({len(records)} records), "
          f"{sum(w['citations'] for w in works)} external / {sum(w['self_citations'] for w in works)} self citations, "
          f"{len(candidates)} arXiv matches ({len([c for c in candidates if c['arxiv'] not in ARXIV_CONFIRMED])} unconfirmed), failures: {failures or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
