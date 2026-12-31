"""Invariants for phone playback and Inspector purchase placeholders."""
import json
from pathlib import Path
import unittest
from PIL import Image
from inspector_notes import purchase, shop_controls

ROOT = Path(__file__).parent

class InspectorPageTests(unittest.TestCase):
    def test_store_links_can_be_enabled_independently(self):
        empty = purchase('', '구매', 'pn-buy')
        self.assertIn('disabled', empty)
        self.assertNotIn('href=', empty)
        enabled = purchase('https://example.com/?a=1&b=2','구매','pn-alt')
        self.assertIn('href="https://example.com/?a=1&amp;b=2"', enabled)
        with self.assertRaises(ValueError):
            purchase('javascript:alert(1)', '구매', 'pn-alt')

    def test_store_selection(self):
        a, b = 'https://example.org/a', 'https://example.org/b'
        for store in [(a,''),('',a),(a,a)]:
            html = shop_controls(*store)
            self.assertIn(f'class="pn-buy" href="{a}"', html)
            self.assertNotIn('pn-alt', html)
            self.assertNotIn('pn-pending', html)
        self.assertIn('pn-pending', shop_controls('', ''))
        both = shop_controls(a,b)
        self.assertIn(f'class="pn-buy" href="{a}"', both)
        self.assertIn(f'class="pn-alt" href="{b}"', both)

    def test_all_phone_sources_are_landscape(self):
        clips = json.loads((ROOT/'hero_rotation_config.json').read_text(encoding='utf-8'))['clips']
        for clip in clips:
            with self.subTest(clip=clip['id']):
                w,h = clip['dimensions']['mobile']
                dw,dh = clip['dimensions']['desktop']
                self.assertGreater(w,h)
                self.assertAlmostEqual(w/h,dw/dh,delta=.02)
                with Image.open(ROOT/'site-assets/assets/hero'/clip['files']['mobilePoster']) as im:
                    self.assertEqual(im.size, tuple(clip['posterDimensions']['mobile']))
                    self.assertAlmostEqual(im.width/im.height,dw/dh,delta=.02)

    def test_scene_index_has_distinct_local_clips(self):
        from hashlib import sha256
        from inspector_notes import CHAPTERS, excerpt
        folder = ROOT/'site-assets/assets/inspector-notes'
        self.assertEqual(len(CHAPTERS), 6)
        keys = ['eyes', 'entrance', *(item[2] for item in CHAPTERS)]
        self.assertEqual(len(set(keys)), len(keys))
        for key in keys:
            file = ROOT/'site-assets'/excerpt(folder, key).lstrip('/')
            self.assertEqual(file.name.split('.')[1], sha256(file.read_bytes()).hexdigest()[:12])
