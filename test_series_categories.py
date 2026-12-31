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

    def test_inspector_seasons_and_journal(self):
        from series_categories import COPY
        journal = '/fall-inspector/production-notes/'
        for lang in ('', 'en/', 'ja/', 'es/'):
            root = Path('dist') / lang
            doc = (root / 'fall-inspector/index.html').read_text(encoding='utf-8')
            sections = dict(re.findall(r'<section class="editorial-section"><h2>(.*?)</h2>(.*?)</section>', doc, re.S))
            season = COPY[lang.rstrip('/') or 'ko']['season']
            self.assertLess(list(sections).index(season+' 2'), list(sections).index(season+' 1'))
            ids = re.findall(r'data-series-work="([^"]+)"', sections[season+' 2'])
            self.assertEqual(ids[:3], ['RmIs3bKQXIc', '7FAdcoS_DAg', 'FjSWVMjwhNA'])
            for ep in (1, 2):
                page = (root / f'watch/fall-inspector-s2-ep{ep}/index.html').read_text(encoding='utf-8')
                self.assertIn(f'class="next-episode" href="/{lang}watch/fall-inspector-s2-ep{ep+1}/"', page)
            home = (root / 'index.html').read_text(encoding='utf-8')
            for html in (home, doc):
                primary = re.search(r'class="home-explore-primary">(.*?)</div>', html, re.S)[1]
                label = {'': '스토어', 'en/': 'Store', 'ja/': 'ストア', 'es/': 'Tienda'}[lang]
                self.assertIn(f'href="{journal}">{label}</a>', primary)
                self.assertIn(f'class="nav-link" href="{journal}">{label}</a>', html)
                self.assertEqual(primary.count(f'href="{journal}"'), 1)
                self.assertEqual(html.count(f'class="nav-link" href="{journal}"'), 1)
        notes = Path('dist/fall-inspector/production-notes/index.html').read_text(encoding='utf-8')
        self.assertIn(f'href="{journal}" aria-current="page"', notes)

    def test_store_title_and_purchase_links(self):
        from inspector_notes import ROUTE, TITLE, SUBTITLE, LITTLY_URL, LATPEED_URL
        from drama_making import GUIDE
        for route in (ROUTE, GUIDE, '/'):
            html = (Path('dist') / route.strip('/') / 'index.html').read_text(encoding='utf-8')
            content = ' '.join(re.sub(r'<[^>]+>', ' ', html).split())
            self.assertIn(TITLE, content)
            self.assertIn(SUBTITLE, content)
            if route != '/':
                for target in (LITTLY_URL, LATPEED_URL):
                    self.assertIn(f'href="{target}"', html)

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
