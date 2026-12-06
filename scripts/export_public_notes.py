#!/usr/bin/env python3
'''Export only hash-approved Markdown notes from a private Vault.'''

from __future__ import annotations

import argparse
import hashlib
import json
import re
import stat
import sys
import tempfile
from pathlib import Path

BLOCKED = [
    re.compile(pattern, re.I)
    for pattern in (
        r'(?m)^visibility:\s*private\s*$',
        r'!?\[\[',
        r'obsidian://',
        r'file://',
        r'private://',
        r'app\.linear\.app',
        r'linear\.app/[a-z0-9_-]+/issue/',
        r'[A-Z]:[/\\]Users[/\\]',
        r'BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY',
        r'(?:gh[opusu]|sk)-[A-Za-z0-9_-]{20,}',
    )
]


def inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def contains_symlink(path: Path, root: Path) -> bool:
    current = path
    while inside(current, root):
        if current.is_symlink() or (
            current.exists() and
            getattr(current.lstat(), 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            return True
        if current == root:
            break
        current = current.parent
    return False


def export(vault: Path, manifest_path: Path, output: Path) -> list[Path]:
    for root in (vault.absolute(), output.absolute()):
        if contains_symlink(root, Path(root.anchor)):
            raise ValueError('linked Vault or output root')
    vault = vault.resolve()
    output = output.resolve()
    if inside(output, vault) or inside(vault, output):
        raise ValueError('export snapshot must be separate from the Vault')
    if output.exists():
        raise ValueError('use a fresh snapshot path for every export')
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    entries = manifest.get('entries')
    if manifest.get('schema_version') != '1.0.0' or not isinstance(entries, list):
        raise ValueError('invalid approval manifest')

    planned: list[tuple[Path, bytes]] = []
    destinations: set[Path] = set()
    for index, entry in enumerate(entries):
        label = f'entries[{index}]'
        if entry.get('approved') is not True:
            raise ValueError(f'{label}: not approved')
        if entry.get('allowed_fields') != ['body'] or not entry.get('source_id'):
            raise ValueError(f'{label}: source ID and explicit body approval required')
        if not entry.get('approved_by') or not entry.get('approved_at'):
            raise ValueError(f'{label}: missing approval identity or time')
        if entry.get('allowed_attachments') not in (None, []):
            raise ValueError(f'{label}: attachments require a separate reviewed exporter')

        source_name = Path(entry.get('source', ''))
        source = vault / source_name
        if source_name.anchor or '..' in source_name.parts or contains_symlink(source, vault):
            raise ValueError(f'{label}: invalid or linked source')
        source = source.resolve(strict=True)
        if not inside(source, vault):
            raise ValueError(f'{label}: source escapes Vault or uses a symlink')
        if source.suffix.lower() != '.md' or not source.is_file():
            raise ValueError(f'{label}: source must be a Markdown file')
        content = source.read_bytes()
        if hashlib.sha256(content).hexdigest() != entry.get('sha256'):
            raise ValueError(f'{label}: content hash changed; reapproval required')

        relative_destination = Path(entry.get('destination', ''))
        if (relative_destination.anchor or '..' in relative_destination.parts
                or relative_destination.suffix.lower() != '.md'
                or contains_symlink(output / relative_destination, output)):
            raise ValueError(f'{label}: invalid destination')
        destination = (output / relative_destination).resolve()
        if not inside(destination, output) or destination in destinations:
            raise ValueError(f'{label}: destination escapes output or is duplicated')
        destinations.add(destination)

        text = content.decode('utf-8')
        for pattern in BLOCKED:
            if pattern.search(text):
                raise ValueError(f'{label}: blocked private reference matches {pattern.pattern!r}')
        if text.lstrip('\ufeff \r\n\t').splitlines()[:1] in (['---'], ['+++']):
            raise ValueError(f'{label}: prepare a reviewed body without front matter')
        planned.append((destination, content))

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temporary:
        staged = Path(temporary) / 'snapshot'
        staged.mkdir()
        for destination, content in planned:
            target = staged / destination.relative_to(output)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        staged.rename(output)
    return [path for path, _ in planned]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--vault', required=True, type=Path)
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    try:
        written = export(args.vault, args.manifest, args.output)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f'PUBLIC EXPORT FAILED: {exc}', file=sys.stderr)
        return 1
    print(f'PUBLIC EXPORT PASSED: {len(written)} approved notes')
    return 0


if __name__ == '__main__':
    sys.exit(main())
