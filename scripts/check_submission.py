#!/usr/bin/env python3
"""Automated filter for research submissions (submissions/<ID>/manifest.json).

Automation can reject a submission or mark its automated checks as passed. It
never accepts a scientific claim: acceptance is a maintainer decision recorded
by merging the pull request and adding a verification-feed entry.

Usage:
  check_submission.py manifest PATH            validate a manifest
  check_submission.py compute PATH             rerun a computation and compare outputs
  check_submission.py lean-scan PATH SRC LOG   scan a built Lean tree and its axiom log
"""

import json
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ID_RE = re.compile(r"SUB-\d{4}-\d{3}")
TARGET_RE = re.compile(r"(?:LC-\d{2}|PRED-\d{3}|BR-\d|P[01]-\d{2}|TN-[A-Z]\d{3}|CLM-\d{3})")
KINDS = {"lean", "computation", "empirical"}
STD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
COMMON = {"id", "kind", "title", "targets", "submitter", "license", "ai_assistance", "claim", "limitations"}
EXTRA = {
    "lean": {"lean"},
    "computation": {"computation"},
    "empirical": {"computation", "data"},
}


def known_targets():
    ids = set()
    lc = json.loads((ROOT / "data/public/logic-chain.json").read_text(encoding="utf-8"))
    ids |= {n["id"] for n in lc["nodes"]} | {p["id"] for p in lc["predictions"]} | {j["id"] for j in lc["junctions"]}
    cc = json.loads((ROOT / "data/public/control-center.json").read_text(encoding="utf-8"))
    ids |= {w["id"] for w in cc["workstreams"]}
    for name in ("challenges.json", "projects.json"):
        p = ROOT / "data/public" / name
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            for item in d.get("items", []):
                if isinstance(item, dict) and "id" in item:
                    ids.add(item["id"])
    return ids


def check_manifest(path):
    path = Path(path)
    errors = []
    try:
        m = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return None, [f"manifest unreadable: {exc}"]
    kind = m.get("kind")
    if kind not in KINDS:
        return m, [f"kind must be one of {sorted(KINDS)}"]
    expected = COMMON | EXTRA[kind]
    if set(m) != expected:
        errors.append(f"keys must be exactly {sorted(expected)}")
        return m, errors
    if not ID_RE.fullmatch(m["id"]) or path.parent.name != m["id"]:
        errors.append("id must be SUB-YYYY-NNN and match the folder name")
    targets = known_targets()
    if not m["targets"] or any(not TARGET_RE.fullmatch(t) or t not in targets for t in m["targets"]):
        errors.append("targets must list existing public IDs (LC, PRED, BR, research track, challenge)")
    if not isinstance(m["ai_assistance"], str) or not m["ai_assistance"].strip():
        errors.append("ai_assistance must describe material AI assistance or say 'none'")
    for key in ("title", "claim", "limitations", "submitter", "license"):
        if not isinstance(m[key], str) or len(m[key].strip()) < 3:
            errors.append(f"{key} is required")
    if kind == "lean":
        lean = m["lean"]
        if set(lean) != {"repository", "commit", "build_targets", "declarations"}:
            errors.append("lean needs repository, commit, build_targets, declarations")
        else:
            if not re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+", lean["repository"]):
                errors.append("lean.repository must be a public GitHub repository URL")
            if not re.fullmatch(r"[0-9a-f]{40}", lean["commit"]):
                errors.append("lean.commit must be a full 40-character commit hash")
            if not lean["declarations"] or not all(re.fullmatch(r"[A-Za-z_][\w.'?!]*", d) for d in lean["declarations"]):
                errors.append("lean.declarations must list fully qualified declaration names")
    if kind in ("computation", "empirical"):
        c = m["computation"]
        if set(c) != {"command", "timeout_seconds", "output", "expected"}:
            errors.append("computation needs command, timeout_seconds, output, expected")
        else:
            if not isinstance(c["command"], list) or not c["command"] or c["command"][0] not in ("python", "python3"):
                errors.append("computation.command must be an argument list starting with python")
            if not (1 <= int(c["timeout_seconds"]) <= 1800):
                errors.append("computation.timeout_seconds must be 1-1800")
            for e in c["expected"]:
                if set(e) != {"name", "value", "tolerance"} or float(e["tolerance"]) < 0:
                    errors.append("each expected value needs name, value, non-negative tolerance")
    if kind == "empirical":
        d = m["data"]
        if set(d) != {"source", "version", "sha256"} or not re.fullmatch(r"[0-9a-f]{64}", str(d.get("sha256", ""))):
            errors.append("data needs source, version and the sha256 of the input file")
    return m, errors


def run_computation(path):
    path = Path(path)
    m, errors = check_manifest(path)
    if errors:
        return errors
    c = m["computation"]
    folder = path.parent
    try:
        proc = subprocess.run(c["command"], cwd=folder, capture_output=True, text=True, timeout=int(c["timeout_seconds"]))
    except subprocess.TimeoutExpired:
        return ["computation timed out"]
    if proc.returncode != 0:
        return [f"computation exited with {proc.returncode}: {proc.stderr[-500:]}"]
    out = folder / c["output"]
    if not out.resolve().is_relative_to(folder.resolve()) or not out.exists():
        return ["declared output file was not produced inside the submission folder"]
    produced = json.loads(out.read_text(encoding="utf-8"))
    for e in c["expected"]:
        got = produced.get(e["name"])
        if not isinstance(got, (int, float)) or not math.isfinite(got):
            errors.append(f"{e['name']}: missing or non-numeric output")
        elif abs(got - float(e["value"])) > float(e["tolerance"]):
            errors.append(f"{e['name']}: got {got}, expected {e['value']} +- {e['tolerance']}")
    return errors


def lean_scan(path, src, axiom_log):
    m, errors = check_manifest(path)
    if errors:
        return errors
    src = Path(src)
    # Text scan of the submitted modules only; comments are removed first. The
    # transitive dependency closure is covered by the #print axioms report below.
    pattern = re.compile(r"^\s*(?:axiom\s|.*\bsorry\b|.*\badmit\b)")
    files = []
    for module in m["lean"]["build_targets"]:
        rel = Path(*module.split(".")).with_suffix(".lean")
        found = [p for p in (src / rel, src / "lean" / rel, src / "src" / rel) if p.exists()]
        if not found:
            errors.append(f"{module}: source file not found")
        files += found[:1]
    for f in files:
        text = re.sub(r"/-.*?-/", lambda c: "\n" * c.group(0).count("\n"), f.read_text(encoding="utf-8", errors="replace"), flags=re.S)
        for line_no, line in enumerate(text.splitlines(), 1):
            if pattern.match(line.split("--", 1)[0]):
                errors.append(f"{f.relative_to(src)}:{line_no}: {line.strip()[:120]}")
    log = Path(axiom_log).read_text(encoding="utf-8", errors="replace")
    if re.search(r"(^|\s)error(\(|:)", log):
        errors.append("the axiom report contains Lean errors")
    for decl in m["lean"]["declarations"]:
        report = re.search(r"'" + re.escape(decl) + r"' (depends on axioms: \[[^\]]*\]|does not depend on any axioms)", log)
        if not report:
            errors.append(f"{decl}: no axiom report (declaration missing or not built)")
    used = set(re.findall(r"depends on axioms: \[([^\]]*)\]", log))
    for group in used:
        for ax in (a.strip() for a in group.split(",")):
            if ax and ax not in STD_AXIOMS:
                errors.append(f"non-standard axiom in dependency closure: {ax}")
    return errors


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    mode, path = argv[1], argv[2]
    if mode == "manifest":
        errors = check_manifest(path)[1]
    elif mode == "compute":
        errors = run_computation(path)
    elif mode == "lean-scan" and len(argv) == 5:
        errors = lean_scan(path, argv[3], argv[4])
    else:
        print(__doc__)
        return 2
    if errors:
        print(f"SUBMISSION CHECK FAILED ({mode}): {path}")
        for e in errors:
            print(" -", e)
        return 1
    print(f"SUBMISSION CHECK PASSED ({mode}): {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
