import unittest

from tools import apply_site_nav as nav


class SiteNavTests(unittest.TestCase):
    def test_every_page_uses_the_single_navigation(self):
        self.assertEqual(nav.apply(check_only=True), [])

    def test_every_site_map_page_exists(self):
        self.assertEqual([p for p in nav.all_pages() if not (nav.ROOT / p).exists()], [])


if __name__ == "__main__":
    unittest.main()
