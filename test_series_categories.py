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
        journal = '/store/'
        for lang in ('', 'en/', 'ja/', 'es/'):
            root = Path('dist') / lang
            doc = (root / 'fall-inspector/index.html').read_text(encoding='utf-8')
            sections = dict(re.findall(r'<section class="editorial-section"><h2>(.*?)</h2>(.*?)</section>', doc, re.S))
            season = COPY[lang.rstrip('/') or 'ko']['season']
            self.assertLess(list(sections).index(season+' 2'), list(sections).index(season+' 1'))
            ids = re.findall(r'data-series-work="([^"]+)"', sections[season+' 2'])
            self.assertEqual(ids[:4], ['RmIs3bKQXIc', '7FAdcoS_DAg', 'FjSWVMjwhNA', 'Olz_lwvipDY'])
            for ep in (1, 2, 3):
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
        self.assertIn(f'href="{journal}" aria-current="location"', notes)
        store = Path('dist/store/index.html').read_text(encoding='utf-8')
        self.assertIn(f'href="{journal}" aria-current="page"', store)

    def test_home_store_carousel(self):
        from storefront import PRODUCTS
        store = Path('dist/store/index.html').read_text(encoding='utf-8')
        for lang in ('', 'en/', 'ja/', 'es/'):
            page = (Path('dist') / lang / 'index.html').read_text(encoding='utf-8')
            popup = page.split('<dialog id="journal-offer"', 1)[1].split('</dialog>', 1)[0]
            self.assertEqual(popup.count('class="jo-slide '), len(PRODUCTS))
            self.assertEqual(popup.count(' inert aria-hidden="true"'), len(PRODUCTS) - 1)
            for code in ('prev', 'next'):
                self.assertIn(f'class="jo-{code}" aria-label=', popup)
            for item in PRODUCTS:
                self.assertEqual(popup.count(f'href="/store/#{item.anchor}"'), 1)
                self.assertIn(f'id="{item.anchor}"', store)
                self.assertIn(f'{item.price:,}', popup)

    def test_store_products(self):
        from inspector_notes import ROUTE, LATPEED_URL, LITTLY_URL, SECOND_SHOPS, SET_SHOPS
        store = Path('dist/store/index.html').read_text(encoding='utf-8')
        detail = Path('dist/fall-inspector/production-notes/index.html').read_text(encoding='utf-8')
        cards = re.findall(r'<article class="ds-item .*?</article>', store, re.S)
        self.assertEqual(len(cards), 6)
        self.assertIn('PC용 ZIP', cards[0])
        self.assertNotIn('PDF', cards[0])
        for card, (target, shops, price, regular) in zip(cards, [
            ('engine-guide', ('https://www.latpeed.com/products/cdE27', 'https://litt.ly/dra9oncinema/sale/D6OrrKB'), '49,900', '79,000'),
            ('first-film', ('https://www.latpeed.com/products/o-ZGI', 'https://litt.ly/dra9oncinema/sale/AWa85hO'), '29,900', None),
            ('making', (LATPEED_URL, LITTLY_URL), '39,900', '55,000'),
            ('direction', SECOND_SHOPS, '39,900', '55,000'),
            ('sets', SET_SHOPS, '79,800', '110,000'),
            ('sets', ('https://www.latpeed.com/products/GyH1K', 'https://litt.ly/dra9oncinema/sale/qGLgr5Q'), '99,900', None),
        ]):
            self.assertIn(f'href="#{target}"', card)
            self.assertEqual(store.count(f'id="{target}"'), 1)
            self.assertLess(store.index('id="product-master"'), store.index(f'id="{target}"'))
            self.assertIn(f'<strong>{price}<small>원</small></strong>', card)
            if regular:
                self.assertIn(f'<del>{regular}원</del>', card)
                self.assertIn('37%' if target == 'engine-guide' else '27%', card)
            else:
                self.assertNotIn('<del>', card)
                self.assertNotIn('27%', card)
            for kind, link in zip(('ds-buy','ds-alt'), shops):
                self.assertIn(f'class="{kind}" href="{link}"', card)

        for marker in ('id="chapters"', 'id="pn-cost-title"', 'id="staging"', 'id="guide"', 'id="reading"'):
            self.assertIn(marker, detail)
            self.assertEqual(store.count(marker), 1)
        self.assertEqual(store.count('class="pn-shots"'), 1)

    def test_store_title_and_purchase_links(self):
        from inspector_notes import ROUTE, TITLE, SUBTITLE, LITTLY_URL, LATPEED_URL, SECOND, SET_SHOPS, SECOND_SHOPS
        from drama_making import GUIDE
        for route in (ROUTE, GUIDE, '/'):
            html = (Path('dist') / route.strip('/') / 'index.html').read_text(encoding='utf-8')
            content = ' '.join(re.sub(r'<[^>]+>', ' ', html).split())
            self.assertIn(SECOND, content)
            if route != '/':
                self.assertIn(TITLE, content)
                self.assertIn(SUBTITLE, content)
                for target in (LITTLY_URL, LATPEED_URL):
                    self.assertIn(f'href="{target}"', html)
            else:
                self.assertIn('href="/store/#volume-2"', html)
            if route == ROUTE:
                self.assertLess(html.index('class="ed-set"'), html.index('id="volume-2"'))
                self.assertLess(html.index('id="volume-2"'), html.index('id="volume-1"'))
                for marker, price, links in [('class="ed-set"', '79,800', SET_SHOPS),
                                             ('id="volume-2"', '39,900', SECOND_SHOPS),
                                             ('id="volume-1"', '39,900', (LATPEED_URL, LITTLY_URL))]:
                    part = html.split(marker, 1)[1].split('</section>' if links == SET_SHOPS else '</article>', 1)[0]
                    self.assertIn(price, part)
                    if links == SET_SHOPS:
                        self.assertNotIn('<img', part)
                    for target in links:
                        self.assertIn(f'href="{target}"', part)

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
