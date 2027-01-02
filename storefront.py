"""Public catalogue for the existing digital production notes."""
from hashlib import sha256
import re
from xml.etree import ElementTree as ET

from inspector_notes import (
    COVER_1, COVER_2, LATPEED_URL, LITTLY_URL, ROUTE as DETAIL,
    SECOND, SECOND_SHOPS, SET, SET_SHOPS, TITLE, purchase,
)

ROUTE = '/store/'
PRODUCTS = (
    ('01', TITLE, '81쪽', '기획부터 영상 생성, 편집과 공개까지', 'making', (LATPEED_URL, LITTLY_URL)),
    ('02', SECOND, '90쪽', '실제 장면으로 보는 구도와 시선, 빛', 'direction', SECOND_SHOPS),
    ('set', '제작노트 ' + SET, '171쪽', '두 권을 따로 살 때와 같은 가격입니다.', 'overview', SET_SHOPS),
)


def book(number):
    image, lettering = (COVER_1, 'AI 드라마 제작의<br>모든 과정') if number == '01' else (COVER_2, SECOND)
    return f'''<span class="ds-book ds-book-{number}" aria-hidden="true">
        <img src="{image}" alt=""><span class="ds-print"><small>VOL. {number}</small>{lettering}</span>
    </span>'''


def product(code, title, pages, line, section, shops):
    pair = code == 'set'
    copies = 2 if pair else 1
    price, original = 39900 * copies, 55000 * copies
    discount = round((original - price) * 100 / original)
    edition = '세트' if pair else '제작노트 ' + code[-1] + '탄'
    fmt = 'PDF 2권 · ZIP' if pair else 'PDF'
    art = book('01') + book('02') if pair else book(code)
    preview = '구성 보기' if pair else '미리보기'
    def action(index, text, style):
        shop = ('랫피드', '리틀리')[index]
        label = f'{text}<span class="ds-sr"> · {title} · {shop} 새 창</span>'
        return purchase(shops[index], label, style)
    return f'''<article class="ds-item ds-{code}" aria-labelledby="ds-{code}">
      <a class="ds-info" href="{DETAIL}#{section}">
        <span class="ds-art">{art}</span>
        <div class="ds-data">
          <p class="ds-spec"><b>{edition}</b> <span>{fmt} · {pages}</span></p>
          <h2 id="ds-{code}">{title}</h2>
          <p class="ds-line">{line}</p>
          <span class="ds-more">{preview} <span aria-hidden="true">→</span></span>
        </div>
      </a>
      <div class="ds-actions">
        <p class="ds-price"><span>{discount}%</span> <strong>{price:,}<small>원</small></strong> <del>{original:,}원</del></p>
        {action(0,'구매하기','ds-buy')}
        {action(1,'리틀리에서 구매','ds-alt')}
      </div>
    </article>'''


def build_storefront(out, origin, head, header, footer, base_path=''):
    desc = '〈낙하: 감찰관〉 1부의 제작 과정과 연출을 담은 AI 드라마 제작노트 1탄, 2탄과 세트입니다.'
    schema = {'@context':'https://schema.org', '@type':'CollectionPage',
              'name':'DRA9ON CINEMA 스토어', 'url':origin+ROUTE, 'description':desc,
              'inLanguage':'ko', 'mainEntity':{'@type':'ItemList', 'itemListElement':[
                  {'@type':'ListItem', 'position':i, 'name':item[1], 'url':origin+DETAIL+'#'+item[4]}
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
        <p>〈낙하: 감찰관〉 1부를 만든 과정을 <span>두 권의 제작노트에 담았습니다.</span></p>
      </div>
      <section class="ds-grid" aria-label="AI 드라마 제작노트">
        {''.join(product(*item) for item in PRODUCTS)}
      </section>
      <p class="ds-guide">모든 제작노트는 한국어로 된 PC용 PDF입니다. <span>구매하기를 누르면 랫피드 상품 페이지로 이동합니다.</span></p>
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
