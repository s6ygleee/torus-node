import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from scripts.export_public_roadmap import promote
from scripts.validate_public_data import DATA


class RoadmapExportTests(unittest.TestCase):
    def test_promotion_and_preservation(self):
        with tempfile.TemporaryDirectory() as folder:
            candidate, manifest, destination = (
                Path(folder) / name for name in ('candidate', 'approval', 'roadmap.json'))
            raw = (DATA / 'roadmap.json').read_bytes()
            candidate.write_bytes(raw)
            approval = dict(approved=True, approved_by='fixture', artifact='roadmap.json',
                            approved_at='2026-12-06T00:00:00Z',
                            sha256=hashlib.sha256(raw).hexdigest())
            manifest.write_text(json.dumps(approval), encoding='utf-8')
            self.assertTrue(promote(candidate, manifest, destination))
            self.assertFalse(promote(candidate, manifest, destination))
            snapshot = json.loads(raw)
            snapshot['milestones'][0]['comments'] = ['internal fixture']
            changed = json.dumps(snapshot).encode()
            candidate.write_bytes(changed)
            with self.assertRaisesRegex(ValueError, 'approval mismatch'):
                promote(candidate, manifest, destination)
            approval['sha256'] = hashlib.sha256(changed).hexdigest()
            manifest.write_text(json.dumps(approval), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'validation'):
                promote(candidate, manifest, destination)
            self.assertEqual(destination.read_bytes(), raw)
