"""Public catalogue for the existing digital production notes."""
from hashlib import sha256
from typing import NamedTuple
import re
from xml.etree import ElementTree as ET

from inspector_notes import (
    COVER_1, COVER_2, LATPEED_URL, LITTLY_URL, ROUTE as DETAIL,
    SECOND, SECOND_SHOPS, SET, SET_SHOPS, TITLE, purchase,
)

ROUTE = '/store/'
COVER_INTRO = '/assets/inspector-notes/intro.8893fcb3b2c0.jpg'
BOOKS = {
    'intro': (COVER_INTRO, '입문편', '생애 첫 AI<br>드라마 만들기'),
    '01': (COVER_1, 'VOL. 01', 'AI 드라마 제작의<br>모든 과정'),
    '02': (COVER_2, 'VOL. 02', SECOND),
}


class Product(NamedTuple):
    code: str
    title: str
    label: str
    pages: int
    line: str
    books: tuple
    price: int
    regular: int
    shops: tuple
    section: str = ''

    @property
    def url(self):
        return DETAIL + '#' + self.section if self.section else self.shops[0]


SINGLES = (
    Product('intro', '생애 첫 AI 드라마 만들기', '입문편', 68, '대사 네 줄로 완성하는 30초 단편 〈세 번째 종〉',
            ('intro',), 29900, 0, ('https://www.latpeed.com/products/o-ZGI', 'https://litt.ly/dra9oncinema/sale/AWa85hO')),
    Product('01', TITLE, '제작노트 1탄', 81, '기획부터 영상 생성, 편집과 공개까지',
            ('01',), 39900, 55000, (LATPEED_URL, LITTLY_URL), 'making'),
    Product('02', SECOND, '제작노트 2탄', 90, '실제 장면으로 보는 구도와 시선, 빛',
            ('02',), 39900, 55000, SECOND_SHOPS, 'direction'),
)
BUNDLES = (
    Product('set', '제작노트 ' + SET, '1탄 + 2탄', 171, '〈낙하: 감찰관〉의 제작 과정과 연출을 담은 두 권',
            ('01', '02'), 79800, 110000, SET_SHOPS, 'overview'),
    Product('master', 'AI 드라마 제작 마스터 패키지', '입문편 + 1탄 + 2탄', 239, '세 권을 따로 살 때보다 9,800원 저렴합니다.',
            ('intro', '01', '02'), 99900, 0, ('https://www.latpeed.com/products/GyH1K', 'https://litt.ly/dra9oncinema/sale/qGLgr5Q')),
)
PRODUCTS = SINGLES + BUNDLES


def book(number):
    image, label, lettering = BOOKS[number]
    return f'''<span class="ds-book ds-book-{number}" aria-hidden="true">
        <img src="{image}" alt=""><span class="ds-print"><small>{label}</small>{lettering}</span>
    </span>'''


def product(item):
    code, title, edition, pages, line, books, price, regular, shops, section = item
    fmt = f'PDF {len(books)}권' if len(books) > 1 else 'PDF'
    art = ''.join(book(number) for number in books)
    preview = '구성 보기' if section == 'overview' else '미리보기'
    extra = ''
    if not section:
        preview = '상품 상세 보기 ↗<span class="ds-sr"> 래피드 새 창</span>'
        extra = ' target="_blank" rel="noopener noreferrer"'
    amount = f'<strong>{price:,}<small>원</small></strong>'
    if regular:
        discount = round((regular - price) * 100 / regular)
        amount = f'<span>{discount}%</span> {amount} <del>{regular:,}원</del>'

    def action(index, text, style):
        shop = ('래피드', '리틀리')[index]
        label = f'{text}<span class="ds-sr"> · {title} · {shop} 새 창</span>'
        return purchase(shops[index], label, style)
    return f'''<article class="ds-item ds-{code}" aria-labelledby="ds-{code}">
      <a class="ds-info" href="{item.url}"{extra}>
        <span class="ds-art">{art}</span>
        <div class="ds-data">
          <p class="ds-spec"><b>{edition}</b> <span>{fmt} · {pages}쪽</span></p>
          <h2 id="ds-{code}">{title}</h2>
          <p class="ds-line">{line}</p>
          <span class="ds-more">{preview}{' →' if section else ''}</span>
        </div>
      </a>
      <div class="ds-actions">
        <p class="ds-price">{amount}</p>
        {action(0,'구매하기','ds-buy')}
        {action(1,'리틀리에서 구매','ds-alt')}
      </div>
    </article>'''


def build_storefront(out, origin, head, header, footer, base_path=''):
    desc = '생애 첫 AI 드라마 만들기 입문편과 〈낙하: 감찰관〉 제작노트 1탄·2탄, 두 권 세트와 세 권 마스터 패키지를 만나보세요.'
    schema = {'@context':'https://schema.org', '@type':'CollectionPage',
              'name':'DRA9ON CINEMA 스토어', 'url':origin+ROUTE, 'description':desc,
              'inLanguage':'ko', 'mainEntity':{'@type':'ItemList', 'itemListElement':[
                  {'@type':'ListItem', 'position':i, 'name':item.title,
                   'url':origin+item.url if item.section else item.url}
                  for i, item in enumerate(PRODUCTS, 1)]}}
    start = head('스토어 | AI 드라마 제작노트 | DRA9ON CINEMA', desc, ROUTE, schema,
                 share_image=(COVER_2, '낙하 감찰관 제작노트 연출의 기술'))
    version = sha256((out/'storefront.css').read_bytes()).hexdigest()[:12]
    start = start.replace('content="video.episode"', 'content="website"').replace(
        '</head>', f'<link rel="stylesheet" href="/storefront.css?v={version}"></head>')
    doc = start + f'''<body class="d9-store">{header()}
    <main id="main">
      <div class="ds-heading">
        <h1>스토어</h1>
        <p>첫 30초 단편부터 〈낙하: 감찰관〉까지, <span>세 권의 AI 드라마 제작노트</span></p>
      </div>
      <section class="ds-grid" aria-label="AI 드라마 제작노트">
        {''.join(product(item) for item in SINGLES)}
      </section>
      <section class="ds-bundles" aria-labelledby="ds-bundle-heading">
        <h2 id="ds-bundle-heading">세트로 구매하기</h2>
        <p>이미 1·2탄 세트가 있다면 <a href="#ds-intro">입문편</a>만 구매하세요.</p>
        <div class="ds-grid">{''.join(product(item) for item in BUNDLES)}</div>
      </section>
      <p class="ds-guide">모든 제작노트는 한국어로 된 PC용 PDF입니다. <span>구매하기를 누르면 래피드 상품 페이지로 이동합니다.</span></p>
    </main>{footer()}</body></html>'''
    if base_path:
        doc = re.sub(r'(href|src|poster)="/(?!/)',lambda m:m[1]+'="'+base_path+'/',doc)
    folder = out / ROUTE.strip('/')
    folder.mkdir(exist_ok=True)
    (folder/'index.html').write_text(doc, encoding='utf-8')
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    tree = ET.parse(out/'sitemap.xml')
    ET.SubElement(ET.SubElement(tree.getroot(),ns+'url'),ns+'loc').text = origin+ROUTE
    tree.write(out/'sitemap.xml', encoding='utf-8', xml_declaration=True)
