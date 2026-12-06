#!/usr/bin/env python3
'''Fail-closed validation for committed public portal data.'''

from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'public'

PROJECT_REQUIRED = {
    'id', 'slug', 'title', 'area', 'relation_to_core', 'status',
    'claim_status', 'formal_status', 'independent_review', 'empirical_status',
    'publication_status', 'public_summary', 'confirmed_results', 'limitations',
    'provenance', 'public_evidence_links',
}
CHALLENGE_REQUIRED = {
    'id', 'project_id', 'title', 'difficulty', 'type', 'status',
    'public_summary', 'precise_problem', 'prerequisites', 'resources',
    'success_criteria', 'failure_record', 'submission', 'verification_status',
}
FORBIDDEN_KEYS = {
    'email', 'assignee', 'assignees', 'internal_id', 'linear_id',
    'private_url', 'comments', 'raw_payload', 'token', 'secret',
}
FORBIDDEN_TEXT = [
    re.compile(pattern, re.I)
    for pattern in (
        r'obsidian://', r'file://', r'private://', r'app\.linear\.app',
        r'linear\.app/[a-z0-9_-]+/issue/', r'[A-Z]:[/\\]Users[/\\]',
        r'BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY',
        r'(?:gh[opusu]|sk)-[A-Za-z0-9_-]{20,}',
    )
]


def load(name: str) -> Any:
    path = DATA / name
    if not path.is_file() or path.is_symlink():
        raise ValueError(f'{name}: missing regular file')
    return json.loads(path.read_text(encoding='utf-8'))


def walk(value: Any, location: str, errors: list[str]) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if key.lower() in FORBIDDEN_KEYS:
                errors.append(f'{location}: forbidden public key {key!r}')
            walk(child, f'{location}.{key}', errors)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            walk(child, f'{location}[{index}]', errors)
    elif isinstance(value, str):
        for pattern in FORBIDDEN_TEXT:
            if pattern.search(value):
                errors.append(f'{location}: private or secret-like value matches {pattern.pattern!r}')


def require(record: dict[str, Any], fields: set[str], location: str, errors: list[str]) -> None:
    missing = sorted(fields - set(record))
    if missing:
        missing_text = ', '.join(missing)
        errors.append(f'{location}: missing fields {missing_text}')


def check_catalog_schema(document: dict, kind: str, errors: list[str]) -> None:
    schema = json.loads((ROOT / 'schemas' / f'{kind}.schema.json').read_text(encoding='utf-8'))
    if set(document) != {'schema_version', 'updated_at', 'source_version', 'items'}:
        errors.append(f'{kind}: unexpected catalog fields')
    rows = document.get('items')
    if not isinstance(rows, list):
        errors.append(f'{kind}: expected items array')
        return
    for index, row in enumerate(rows):
        where = f'{kind}[{index}]'
        if not isinstance(row, dict) or set(row) - set(schema['properties']):
            errors.append(f'{where}: unexpected record type or field')
            continue
        require(row, set(schema['required']), where, errors)
        for key, value in row.items():
            rule = schema['properties'][key]
            if 'enum' in rule:
                valid = value in rule['enum']
            elif rule['type'] == 'array':
                valid = (isinstance(value, list) and len(value) >= rule.get('minItems', 0)
                         and all(isinstance(item, str) for item in value))
            else:
                valid = (isinstance(value, str) and len(value) >= rule.get('minLength', 0)
                         and ('pattern' not in rule or re.fullmatch(rule['pattern'], value)))
                if valid and rule.get('format') == 'uri':
                    valid = value.startswith('https://github.com/s6ygleee/torus-node/issues/new?')
            if not valid:
                errors.append(f'{where}.{key}: invalid public value')


def validate_roadmap(snapshot: dict, errors: list[str]) -> None:
    fields = {'schema_version', 'source_version', 'updated_at', 'status_mapping', 'milestones'}
    states = ('Triage', 'Backlog', 'Ready', 'In Progress', 'Review', 'Verification',
              'Done', 'Blocked', 'Canceled')
    mapping = {state: state.lower().replace(' ', '_') for state in states}
    if set(snapshot) != fields or snapshot.get('status_mapping') != mapping:
        errors.append('roadmap: unexpected fields or workflow mapping')
    try:
        stamp = datetime.fromisoformat(snapshot['updated_at'])
        if stamp.utcoffset() is None:
            raise ValueError
    except (KeyError, TypeError, ValueError):
        errors.append('roadmap: expected timestamp with offset')
    records = snapshot.get('milestones')
    if not isinstance(records, list):
        errors.append('roadmap: expected milestone list')
        return
    ids = set()
    for index, row in enumerate(records):
        location = f'roadmap.milestones[{index}]'
        if not isinstance(row, dict) or set(row) != {
            'id', 'title', 'public_summary', 'status', 'target_date', 'evidence'
        }:
            errors.append(f'{location}: unexpected milestone fields')
            continue
        if any(not isinstance(row[key], str) or not row[key].strip()
               for key in row if key != 'evidence'):
            errors.append(f'{location}: expected nonempty text fields')
            continue
        if not re.fullmatch(r'TN-M[0-9]{3}', row['id']) or row['id'] in ids:
            errors.append(f'{location}: invalid or repeated milestone ID')
        ids.add(row['id'])
        if row['status'] not in mapping.values():
            errors.append(f'{location}: unmapped status')
        try:
            date.fromisoformat(row['target_date'])
        except ValueError:
            errors.append(f'{location}: invalid target date')
        links = row['evidence']
        if not isinstance(links, list) or not links or not all(
            isinstance(link, str) and re.fullmatch(r'(?:docs|data/public)/[\w-]+\.(?:json|md)', link)
            and (ROOT / link).is_file() for link in links
        ):
            errors.append(f'{location}: expected public repository evidence files')


def validate_graph(graph: dict, errors: list[str]) -> set[str]:
    known_nodes = set()
    if (set(graph) != {'schema_version', 'updated_at', 'nodes', 'edges'}
            or not isinstance(graph['nodes'], list) or not isinstance(graph['edges'], list)):
        errors.append('graph: unexpected structure')
        return known_nodes
    for index, node in enumerate(graph['nodes']):
        if (not isinstance(node, dict)
                or set(node) != {'id', 'kind', 'title', 'status', 'public_summary', 'source'}
                or not all(isinstance(value, str) and value.strip() for value in node.values())):
            errors.append(f'graph.nodes[{index}]: unexpected public fields')
            continue
        identifier = node['id']
        if not re.fullmatch(r'[A-Z]+-[0-9]+', identifier) or identifier in known_nodes:
            errors.append(f'graph.nodes[{index}]: invalid or duplicate ID')
        known_nodes.add(identifier)
        source = node.get('source')
        if not isinstance(source, str) or not (
            re.fullmatch(r'https://github\.com/s6ygleee/torus-node-lean4/blob/[0-9a-f]{40}/[\w./-]+(?:#L\d+)?', source)
            or (re.fullmatch(r'(?:docs|data/public)/[\w-]+\.(?:md|json)', source)
                and (ROOT / source).is_file())
        ):
            errors.append(f'graph.nodes[{index}]: unsupported source reference')
    for index, edge in enumerate(graph['edges']):
        if (not isinstance(edge, dict) or set(edge) != {'from', 'to', 'relation'}
                or not all(isinstance(value, str) for value in edge.values())
                or edge['from'] not in known_nodes or edge['to'] not in known_nodes
                or edge['relation'] not in {'depends_on', 'interpreted_under', 'source_evidence', 'not_implied_by'}):
            errors.append(f'graph.edges[{index}]: unknown relation, endpoint or field')
    return known_nodes


def main() -> int:
    errors: list[str] = []
    try:
        projects = load('projects.json')
        challenges = load('challenges.json')
        roadmap = load('roadmap.json')
        graph = load('graph.json')
        evidence = load('evidence.json')
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f'PUBLIC DATA CHECK FAILED\n- {exc}')
        return 1

    documents = {
        'projects': projects,
        'challenges': challenges,
        'roadmap': roadmap,
        'graph': graph,
        'evidence': evidence,
    }
    for name, document in documents.items():
        walk(document, name, errors)
        if document.get('schema_version') != '1.0.0':
            errors.append(f'{name}: unsupported schema_version')
        if not document.get('updated_at'):
            errors.append(f'{name}: missing updated_at')

    validate_roadmap(roadmap, errors)
    check_catalog_schema(projects, 'project', errors)
    check_catalog_schema(challenges, 'challenge', errors)
    if errors:
        print('PUBLIC DATA CHECK FAILED\n- ' + '\n- '.join(errors))
        return 1
    project_ids: set[str] = set()
    for index, project in enumerate(projects.get('items', [])):
        location = f'projects.items[{index}]'
        require(project, PROJECT_REQUIRED, location, errors)
        identifier = project.get('id', '')
        if not re.fullmatch(r'TN-P[0-9]{3}', identifier):
            errors.append(f'{location}: invalid project ID')
        if identifier in project_ids:
            errors.append(f'{location}: duplicate project ID {identifier}')
        project_ids.add(identifier)
        if not project.get('limitations'):
            errors.append(f'{location}: at least one limitation is required')

    challenge_ids: set[str] = set()
    for index, challenge in enumerate(challenges.get('items', [])):
        location = f'challenges.items[{index}]'
        require(challenge, CHALLENGE_REQUIRED, location, errors)
        identifier = challenge.get('id', '')
        project_id = challenge.get('project_id')
        if not re.fullmatch(r'TN-C[0-9]{3}', identifier):
            errors.append(f'{location}: invalid challenge ID')
        if identifier in challenge_ids:
            errors.append(f'{location}: duplicate challenge ID {identifier}')
        challenge_ids.add(identifier)
        if project_id not in project_ids:
            errors.append(f'{location}: unknown project_id {project_id!r}')

    known_nodes = validate_graph(graph, errors)

    if errors:
        print('PUBLIC DATA CHECK FAILED')
        for error in errors:
            print(f'- {error}')
        return 1

    print(
        'PUBLIC DATA CHECK PASSED: '
        f'{len(project_ids)} projects, {len(challenge_ids)} challenges, '
        f'{len(known_nodes)} graph nodes'
    )
    return 0


if __name__ == '__main__':
    sys.exit(main())
