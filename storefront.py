"""Public catalogue for the existing digital production notes."""
from hashlib import sha256
from typing import NamedTuple
import re
from xml.etree import ElementTree as ET

from inspector_notes import (
    COVER_1, COVER_2, LATPEED_URL, LITTLY_URL, notes_assets, notes_story,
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
    pages: int | None
    line: str
    books: tuple
    price: int
    regular: int
    shops: tuple
    section: str = ''

    @property
    def anchor(self):
        return {'01': 'volume-1', '02': 'volume-2'}.get(self.code, 'product-' + self.code)

    @property
    def url(self):
        return '#' + self.section


SINGLES = (
    Product('intro', '생애 첫 AI 드라마 만들기', '입문편', 68, '대사 네 줄로 완성하는 30초 단편 〈세 번째 종〉',
            ('intro',), 29900, 0, ('https://www.latpeed.com/products/o-ZGI', 'https://litt.ly/dra9oncinema/sale/AWa85hO'), 'first-film'),
    Product('01', TITLE, '제작노트 1탄', 81, '기획부터 영상 생성, 편집과 공개까지',
            ('01',), 39900, 55000, (LATPEED_URL, LITTLY_URL), 'making'),
    Product('02', SECOND, '제작노트 2탄', 90, '실제 장면으로 보는 구도와 시선, 빛',
            ('02',), 39900, 55000, SECOND_SHOPS, 'direction'),
)
BUNDLES = (
    Product('set', '제작노트 ' + SET, '1탄 + 2탄', 171, '〈낙하: 감찰관〉의 제작 과정과 연출을 담은 두 권',
            ('01', '02'), 79800, 110000, SET_SHOPS, 'sets'),
    Product('master', 'AI 드라마 제작 마스터 패키지', '입문편 + 1탄 + 2탄', 239, '세 권을 따로 살 때보다 9,800원 저렴합니다.',
            ('intro', '01', '02'), 99900, 0, ('https://www.latpeed.com/products/GyH1K', 'https://litt.ly/dra9oncinema/sale/qGLgr5Q'), 'sets'),
)
ENGINE_COVER = '/assets/inspector-notes/engine.f11f0c986d46.jpg'
ENGINE = Product('engine', 'DRA9ON 드라마 작업실', 'AI 드라마 제작 스킬 엔진', None,
                 'ChatGPT와 Claude에서 대본을 컷으로 나누고, 인물의 동선과 카메라 위치를 정해 보세요.',
                 (), 49900, 79000, ('https://www.latpeed.com/products/cdE27',
                                    'https://litt.ly/dra9oncinema/sale/D6OrrKB'), 'engine-guide')
PRODUCTS = (ENGINE,) + SINGLES + BUNDLES


def book(number, localized=None):
    image, label, lettering = BOOKS[number]
    if localized:
        label, lettering = localized
    return f'''<span class="ds-book ds-book-{number}" aria-hidden="true">
        <img src="{image}" alt=""><span class="ds-print"><small>{label}</small>{lettering}</span>
    </span>'''


def product(item):
    code, title, edition, pages, line, books, price, regular, shops, section = item
    fmt = f'PDF {len(books)}권' if len(books) > 1 else 'PDF'
    art = ''.join(book(number) for number in books)
    preview = '구성 보기' if len(books) > 1 else '미리보기'
    if code == 'engine':
        art = f'<img src="{ENGINE_COVER}" width="1200" height="1200" alt="">'
        spec = 'PC용 ZIP · 제작 예시 4편'
        preview = '사용법과 구성 보기'
    else:
        spec = f'{fmt} · {pages}쪽'
    anchor = item.anchor
    amount = f'<strong>{price:,}<small>원</small></strong>'
    if regular:
        discount = round((regular - price) * 100 / regular)
        amount = f'<span>{discount}%</span> {amount} <del>{regular:,}원</del>'

    def action(index, text, style):
        shop = ('래피드', '리틀리')[index]
        label = f'{text}<span class="ds-sr"> · {title} · {shop} 새 창</span>'
        return purchase(shops[index], label, style)
    return f'''<article class="ds-item ds-{code}" id="{anchor}" aria-labelledby="ds-{code}">
      <a class="ds-info" href="{item.url}">
        <span class="ds-art">{art}</span>
        <div class="ds-data">
          <p class="ds-spec"><b>{edition}</b> <span>{spec}</span></p>
          <h2 id="ds-{code}">{title}</h2>
          <p class="ds-line">{line}</p>
          <span class="ds-more">{preview} ↓</span>
        </div>
      </a>
      <div class="ds-actions">
        <p class="ds-price">{amount}</p>
        {action(0,'구매하기','ds-buy')}
        {action(1,'리틀리에서 구매','ds-alt')}
      </div>
    </article>'''


def description_sections():
    return f"""<section id="engine-guide" class="ds-sets ds-engine-guide" aria-labelledby="ds-engine-story">
      <p class="pn-kicker">DRA9ON 드라마 작업실 &nbsp; / &nbsp; 수록 예시 〈둘 사이의 우산〉</p>
      <h2 id="ds-engine-story">대답 대신 우산을 기울인다면?</h2>
      <div>
        <article><h3>한 장면을 세 컷으로</h3>
          <p>윤이 우산을 건네며 묻습니다. “안 늦었지?” 다희는 말없이 우산을 두 사람 사이로 기울입니다. 손에서 바로 컷을 끊으면 다희의 대답을 놓칩니다. 두 사람이 함께 보이는 구도에서 시선과 우산이 움직일 때까지 기다려 보세요.</p>
          <p>이 10초짜리 로맨스와 궁중 미스터리, 검술 대결, 초능력 구조극까지 네 편의 대본과 컷 설계, AI에 넣을 요청문을 살펴볼 수 있습니다.</p>
        </article>
        <article><h3>PC에서 압축을 풀고 시작하세요</h3>
          <p>ChatGPT나 Claude에 통합 TXT를 첨부하고 시작하기 HTML에서 첫 문장을 복사해 대본과 함께 보내세요. Claude 등록용 스킬과 Codex·Claude Code용 설치형도 들어 있습니다.</p>
          <p>구매자 1인용입니다. 직접 만든 작품은 판매·납품할 수 있습니다. 엔진 자료의 공유와 재판매는 금지됩니다. 외부 AI 이용료와 생성 비용은 별도이며 완성 영상과 홍보 이미지는 포함되지 않습니다.</p>
        </article>
      </div>
      <a class="ed-return" href="#product-engine">스킬 엔진 가격과 구매처 ↑</a>
    </section>
    <section id="first-film" class="pn-feature ds-first" aria-labelledby="ds-begin">
      <div class="pn-story">
        <p class="pn-kicker">입문편 &nbsp; / &nbsp; 68쪽</p>
        <h2 id="ds-begin">첫 장면은<br>듣는 얼굴로 시작합니다</h2>
        <p>창밖을 보던 영애가 경비병의 목소리를 듣습니다. 눈이 먼저 움직일까요, 고개가 먼저 돌아갈까요?</p>
        <p>인물과 빈 방 사진을 한 장씩 만들고 두 사진을 합쳐, 누군가의 말을 듣는 5초를 연출해 봅니다. 여기에 대사 네 줄과 종소리를 더해 30초 단편 〈세 번째 종〉을 완성합니다.</p>
        <a class="ed-return" href="#product-intro">입문편 가격과 구매처 ↑</a>
      </div>
      <figure><img loading="lazy" src="{COVER_INTRO}" width="1440" height="628" alt="〈낙하 707〉에서 대문을 여는 장면">
        <figcaption>입문편 표지에 담긴 〈낙하 707〉의 한 장면</figcaption>
        <p>여섯 컷의 연기와 목소리를 이어 붙이고 대사에 맞춰 자막을 조정합니다. PDF와 함께 작업 노트(TXT)와 실습 자막(SRT)을 제공합니다.</p>
      </figure>
    </section>
    <section id="sets" class="ds-sets" aria-labelledby="ds-compare">
      <h2 id="ds-compare">세트에 어떤 책이 들어 있나요?</h2>
      <div>
        <article><h3>제작노트 1·2탄 세트</h3><p>〈낙하: 감찰관〉 열 편을 만든 순서와 장면별 연출을 담았습니다. 1탄 81쪽과 2탄 90쪽, 총 171쪽입니다.</p><a class="ed-return" href="#product-set">1·2탄 세트 구매처 ↑</a></article>
        <article><h3>마스터 패키지</h3><p>1·2탄 세트에 68쪽 입문편을 더한 총 239쪽 구성입니다. 세 권 모두 단품과 내용이 같으니 보유한 책을 먼저 확인해 주세요.</p><a class="ed-return" href="#product-master">마스터 패키지 구매처 ↑</a></article>
      </div>
    </section>"""


def build_storefront(out, origin, head, header, footer, base_path=''):
    desc = 'DRA9ON 드라마 작업실 AI 드라마 제작 스킬 엔진과 입문편, 〈낙하: 감찰관〉 제작노트 1탄·2탄, 세트와 마스터 패키지를 만나보세요.'
    schema = {'@context':'https://schema.org', '@type':'CollectionPage',
              'name':'DRA9ON CINEMA 스토어', 'url':origin+ROUTE, 'description':desc,
              'inLanguage':'ko', 'mainEntity':{'@type':'ItemList', 'itemListElement':[
                  {'@type':'ListItem', 'position':i, 'name':item.title,
                   'url':origin+ROUTE+'#ds-'+item.code}
                  for i, item in enumerate(PRODUCTS, 1)]}}
    start = head('스토어 | AI 드라마 제작 스킬 엔진과 제작노트 | DRA9ON CINEMA', desc, ROUTE, schema,
                 share_image=(ENGINE_COVER, 'DRA9ON 드라마 작업실 | AI 드라마 제작 스킬 엔진'))
    version = sha256((out/'storefront.css').read_bytes()).hexdigest()[:12]
    start = start.replace('content="video.episode"', 'content="website"').replace(
        '</head>', notes_assets(out) + f'<link rel="stylesheet" href="/storefront.css?v={version}"></head>')
    doc = start + f'''<body class="pn d9-store">{header()}
    <main id="main">
      <div id="overview">
      <div class="ds-heading">
        <h1>스토어</h1>
        <p>대본을 장면으로 옮기는 스킬 엔진과 <span>세 권의 AI 드라마 제작노트</span></p>
      </div>
      {product(ENGINE)}
      <section class="ds-grid" aria-label="AI 드라마 제작노트">
        {''.join(product(item) for item in SINGLES)}
      </section>
      <section class="ds-bundles" aria-labelledby="ds-bundle-heading">
        <h2 id="ds-bundle-heading">세트로 구매하기</h2>
        <p>이미 1·2탄 세트가 있다면 <a href="#ds-intro">입문편</a>만 구매하세요.</p>
        <div class="ds-grid">{''.join(product(item) for item in BUNDLES)}</div>
      </section>
      <p class="ds-guide">스킬 엔진은 별도 판매하는 PC용 ZIP입니다. 제작노트 세트와 마스터 패키지에는 포함되지 않습니다. <span>제작노트는 한국어 PC용 PDF입니다.</span></p>
      </div>
      {description_sections()}
      {notes_story(out)}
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
