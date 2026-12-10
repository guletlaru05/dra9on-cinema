"""Built series routes must partition the catalog and preserve episode navigation."""
import json
import re
import unittest
from pathlib import Path


class SeriesCategories(unittest.TestCase):
    def test_catalog_partition_and_entry_links(self):
        for lang in ('', 'en/', 'ja/', 'es/'):
            root = Path('dist') / lang
            records = json.loads((root / 'catalog.js').read_text(encoding='utf-8').split(' = ', 1)[1].rstrip(';\n'))
            pages = {}
            for route in ('fall-707', 'fall-inspector'):
                doc = (root / route / 'index.html').read_text(encoding='utf-8')
                pages[route] = set(re.findall(r'data-series-work="([^"]+)"', doc))
                canonical = re.search(r'<link rel="canonical" href="([^"]+)"', doc)[1]
                self.assertTrue(canonical.endswith('/' + lang + route + '/'))
                self.assertIn(canonical, Path('dist/sitemap.xml').read_text(encoding='utf-8'))
            expected_inspector = {w['id'] for w in records if w['category'] == 'inspector' or '/watch/fall-inspector-' in w['path']}
            expected_fall = {w['id'] for w in records if w['category'] in ('full', 'trailer', 'spinoff', 'ost') or re.fullmatch(r's\d+', w['category'])} - expected_inspector
            self.assertEqual(pages['fall-inspector'], expected_inspector)
            self.assertEqual(pages['fall-707'], expected_fall)
            self.assertFalse(pages['fall-707'] & pages['fall-inspector'])
            home = (root / 'index.html').read_text(encoding='utf-8')
            for route in pages:
                self.assertIn('class="series-door" href="/' + lang + route + '/"', home)

    def test_active_series_and_breadcrumbs(self):
        for lang in ('', 'en/', 'ja/', 'es/'):
            for slug, route in [('fall-inspector-ep1', 'fall-inspector'), ('fall-707-s1-ep1', 'fall-707')]:
                page = Path('dist') / lang / 'watch' / slug / 'index.html'
                doc = page.read_text(encoding='utf-8')
                self.assertIn('href="/' + lang + route + '/" aria-current="location"', doc)
                breadcrumb = re.search(r'<nav class="breadcrumb"[^>]*>(.*?)</nav>', doc)[1]
                self.assertIn('href="/' + lang + route + '/"', breadcrumb)


if __name__ == '__main__':
    unittest.main()
