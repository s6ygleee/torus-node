#!/usr/bin/env python3
"""Export the public logic chain as an Obsidian vault anyone can open.

Usage: python tools/export_obsidian_vault.py PORTAL_ROOT [OUTPUT_DIR]
The public vault is generated only from data/public; it contains no private notes.

Writes, inside this Vault:
  08_Predictions/chain/LC-*.md, PRED-*.md, BR-*.md   one note per chain element
  09_Experiments/EXP-*.md                            one note per experiment
  08_Predictions/Logic-Chain.canvas                  the route board as an Obsidian Canvas
  .obsidian/graph.json                               colour groups by status tag

Every generated note keeps the text under "## Operator notes" between runs, so
private reasoning written in Obsidian is never overwritten. The portal JSON stays
the public source; edit it through a reviewed pull request, then rerun this script.
"""

import json
import sys
from pathlib import Path

VAULT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path(__file__).resolve().parents[1] / "obsidian-vault"
KEEP = "## Your notes"
COLORS = {"open": "1", "conditional": "3", "proved": "4", "consistent": "4", "untested": "5", "failed": "1", "internal": "6", "refuted": "1"}
GRAPH = [("tag:#status/open", 0xE07A7A), ("tag:#status/conditional", 0xD9BB73), ("tag:#status/proved", 0x8DD7AF),
         ("tag:#status/consistent", 0x8DD7AF), ("tag:#status/untested", 0x69D4D0), ("tag:#status/failed", 0xFF8FA3),
         ("tag:#importance/critical", 0xFF5A5A), ("path:09_Experiments", 0xB9AFE7)]


def keep_notes(path):
    if path.exists():
        text = path.read_text(encoding="utf-8")
        if KEEP in text:
            return text[text.index(KEEP):]
    return KEEP + "\n\n"


def write_note(path, props, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["---"]
    for k, v in props.items():
        if isinstance(v, list):
            lines.append(f"{k}:")
            lines += [f"  - {x}" for x in v]
        else:
            lines.append(f"{k}: {json.dumps(v, ensure_ascii=False) if isinstance(v, str) and (':' in v or '#' in v) else v}")
    lines.append("---")
    text = "\n".join(lines) + "\n\n" + body.rstrip() + "\n\n" + keep_notes(path)
    path.write_text(text, encoding="utf-8", newline="\n")


def main(portal):
    portal = Path(portal)
    chain = json.loads((portal / "data/public/logic-chain.json").read_text(encoding="utf-8"))
    exps = json.loads((portal / "data/public/experiments.json").read_text(encoding="utf-8"))
    site = "https://www.levakuda.com/torus-node/logic-chain.html#"
    out = VAULT / "08_Predictions/chain"
    incoming = {}
    for e in chain["edges"]:
        incoming.setdefault(e["to"], []).append(e)
    outgoing = {}
    for e in chain["edges"]:
        outgoing.setdefault(e["from"], []).append(e)
    preds_of = {}
    for p in chain["predictions"]:
        preds_of.setdefault(p["from"], []).append(p["id"])

    for n in chain["nodes"]:
        up = "\n".join(f"- [[{e['from']}]] ({e['label'] or e['status']})" for e in incoming.get(n["id"], [])) or "- none"
        down = "\n".join(f"- [[{e['to']}]] ({e['label'] or e['status']})" for e in outgoing.get(n["id"], [])) or "- none"
        preds = "\n".join(f"- [[{p}]]" for p in preds_of.get(n["id"], [])) or "- none"
        body = (f"# {n['id']} {n['title']}\n\n{n['what']}\n\n## Evidence and limits\n\n{n['evidence']}\n\n## Branches\n\n{n['branches']}\n\n"
                f"## Depends on\n\n{up}\n\n## Leads to\n\n{down}\n\n## Predictions from here\n\n{preds}\n\n"
                f"Public: [{n['id']}]({site}{n['id']})" + (f" · Track: {n['track']}" if n["track"] else ""))
        write_note(out / f"{n['id']}.md", {"chain_id": n["id"], "kind": "chain-step", "status": n["status"], "importance": n["importance"],
                                           "track": n["track"] or "none", "tags": [f"status/{n['status']}", f"importance/{n['importance']}", "chain/step"]}, body)

    for p in chain["predictions"]:
        ex = "\n".join(f"- [[{x}]]" for x in p["experiments"]) or "- none listed"
        body = (f"# {p['id']} {p['title']}\n\nRoute: {p['path']} · from [[{p['from']}]]\n\n| | |\n|---|---|\n| Model value | {p['value']} |\n"
                f"| Comparison | {p['comparison']} |\n| Verdict | {p['verdict']} |\n| Conditions | {p['experiment']} |\n\n## Experiments\n\n{ex}\n\n"
                f"Public: [{p['id']}]({site}{p['id']})")
        write_note(out / f"{p['id']}.md", {"chain_id": p["id"], "kind": "prediction", "status": p["status"], "route": p["path"],
                                           "tags": [f"status/{p['status']}", "chain/prediction"]}, body)

    for j in chain["junctions"]:
        body = f"# {j['id']} {j['at']}\n\nArms: {j['arms']}\n\nWhat selects: {j['selector']}\n\nPublic: [{j['id']}]({site}{j['id']})"
        write_note(out / f"{j['id']}.md", {"chain_id": j["id"], "kind": "branch-point", "status": j["status"], "importance": j["importance"],
                                           "tags": [f"status/{j['status']}", f"importance/{j['importance']}", "chain/branch"]}, body)

    for x in exps["experiments"]:
        src = "\n".join(f"- [{s['label']}]({s['url']})" for s in x["sources"])
        preds = "\n".join(f"- [[{p}]]" for p in x["predictions"])
        body = f"# {x['name']}\n\n{x['observable']} · {x['location']}\n\nStatus: {x['status']} (checked {x['checked']})\n\n{x['coverage']}\n\n## Tests\n\n{preds}\n\n## Sources\n\n{src}"
        write_note(VAULT / "09_Experiments" / f"{x['id']}.md", {"chain_id": x["id"], "kind": "experiment", "status": x["status"], "checked": x["checked"],
                                                              "tags": ["chain/experiment", f"experiment/{x['status']}"]}, body)

    # Canvas (JSON Canvas 1.0): the same route board, every box opens its note.
    nodes, edges = [], []
    for n in chain["nodes"]:
        nodes.append({"id": n["id"], "type": "file", "file": f"08_Predictions/chain/{n['id']}.md", "x": n["x"] * 2, "y": n["y"] * 2, "width": n["w"] * 2, "height": max(n["h"] * 2, 120), "color": COLORS[n["status"]]})
    for p in chain["predictions"]:
        nodes.append({"id": p["id"], "type": "file", "file": f"08_Predictions/chain/{p['id']}.md", "x": 2200, "y": p["y"] * 2, "width": 520, "height": 90, "color": COLORS[p["status"]]})
        edges.append({"id": f"e-{p['from']}-{p['id']}", "fromNode": p["from"], "fromSide": "right", "toNode": p["id"], "toSide": "left", "color": COLORS[p["status"]]})
    for j in chain["junctions"]:
        nodes.append({"id": j["id"], "type": "file", "file": f"08_Predictions/chain/{j['id']}.md", "x": j["x"] * 2 - 60, "y": j["y"] * 2 - 30, "width": 120, "height": 60, "color": COLORS[j["status"]]})
    for e in chain["edges"]:
        edges.append({"id": f"e-{e['from']}-{e['to']}", "fromNode": e["from"], "toNode": e["to"], "label": e["label"], "color": COLORS[e["status"]]})
    (VAULT / "08_Predictions/Logic-Chain.canvas").write_text(json.dumps({"nodes": nodes, "edges": edges}, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")

    graph_path = VAULT / ".obsidian/graph.json"
    graph_path.parent.mkdir(exist_ok=True)
    graph = json.loads(graph_path.read_text(encoding="utf-8")) if graph_path.exists() else {}
    graph["colorGroups"] = [{"query": q, "color": {"a": 1, "rgb": rgb}} for q, rgb in GRAPH]
    graph_path.write_text(json.dumps(graph, indent=2), encoding="utf-8", newline="\n")
    crit = [n["id"] for n in chain["nodes"] if n["importance"] == "critical"] + [j["id"] for j in chain["junctions"] if j["importance"] == "critical"]
    start = (
        "# Torus-Node public vault\n\n"
        "Open this folder in Obsidian (Open folder as vault). Every note is generated from the public website data; "
        "nothing private is included.\n\n"
        "- Route board: [[Logic-Chain.canvas]]\n"
        "- Steps: " + " · ".join(f"[[{n['id']}]]" for n in chain["nodes"]) + "\n"
        "- Predictions: " + " · ".join(f"[[{p['id']}]]" for p in chain["predictions"]) + "\n"
        "- Branch points: " + " · ".join(f"[[{j['id']}]]" for j in chain["junctions"]) + "\n"
        "- Experiments: " + " · ".join(f"[[{x['id']}]]" for x in exps["experiments"]) + "\n"
        "- Critical weak points: " + " · ".join(f"[[{c}]]" for c in crit) + "\n\n"
        "Graph view colours: red open, gold conditional, green proved or consistent, cyan untested, violet experiments.\n\n"
        "Author: Youngik (Tom) Lee, ORCID 0000-0002-8993-7726. Cite: Lee, Y. (2026), A Torus-Node Model for "
        "Emergent Spacetime, Gravity, and Gauge Structure, Preprints.org, https://www.preprints.org/manuscript/202611.0941. "
        "Text and data CC BY 4.0: reuse requires attribution.\n\n"
        "Write your own reasoning under \"## Your notes\" in any note; re-exports keep it. "
        "To submit a result, follow https://www.levakuda.com/torus-node/contribute.html\n"
    )
    (VAULT / "00 Start here.md").write_text(start, encoding="utf-8", newline="\n")
    if VAULT.name == "obsidian-vault":
        import zipfile
        dl = VAULT.parent / "assets/downloads"
        dl.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(dl / "torus-node-public-vault.zip", "w", zipfile.ZIP_STORED) as z:
            # Byte-identical on every platform: ordinal path order, fixed host system and permissions.
            for f in sorted((p for p in VAULT.rglob("*") if p.is_file()), key=lambda p: p.relative_to(VAULT).as_posix()):
                if f.is_file():
                    info = zipfile.ZipInfo("torus-node-public-vault/" + f.relative_to(VAULT).as_posix(), date_time=(2026, 1, 1, 0, 0, 0))
                    info.compress_type = zipfile.ZIP_STORED
                    info.create_system = 3
                    info.external_attr = 0o100644 << 16
                    z.writestr(info, f.read_bytes())
    total = len(chain["nodes"]) + len(chain["predictions"]) + len(chain["junctions"]) + len(exps["experiments"])
    print(f"SYNCED {total} notes, 1 canvas, {len(GRAPH)} graph colour groups")
    return 0


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
