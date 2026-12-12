from __future__ import annotations

import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [
    ROOT / 'README.md',
    ROOT / 'publications.html',
    ROOT / 'updates.html',
    ROOT / 'research-record.html',
    ROOT / 'verification.html',
    ROOT / 'CITATION.cff',
]
PROTECTED = [
    'https://github.com/s6ygleee/torus-node-lean4',
    'https://doi.org/10.20944/preprints202611.0941.v1',
    'https://doi.org/10.20944/preprints202611.0941.v2',
    'https://github.com/s6ygleee/torus-node-lean4/releases/tag/v1.0.0',
    'https://github.com/s6ygleee/torus-node-lean4/releases/tag/v1.1.0',
    'https://doi.org/10.5281/zenodo.23863514',
    'https://doi.org/10.5281/zenodo.24229820',
    'https://doi.org/10.5281/zenodo.23863513',
]


class PublishedLinkTests(unittest.TestCase):
    def test_version_records_remain_clickable(self) -> None:
        class Anchors(HTMLParser):
            def handle_starttag(self, tag, attrs):
                if tag == 'a':
                    destinations.add(dict(attrs).get('href'))

        destinations = set()
        Anchors().feed((ROOT / 'research-record.html').read_text(encoding='utf-8'))
        required = {url for url in PROTECTED if '/releases/tag/' in url or '/preprints' in url}
        for record in ('23863514', '24229820', '24651294', '24651295', '24657362',
                       '24657363', '24727595', '24727813', '24890768',
                       '24890913', '24974331'):
            required.add('https://doi.org/10.5281/zenodo.' + record)
        self.assertEqual(required - destinations, set())

    def test_published_references_remain_in_public_sources(self) -> None:
        public_text = '\n'.join(path.read_text(encoding='utf-8') for path in SOURCES)
        missing = [reference for reference in PROTECTED if reference not in public_text]
        self.assertEqual(missing, [], f'missing protected references: {missing}')


if __name__ == '__main__':
    unittest.main()
