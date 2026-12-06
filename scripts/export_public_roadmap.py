"""Promote a reviewed roadmap snapshot in a private staging checkout."""
import argparse
import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

if __package__:
    from .validate_public_data import validate_roadmap, walk
else:
    from validate_public_data import validate_roadmap, walk


def promote(candidate: Path, manifest: Path, destination: Path) -> bool:
    if any(path.is_symlink() or any(parent.is_symlink() for parent in path.parents)
           for path in (candidate, manifest, destination)):
        raise ValueError('linked path')
    if len({p.resolve() for p in (candidate, manifest, destination)}) != 3:
        raise ValueError('paths must be distinct')
    raw = candidate.read_bytes()
    approval = json.loads(manifest.read_bytes())
    if (not isinstance(approval, dict) or approval.get('artifact') != 'roadmap.json'
            or approval.get('approved') is not True
            or not isinstance(approval.get('approved_by'), str)
            or not approval['approved_by'].strip()
            or approval.get('sha256') != hashlib.sha256(raw).hexdigest()
            or datetime.fromisoformat(approval['approved_at']).utcoffset() is None):
        raise ValueError('approval mismatch')
    snapshot = json.loads(raw)
    if (not isinstance(snapshot, dict) or snapshot.get('schema_version') != '1.0.0'
            or not isinstance(snapshot.get('source_version'), str)
            or not snapshot['source_version'].strip()):
        raise ValueError('invalid snapshot version')
    errors = []
    validate_roadmap(snapshot, errors)
    walk(snapshot, 'roadmap', errors)
    if errors:
        raise ValueError('snapshot failed public data validation')
    if destination.exists() and destination.read_bytes() == raw:
        return False
    staged = None
    try:
        with NamedTemporaryFile(dir=destination.parent, delete=False) as handle:
            staged = Path(handle.name)
            handle.write(raw)
        os.replace(staged, destination)
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('candidate', 'manifest', 'destination'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        changed = promote(args.candidate, args.manifest, args.destination)
    except (OSError, ValueError, TypeError, KeyError):
        parser.exit(1, 'Roadmap promotion failed; review private inputs.\n')
    print('Snapshot updated' if changed else 'Snapshot already current')
