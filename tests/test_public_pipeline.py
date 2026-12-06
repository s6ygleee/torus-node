from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.export_public_notes import export
from scripts import validate_public_data


class PublicExportTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.vault = self.root / "vault"
        self.output = self.root / "out"
        self.vault.mkdir()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def approve(self, source: Path) -> Path:
        manifest = {
            "schema_version": "1.0.0",
            "entries": [
                {
                    "source": source.name,
                    "source_id": "OPEN-001",
                    "allowed_fields": ["body"],
                    "destination": source.name,
                    "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                    "approved": True,
                    "approved_by": "test-reviewer",
                    "approved_at": "2026-12-06T00:00:00Z",
                    "allowed_attachments": [],
                }
            ],
        }
        path = self.root / "manifest.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        return path

    def test_exports_exact_approved_note(self) -> None:
        source = self.vault / "OPEN-001.md"
        source.write_text("# Open problem\n", encoding="utf-8")
        written = export(self.vault, self.approve(source), self.output)
        self.assertEqual(written, [self.output / source.name])
        self.assertIn("Open problem", written[0].read_text(encoding="utf-8"))

    def test_withdrawn_note_absent_from_new_snapshot(self):
        source = self.vault / 'review.md'
        source.write_text('Reviewed fixture', encoding='utf-8')
        manifest = self.approve(source)
        export(self.vault, manifest, self.output)
        manifest.write_text(json.dumps({'schema_version': '1.0.0', 'entries': []}), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'fresh snapshot'):
            export(self.vault, manifest, self.output)
        candidate = self.root / 'next-snapshot'
        self.assertEqual(export(self.vault, manifest, candidate), [])
        self.assertEqual(list(candidate.iterdir()), [])
        self.assertTrue((self.output / source.name).is_file())

    def test_output_write_failure_withholds_entire_snapshot(self):
        from unittest.mock import patch
        source = self.vault / 'note.md'
        source.write_text('Reviewed fixture', encoding='utf-8')
        manifest = self.approve(source)
        with patch.object(Path, 'write_bytes', side_effect=OSError('fixture disk error')):
            with self.assertRaisesRegex(OSError, 'fixture disk error'):
                export(self.vault, manifest, self.output)
        self.assertFalse(self.output.exists())
        self.assertEqual(set(self.root.iterdir()), {self.vault, manifest})

    def test_hash_change_requires_reapproval(self) -> None:
        source = self.vault / "OPEN-001.md"
        source.write_text("# Approved\n", encoding="utf-8")
        manifest = self.approve(source)
        source.write_text("# Changed after approval\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "reapproval required"):
            export(self.vault, manifest, self.output)

    def test_only_markdown_destinations(self) -> None:
        source = self.vault / 'note.md'
        source.write_text('# Reviewed', encoding='utf-8')
        manifest = self.approve(source)
        data = json.loads(manifest.read_text(encoding='utf-8'))
        data['entries'][0]['destination'] = 'index.html'
        manifest.write_text(json.dumps(data), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'invalid destination'):
            export(self.vault, manifest, self.output)
        self.assertFalse(self.output.exists())

    def test_private_metadata_excluded_from_body_approval(self) -> None:
        source = self.vault / 'note.md'
        source.write_text('---\nreviewer: internal\n---\nPublic body', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'front matter'):
            export(self.vault, self.approve(source), self.output)
        self.assertFalse(self.output.exists())

    def test_link_within_vault_is_rejected(self) -> None:
        source = self.vault / 'note.md'
        source.write_text('# Reviewed', encoding='utf-8')
        link = self.vault / 'alias.md'
        try:
            link.symlink_to(source)
        except OSError as error:
            self.skipTest(f'filesystem link unavailable ({error.errno})')
        with self.assertRaisesRegex(ValueError, 'linked source'):
            export(self.vault, self.approve(link), self.output)
        self.assertFalse(self.output.exists())

    def test_private_wikilink_fails_closed(self) -> None:
        source = self.vault / "OPEN-001.md"
        source.write_text("# Public\nSee [[Private Lab Notes]].\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "blocked private reference"):
            export(self.vault, self.approve(source), self.output)

    def test_private_visibility_fails_closed(self) -> None:
        source = self.vault / "OPEN-001.md"
        source.write_text("---\nvisibility: private\n---\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "blocked private reference"):
            export(self.vault, self.approve(source), self.output)


class PublicDataTests(unittest.TestCase):
    def test_catalog_rejects_extra_fields_and_invalid_status(self) -> None:
        snapshot = validate_public_data.load('projects.json')
        snapshot['items'][0]['reviewer_memo'] = 'fixture'
        snapshot['items'][1]['independent_review'] = 'fully_certified'
        errors = []
        validate_public_data.check_catalog_schema(snapshot, 'project', errors)
        self.assertEqual(len(errors), 2)

    def test_roadmap_rejects_unapproved_fields_and_unmapped_status(self) -> None:
        snapshot = validate_public_data.load('roadmap.json')
        snapshot['milestones'][0]['internal_context'] = 'review notes'
        snapshot['milestones'][1]['status'] = 'unmapped'
        errors = []
        validate_public_data.validate_roadmap(snapshot, errors)
        self.assertEqual(len(errors), 2)

    def test_committed_public_data_is_valid(self) -> None:
        self.assertEqual(validate_public_data.main(), 0)

    def test_graph_withholds_unlisted_metadata_and_endpoints(self):
        for collection, key, value in [('nodes', 'editor_note', 'fixture'),
                                       ('edges', 'to', 'UNKNOWN-001'),
                                       ('edges', 'relation', 'unapproved_relation')]:
            with self.subTest(field=key):
                graph = validate_public_data.load('graph.json')
                graph[collection][0][key] = value
                errors = []
                validate_public_data.validate_graph(graph, errors)
                self.assertTrue(errors)

    def test_secret_like_value_is_detected(self) -> None:
        errors: list[str] = []
        validate_public_data.walk({"public_summary": "file://private-note"}, "fixture", errors)
        self.assertTrue(errors)

    def test_forbidden_internal_key_is_detected(self) -> None:
        errors: list[str] = []
        validate_public_data.walk({"linear_id": "TN-123"}, "fixture", errors)
        self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()
