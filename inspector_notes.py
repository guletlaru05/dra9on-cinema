"""Production journal storefront and episode previews."""
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import json
import re

ROUTE = '/fall-inspector/production-notes/'
TITLE_LINES = ('AI 드라마 제작의', '모든 과정')
TITLE = ' '.join(TITLE_LINES)
SUBTITLE = '〈낙하: 감찰관〉 10부작 실전 제작노트'
STORE = 'AI 드라마 제작노트'
SECOND = '연출의 기술'
SET = '1·2탄 세트'
SECOND_SHOPS = ('https://www.latpeed.com/products/IfSbf', 'https://litt.ly/dra9oncinema/sale/pipIMe8')
SET_SHOPS = ('https://www.latpeed.com/products/63PY7', 'https://litt.ly/dra9oncinema/sale/IZUMlji')
IMAGES = '/assets/inspector-notes/'
COVER_2 = IMAGES + 'v2-direction.4a0dbe935ea3.jpg'
COVER_1 = IMAGES + 'cover.c3289e12ef47.jpg'
PREVIEWS = (
    ('트럭 안의 두 사람', '색보정으로도 어색함이 남았던 2화의 정면 구도', 'v2-truck.e6a54a98b0f0.jpg'),
    ('빛과 그림자', '인물과 배경이 같은 공간에 있는지 확인하는 법', 'v2-light.43450fd763b2.jpg'),
    ('프롬프트 한 줄씩 읽기', '장면을 지시하는 문장마다 어떤 역할을 맡겼는지 살펴봅니다.', 'v2-prompt.38fc0ac3a7d9.jpg'),
    ('2탄 목차', '지금 작업 중인 장면에 필요한 부분을 찾아보세요.', 'v2-contents.3f6c27b33a3a.jpg'),
)


def inject_journal_offer(out, base_path):
    """Home-only carousel. Prices, book covers and destinations come from the store."""
    from storefront import ENGINE_COVER, PRODUCTS, ROUTE as store_route, book

    products = sorted(PRODUCTS, key=lambda item: (item.code != 'engine', item.code != '02'))
    engine_format = {'': 'PC용 ZIP · 제작 예시 4편', 'en/': 'Korean ZIP for PC · 4 examples',
                     'ja/': 'PC用ZIP・韓国語版・制作例4本', 'es/': 'ZIP en coreano para PC · 4 ejemplos'}
    labels = {
        '': ('이전 상품', '다음 상품', '스토어에서 보기', '오늘 하루 보지 않기', '닫기',
             '원', 'PC용 PDF · {}쪽', {
                'engine': ('DRA9ON', '드라마 작업실', 'AI 드라마 제작 스킬 엔진'),
                '02': ('AI 드라마 제작노트 2', SECOND, '대본 한 줄을 어떤 장면으로 옮길까?'),
                'intro': ('생애 첫 AI', '드라마 만들기', '대사 네 줄로 만드는 30초 단편 〈세 번째 종〉'),
                '01': ('AI 드라마 제작의', '모든 과정', '기획부터 영상 생성, 편집과 공개까지'),
                'set': ('제작노트', '1·2탄 세트', '〈낙하: 감찰관〉의 제작 과정과 연출을 두 권에'),
                'master': ('AI 드라마 제작', '마스터 패키지', '입문편과 제작노트 1·2탄을 한 번에'),
             }),
        'en/': ('Previous product', 'Next product', 'View in store', 'Hide for today', 'Close',
                ' KRW', 'Korean PDF for PC · {} pages', {
                'engine': ('DRA9ON', 'Drama Studio', 'AI toolkit for planning your shots'),
                '02': ('Directing an', 'AI Drama', 'From one line of script to a sequence of shots'),
                'intro': ('Your First', 'AI Drama', 'Turn four lines of dialogue into a 30-second film'),
                '01': ('Making an', 'AI Drama', 'From the first idea to editing and release'),
                'set': ('Production Notes', 'Vol. 1 + 2', 'How we made and directed The Inspector'),
                'master': ('AI Drama', 'Master Bundle', 'The starter guide and both volumes of production notes'),
             }),
        'ja/': ('前の商品', '次の商品', 'ストアで見る', '今日は表示しない', '閉じる',
                'ウォン', 'PC用PDF・韓国語版・全{}ページ', {
                'engine': ('DRA9ON', 'ドラマ工房', 'AIドラマ制作スキルエンジン'),
                '02': ('AIドラマ制作ノート 2', '演出の技術', '脚本の一行を、どんなカットで描くか。'),
                'intro': ('初めての', 'AIドラマ制作', '4行のセリフで30秒の短編を作る'),
                '01': ('AIドラマ制作の', 'すべて', '企画から映像生成、編集、公開まで'),
                'set': ('制作ノート', '全2巻セット', '『監察官』の制作過程と演出を2冊に収録'),
                'master': ('AIドラマ制作', 'マスターセット', '入門編と制作ノート全2巻をまとめて'),
             }),
        'es/': ('Producto anterior', 'Producto siguiente', 'Ver en la tienda', 'No mostrar hoy', 'Cerrar',
                ' KRW', 'PDF en coreano para PC · {} páginas', {
                'engine': ('DRA9ON', 'Estudio de drama', 'Del guion a los planos con IA'),
                '02': ('Cómo dirigir', 'un drama con IA', 'De una línea de guion a una secuencia de planos'),
                'intro': ('Tu primer', 'drama con IA', 'Crea un corto de 30 segundos con cuatro líneas de diálogo'),
                '01': ('Cómo crear', 'un drama con IA', 'De la primera idea al montaje y al estreno'),
                'set': ('Notas de rodaje', 'Tomos 1 y 2', 'La producción y la dirección de La inspectora'),
                'master': ('Colección', 'completa', 'La guía de iniciación y los dos tomos de producción'),
             }),
    }
    def asset(ext):
        name = f'journal-offer.{ext}'
        digest = sha256((out / name).read_bytes()).hexdigest()[:12]
        return f'{base_path}/{name}?v={digest}'
    head = f'<link rel="stylesheet" href="{asset("css")}"><script defer src="{asset("js")}"></script>'
    tags = {'engine':'SKILL ENGINE', '02':'VOL. 02', '01':'VOL. 01', 'intro':'INTRO', 'set':'VOL. 01 + 02', 'master':'MASTER'}
    for folder, (prev, nxt, action, hide, close, currency, info, copy) in labels.items():
        page = out / folder / 'index.html'
        slides = []
        for i, item in enumerate(products):
            title, line, sub = map(escape, copy[item.code])
            price = f'<strong>{item.price:,}{currency}</strong>'
            if item.regular:
                pct = round((item.regular - item.price) * 100 / item.regular)
                price = f'<s>{item.regular:,}{currency}</s> {price} <b>{pct}% OFF</b>'
            if item.code == 'engine':
                art = f'<div class="jo-books" aria-hidden="true"><img src="{base_path}{ENGINE_COVER}" alt=""></div>'
            elif item.code == '02':
                art = '<div class="jo-art" aria-hidden="true"></div>'
            else:
                def cover(code):
                    if not folder:
                        return book(code)
                    top, bottom, _ = copy[code]
                    return book(code, (tags[code], escape(top) + '<br>' + escape(bottom)))
                books = ''.join(cover(code) for code in item.books)
                books = books.replace('<img src="/', f'<img loading="lazy" src="{base_path}/')
                art = f'<div class="jo-books" aria-hidden="true">{books}</div>'
            state = ' inert aria-hidden="true"' if i else ''
            slides.append(f"""
  <div class="jo-slide jo-{item.code}"{state}>
    {art}
    <div class="jo-body">
      <p class="jo-tag">DRA9ON STORE <span>·</span> {tags[item.code]}</p>
      <h2 class="jo-title">{title}<br>{line}</h2>
      <p class="jo-sub">{sub}</p>
      <p class="jo-info">{engine_format[folder] if item.code == 'engine' else info.format(item.pages)}</p>
      <div class="jo-price">{price}</div>
      <a class="jo-link" href="{base_path}{store_route}#{item.anchor}">{action} <span aria-hidden="true">→</span></a>
    </div>
  </div>""")
        popup = f"""
<dialog id="journal-offer" aria-label="DRA9ON STORE">
  <button type="button" class="jo-x" aria-label="{close}" autofocus>×</button>
  <div class="jo-deck" aria-live="polite" aria-atomic="true">{''.join(slides)}</div>
  <div class="jo-nav">
    <button type="button" class="jo-prev" aria-label="{prev}"></button>
    <span class="jo-count"><span>01</span> / {len(products):02d}</span>
    <button type="button" class="jo-next" aria-label="{nxt}"></button>
  </div>
  <div class="jo-footer"><button type="button" class="jo-hide">{hide}</button><button type="button" class="jo-close">{close}</button></div>
</dialog>"""
        html = page.read_text(encoding='utf-8')
        page.write_text(html.replace('</head>', head + '</head>', 1).replace('</body>', popup + '</body>', 1), encoding='utf-8')


# Supply the two HTTPS storefront URLs independently when available.
LATPEED_URL = 'https://www.latpeed.com/products/fBLaq'
LITTLY_URL = 'https://litt.ly/dra9oncinema/sale/52cmVDr'
CHAPTERS = (
    ('만들게 된 이야기', '03–06', 'badge', 1, '조선을 떠난 민서아는 어디로 갔을까?', '〈낙하 707〉을 마친 뒤, 민서아가 눈을 뜰 다음 세계를 골랐습니다. 장르를 좁혀 간 과정과 전작의 제작비가 이번 선택에 미친 영향을 담았습니다.'),
    ('기획', '12–19', 'hall', 2, '누가 권력을 쥐었는지, 대사 없이 보여주려면?', '민서아가 들어서자 사람들이 길을 내줍니다. 계급이 일상을 지배하는 세계를 인물의 행동과 말투로 설계한 과정을 살펴봅니다.'),
    ('제작 순서', '11', 'light', 8, '한 줄의 장면이 한 컷의 영상이 되기까지', '시나리오에서 인물과 공간을 정하고, 장면 이미지를 만든 뒤 영상과 소리를 맞춥니다. 한 화를 완성하는 작업 순서를 한눈에 볼 수 있습니다.'),
    ('프롬프트 뼈대', '46–59', 'corridor', 3, '두 사람의 자리가 뒤바뀌지 않도록', '복도에 마주 선 두 사람의 위치, 창으로 들어오는 빛, 카메라가 움직일 방향. 컷이 달라져도 유지할 조건을 프롬프트에 어떻게 적는지 보여줍니다.'),
    ('바꾼 결정', '76–78', 'school', 3, '한옥이던 학교를 유럽풍으로 바꾼 이유', '윗계급 아이들이 다니는 학교는 멀리서도 달라 보여야 했습니다. 처음 구상한 공간과 실제로 선택한 공간, 그 사이의 고민을 기록했습니다.'),
    ('체크리스트', '79', 'vault', 10, '마지막 컷을 고르고도 확인할 것들', '앞뒤 컷의 얼굴과 의상, 밝기 차이, 대사와 음악의 균형까지. 생성 전과 후, 최종 보정 단계에서 놓치기 쉬운 항목을 나눠 정리했습니다.'),
)
# Original schematics for the public preview, without embedding paid PDF pages.
STAGING = (
    ('첫 구도', '추방식이 아침 조회처럼 보였습니다.', '주민들은 줄을 맞춰 서 있고, 뒤에 있는 문은 닫혀 있었습니다. 이 장면만 보고 누군가 쫓겨난다는 걸 알 수 있을까요?'),
    ('첫 수정', '문을 열어도 길이 보이지 않았습니다.', '관리들은 그대로 세워 두고 주민들은 무릎을 꿇게 했습니다. 두 집단의 차이는 분명해졌지만, 문 앞에 모인 사람들이 여전히 나갈 길을 가렸습니다.'),
    ('최종 구도', '사람들을 옮기자 빛이 길을 만들었습니다.', '주민들이 모이는 범위를 문 왼쪽으로 좁히고 앞쪽을 비웠습니다. 문턱부터 화면 앞으로 길게 떨어진 빛이 곧 누군가 지나갈 자리를 보여 줍니다.'),
)
READING = (
    ('11–19', '기획', '누가 누구에게 고개를 숙일까?', '계급을 설명하는 대사를 쓰기 전에, 민서아가 방에 들어오면 누가 일어서고 누가 그대로 앉아 있을지 정합니다. 세계의 규칙이 말투와 행동으로 이어지는 과정입니다.'),
    ('20–29', '대본', '직접 읽어 보니 어디서 숨이 찰까?', '초안을 소리 내어 연기해 보고 입에 걸리는 문장을 고칩니다. 비서가 긴 보고를 하는 동안 서류 한 장을 내민다면, 어디까지 말로 설명해야 할까요?'),
    ('30–45', '인물과 공간', '옷을 바꿨는데 얼굴까지 달라졌다면?', '34쪽에서 머리와 옷을 손본 전후를 나란히 살펴봅니다. 이어서 인물의 위치를 위에서 내려다본 배치도와 실제 카메라에 담길 구도를 비교합니다.'),
    ('46–62', '연기와 카메라', '같은 대사도 다르게 들리는 이유는?', '민서아의 한 줄을 두 가지 톤으로 읽은 예시를 통해 목소리 기준을 고르는 법을 봅니다. Seedance 프롬프트에서 인물의 연기와 카메라 움직임을 어떻게 구분해 적는지도 다룹니다.'),
    ('63–72', '장면 연결과 보정', '다음 컷에서 동작이 튄다면?', '앞 영상의 마지막 프레임을 다음 장면의 출발점으로 쓰는 과정을 따라갑니다. 한 단어를 바꿨다가 발음이 더 어색해진 사례와 최종 컷을 골라 해상도를 높이는 순서도 담았습니다.'),
    ('73–79', '편집과 공개', '공개하기 직전, 무엇을 다시 볼까?', '급수 트럭 앞 대화를 편집한 뒤, 초반에 심어 둔 복선이 어떻게 돌아오는지 짚어 봅니다. 마지막에는 얼굴과 의상, 화면 밝기, 대사와 음악의 균형을 체크리스트로 점검합니다.'),
)


def staging_preview():
    choices, descriptions = [], []
    for i, (label, title, detail) in enumerate(STAGING):
        choices.append(f'<button type="button" aria-pressed="{str(i == 0).lower()}" aria-controls="pn-blocking">{label}</button>')
        descriptions.append(f'<div {"" if i == 0 else "hidden"}><h3>{title}</h3><p>{detail}</p></div>')
    crowd = ''.join(f'<use href="#pn-person" x="{x}" y="{y}"/>' for y in (0, 38, 76) for x in range(0, 288, 36))
    return f"""
    <div class="pn-board">
      <div class="pn-board-top"><span>EP. 01 &nbsp; / &nbsp; 추방식</span><span>장면 배치도</span></div>
      <svg class="pn-plan" viewBox="0 0 640 292" aria-hidden="true">
        <defs>
          <pattern id="pn-grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#ffffff12"/></pattern>
          <linearGradient id="pn-light" x2="0" y2="1"><stop stop-color="#ffe8b2"/><stop offset="1" stop-color="#ffe7af" stop-opacity=".08"/></linearGradient>
          <g id="pn-person"><ellipse rx="13" ry="6" fill="#a99f91"/><circle r="7" fill="#e4d9c8" stroke="#34302c" stroke-width="2"/></g>
        </defs>
        <path fill="url(#pn-grid)" d="M0 0h640v292H0z"/>
        <path stroke="#988f83" stroke-width="7" d="M0 50H254M386 50H640"/>
        <path class="pn-light" fill="url(#pn-light)" d="M254 48H386L475 290H165Z"/>
        <g stroke="#ffda93" stroke-width="5"><path class="pn-door-l" d="M254 50h65"/><path class="pn-door-r" d="M386 50h-65"/></g>
        <text x="320" y="30" text-anchor="middle" fill="#ffda93">문</text>
        <g class="pn-crowd">{crowd}<text x="126" y="121" text-anchor="middle" fill="#e4d9c8">주민</text></g>
        <g fill="#f17f83" transform="translate(548 99)"><rect width="18" height="18"/><rect y="38" width="18" height="18"/><rect y="76" width="18" height="18"/><text x="9" y="130" text-anchor="middle">관리</text></g>
      </svg>
      <div class="pn-choices" role="group" aria-label="추방식 구도 비교">{''.join(choices)}</div>
    </div>
    <div class="pn-story"><p class="pn-kicker" lang="en">STAGING &nbsp; / &nbsp; P. 44–45</p>
      <h2 id="pn-staging-title">추방식 장면을<br>두 번 고친 이유</h2>
      <div id="pn-blocking" aria-live="polite" aria-atomic="true">{''.join(descriptions)}</div>
    </div>"""


def reading_guide():
    return ''.join(f"""<details><summary><span>p. {pages}</span><strong>{topic}</strong><b>{question}</b></summary>
        <p>{text}</p></details>""" for pages, topic, question, text in READING)


# Silent excerpts from the owner's final cuts. No source videos or book pages are published.
def excerpt(folder, key):
    clip, = folder.glob(key+'.*.mp4')
    return '/assets/inspector-notes/'+clip.name

PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 3l14 9-14 9z"/></svg>'
NEXT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg>'

def purchase(url, label, style):
    arrow = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 19 19 5M5 5h14v14"/></svg>'
    if not url:
        return f'<button class="{style}" type="button" disabled aria-describedby="pn-pending">{label}{arrow}</button>'
    parts = urlsplit(url)
    if parts.scheme != 'https' or not parts.hostname or parts.username or parts.password:
        raise ValueError('Expected an HTTPS storefront URL')
    return f'<a class="{style}" href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{label}{arrow}</a>'


def shop_controls(latpeed, littly):
    primary = latpeed or littly
    controls = [
        purchase(primary, '구매하기', 'pn-buy'),
        f'<a href="#chapters" class="pn-sample">{PLAY}장면 미리보기</a>',
    ]
    if not primary:
        controls.append('<small id="pn-pending">구매 링크 준비 중</small>')
    elif latpeed and littly and latpeed != littly:
        controls.append(purchase(littly, '리틀리에서도 구매할 수 있어요', 'pn-alt'))
    return '\n'.join(controls)


def checkout(name, shops, bundle=False):
    amount, regular = ('79,800', '110,000') if bundle else ('39,900', '55,000')
    return f'''<div class="ed-checkout">
      <div class="ed-price"><strong>{amount}<small>원</small></strong><del>{regular}원</del></div>
      <div class="ed-shops" role="group" aria-label="{name} 구매처">
        {purchase(shops[0], '래피드 구매', 'ed-primary')}
        {purchase(shops[1], '리틀리 구매', 'ed-secondary')}
      </div>
    </div>'''


def editions():
    return f'''
  <div class="ed-store" id="overview">
    <section class="ed-set" aria-labelledby="pn-title">
      <div>
        <p class="ed-tag" lang="en">DRA9ON STORE <i></i> VOL. 01 + 02</p>
        <h1 id="pn-title">{STORE} <em>{SET}</em></h1>
        <p class="ed-meta">한국어 PC용 PDF 2권 <span>·</span> 총 171쪽 <span>·</span> ZIP 1개</p>
        <p class="ed-note">두 권을 각각 살 때와 같은 가격입니다. 이미 한 권이 있다면 나머지 한 권만 구매하세요.</p>
      </div>
      {checkout(SET, SET_SHOPS, True)}
    </section>
    <div class="ed-pair">
      <article id="volume-2" aria-labelledby="ed-two">
        <a class="ed-cover" href="#direction"><img src="{COVER_2}" width="1600" height="900" alt="연출의 기술 2탄 본문 미리보기"></a>
        <div class="ed-line"><p class="ed-tag">VOL. 02 <i></i> 90쪽</p><a href="#direction">본문 미리보기 ↓</a></div>
        <h2 id="ed-two">{SECOND}</h2>
        <p class="ed-story">대본 한 줄을 어디서 끊고, 누구의 얼굴을 보여 줄까요? 1화부터 10화까지 실제 장면을 보며 구도와 시선, 빛과 그림자를 짚습니다.</p>
        <p class="ed-extra">프롬프트 예시 10편의 문장별 해설과 작성용 빈 양식 포함</p>
        {checkout('2탄 '+SECOND, SECOND_SHOPS)}
      </article>
      <article id="volume-1" aria-labelledby="ed-one">
        <a class="ed-cover" href="#making"><img src="{COVER_1}" width="1920" height="1080" alt="AI 드라마 제작의 모든 과정 1탄 장면 미리보기"></a>
        <div class="ed-line"><p class="ed-tag">VOL. 01 <i></i> 81쪽</p><a href="#making">장면 미리보기 ↓</a></div>
        <h2 id="ed-one">{TITLE}</h2>
        <p class="ed-story">‘추방식’이라고 썼는데 아침 조회처럼 보였습니다. 기획과 대본부터 인물 설정, 영상 생성, 목소리, 편집과 공개까지 열 편을 만들며 고친 과정을 따라갑니다.</p>
        <p class="ed-extra">480p 기준 제작비와 공개 전 체크리스트 수록</p>
        {checkout('1탄 '+TITLE, (LATPEED_URL, LITTLY_URL))}
      </article>
    </div>
  </div>'''


def direction_preview():
    pages = ''.join(f'''<details name="direction-pages" {'open' if n == 1 else ''}>
      <summary><span>0{n}</span>{title}</summary>
      <p>{detail}</p>
      <a href="{IMAGES}{filename}" target="_blank" rel="noopener">
        <img src="{IMAGES}{filename}" width="1600" height="900" loading="lazy" alt="2탄 미리보기 · {title}">
        <span>크게 보기 ↗</span>
      </a></details>''' for n, (title, detail, filename) in enumerate(PREVIEWS, 1))
    return f'''<section class="pn-feature ed-inside" id="direction" aria-labelledby="ed-scene">
      <div class="pn-story">
        <p class="pn-kicker">VOL. 02 &nbsp; / &nbsp; 연출의 기술</p>
        <h2 id="ed-scene">두 사람이 다 보이는데<br>왜 대화처럼 안 보일까?</h2>
        <p>2화에서 민서아와 윤가혁이 트럭 안에서 대화합니다. 앞유리 너머로 두 사람을 정면에서 잡은 이 컷은 색보정과 후보정을 거쳐도 AI로 만든 티가 남아서 마음에 들지 않았습니다.</p>
        <p>다시 찍는다면 어디에 카메라를 둘까요? 한 사람이 말을 마칠 때 상대가 어디를 보는지, 그 작은 반응이 관객에게 보이는지부터 살펴봅니다.</p>
        <a class="ed-return" href="#volume-2">2탄 가격과 구매처 ↑</a>
      </div>
      <div class="ed-pages pn-part">{pages}</div>
    </section>'''


NOTES_POSTER = '/assets/hero/inspector-ep1-poster.463f8bb2cd2e.jpg'


def notes_assets(out):
    version = sha256((out/'inspector-notes.css').read_bytes() + (out/'inspector-notes.js').read_bytes()).hexdigest()[:12]
    return f'<link rel="stylesheet" href="/inspector-notes.css?v={version}"><script src="/inspector-notes.js?v={version}" defer></script>'


def notes_story(out):
    data = json.loads(Path(__file__).with_name('hero_rotation_config.json').read_text(encoding='utf-8'))
    clip = next(c for c in data['clips'] if c['id'] == 'inspector-ep1' and c['approved'])
    files = clip['files']
    w, h = clip['dimensions']['desktop']
    # Keep the headline legible when autoplay is off.
    poster = NOTES_POSTER
    art = '/assets/portfolio/Tn-UP6zV7ZI.jpg'
    assets = out/'assets/inspector-notes'
    trailer = [(excerpt(assets,'eyes'),8),('/assets/hero/'+files['mp4'],1),(excerpt(assets,'entrance'),2)]
    shots = ''.join(f'<button type="button" data-src="{src}" data-episode="{episode:02}" aria-label="{episode}화 장면 보기" aria-pressed="{str(i==0).lower()}"><i></i></button>' for i,(src,episode) in enumerate(trailer))
    tabs, panels = [], []
    for i,(name,pages,key,ep,question,answer) in enumerate(CHAPTERS,1):
        tabs.append(f'''<button type="button" id="pn-tab-{i}" role="tab" aria-selected="{str(i==1).lower()}" aria-controls="pn-panel-{i}" tabindex="{0 if i==1 else -1}" data-src="{excerpt(assets,key)}" data-episode="{ep:02}"><span>{i:02}</span>{name}{PLAY}</button>''')
        panels.append(f'''<div role="tabpanel" id="pn-panel-{i}" aria-labelledby="pn-tab-{i}" tabindex="0" {'' if i==1 else 'hidden'}><small>PART 01 &nbsp; / &nbsp; p. {pages}</small><h3>{question}</h3><p>{answer}</p></div>''')
    return f'''  <nav class="pn-jump" aria-label="제작노트 둘러보기"><a href="#direction">2탄 본문</a><a href="#making">1탄 장면</a><a href="#chapters">영상 목차</a><a href="#guide">구매 안내</a><a href="#overview">가격 ↑</a></nav>
  {direction_preview()}
  <section class="pn-hero" aria-labelledby="pn-first" id="making">
    <div class="pn-film">
      <video width="{w}" height="{h}" poster="{poster}" muted playsinline preload="none" disablepictureinpicture aria-hidden="true"><img src="{poster}" alt="" width="1280" height="558"></video>
      <div class="pn-reel">
        <span>EP. <b>08</b></span>
        <div class="pn-shots" role="group" aria-label="배경 장면 선택">{shots}</div>
        <button class="pn-toggle" type="button" aria-label="배경 영상 재생">{PLAY}</button>
      </div>
    </div>
    <div class="pn-copy">
      <p class="pn-kicker">VOL. 01 &nbsp; / &nbsp; 81쪽</p>
      <h2 id="pn-first">{TITLE_LINES[0]} <span>{TITLE_LINES[1]}</span></h2>
      <p class="pn-sub">{SUBTITLE}</p>
      <p class="pn-intro">〈낙하 707〉부터 〈낙하: 감찰관〉까지 AI 드라마를 만들며 수많은 시행착오를 겪었습니다. 그 과정에서 쌓은 제작과 연출 노하우를 두 권의 제작노트에 담았습니다.</p>
      <div class="ed-links"><a href="#staging">구도 비교 ↓</a><a href="#reading">1탄 목차 ↓</a><a href="#volume-1">1탄 구매처 ↑</a></div>
    </div>
  </section>
  <section class="pn-staging pn-feature" id="staging" aria-labelledby="pn-staging-title" data-step="0">
    {staging_preview()}
  </section>
  <section class="pn-feature" aria-labelledby="pn-letter">
    <div class="pn-story">
      <p class="pn-kicker" lang="en">DRA9ON CINEMA &nbsp; / &nbsp; 01–10</p>
      <h2 id="pn-letter">다시 만들기 전에<br>먼저 보는 것들</h2>
      <p>일단 앞뒤 컷을 붙여서 봅니다. 인물의 동작이 어색한 건지, 상대의 반응을 너무 늦게 보여 준 건지에 따라 손볼 곳이 달라집니다.</p>
    </div>
    <div class="pn-essay">
      <h3>지금 이 컷을 다시 만들어야 할까?</h3>
      <p>추방식에선 문 앞을 비웠습니다. 원로가 자기 이름을 발견하는 장면에선 대사를 덜어 냈습니다. 아이가 말을 걸 때는 이미 만든 영상에서 민서아의 얼굴을 조금 일찍 보여 줬습니다.</p>
      <h3>한 컷은 마음에 드는데, 이어 붙이면 어색한 분께</h3>
      <p>장면을 다시 생성할지, 대본을 손볼지, 편집으로 살릴지 고민될 때 펼쳐 보세요. 첫 구도와 마지막 구도, 초고와 수정 대사, 화면과 목소리가 넘어가는 시점을 나란히 놓고 제가 선택한 이유를 적었습니다.</p>
    </div>
  </section>
  <section class="pn-toc" id="chapters" aria-labelledby="pn-index">
    <div class="pn-heading"><div><p class="pn-kicker" lang="en">SCENE INDEX</p><h2 id="pn-index">장면으로 보는 목차</h2></div>
      <div class="pn-browse"><button type="button" aria-label="이전 목차">{NEXT}</button><span><b>01</b> / 06</span><button type="button" aria-label="다음 목차">{NEXT}</button></div>
    </div>
    <div class="pn-explorer">
      <div class="pn-tabs" role="tablist" aria-label="목차 선택">{''.join(tabs)}</div>
      <div class="pn-view">
        <div class="pn-screen">
          <video muted loop playsinline preload="none" poster="{art}" aria-label="1화 장면" disablepictureinpicture></video>
          <button type="button" class="pn-center" aria-label="장면 재생">{PLAY}</button>
        </div>
        <div class="pn-transport">
          <button type="button" class="pn-clip-toggle" aria-label="장면 재생">{PLAY}</button>
          <span class="pn-ep">EP. 01</span>
          <input aria-label="장면 재생 위치" min="0" max="100" step="0.1" type="range" value="0">
          <output>0:00</output>
          <button class="pn-expand" type="button" aria-label="전체 화면"><svg viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="2" aria-hidden="true"><path d="M3 9V3h6m6 0h6v6M3 15v6h6m6 0h6v-6"/></svg></button>
        </div>
        <div class="pn-panels">{''.join(panels)}</div>
      </div>
    </div>
  </section>
  <section class="pn-feature pn-cost" aria-labelledby="pn-cost-title">
    <div><p class="pn-kicker" lang="en">PRODUCTION COST &nbsp; / &nbsp; P. 06–08</p>
      <h2 id="pn-cost-title">어디에 제작비를 쓰고<br>무엇을 줄였을까?</h2>
      <p class="pn-fine">1탄 6–8쪽 · 480p 영상 생성 기준</p>
    </div>
    <div class="pn-essay">
      <h3>잠깐 나오는 주민에게도 인물 시트가 필요할까?</h3>
      <p>한 장면에만 등장하는 주민까지 한 명씩 따로 만들면 옷이나 얼굴을 고칠 때마다 작업이 늘어납니다. 잠깐 나오는 인물은 가급적 배경과 함께 장면 안에서 만들었습니다.</p>
      <h3>어떤 컷을 고해상도로 남길까?</h3>
      <p>먼저 480p로 영상을 만들고, 편집에 남길 컷을 고른 뒤 해상도를 높였습니다. 처음부터 더 높은 해상도로 생성하면 비용이 더 듭니다.</p>
      <p class="pn-fine">생성 해상도와 사용하는 서비스, 제작 시기에 따라 실제 비용은 달라집니다.</p>
    </div>
  </section>
  <section class="pn-rewrite" id="rewrite" aria-labelledby="pn-edit-title">
    <div class="pn-context"><p class="pn-kicker" lang="en">SCRIPT EDIT &nbsp; / &nbsp; P. 27</p>
    <h2 id="pn-edit-title">말을 끝맺지 않은 이유</h2>
    <p>2화에서 원로가 명단을 읽다 자기 이름을 발견합니다. 초고대로라면 보고를 마쳐야 해서 놀랄 틈이 없었습니다. 자기 이름을 꺼낸 순간 말을 끊어 봤습니다. 두 대사를 소리 내어 읽으면 어디서 숨이 멎는지 들립니다.</p></div>
    <div class="pn-script">
      <div class="pn-drafts" role="group" aria-label="2화 대사 비교"><button type="button" aria-pressed="true">초고</button><button type="button" aria-pressed="false">수정본</button></div>
      <p class="pn-role">안경 원로</p>
      <div aria-live="polite"><blockquote>“대원로님, 골목집 칸에… 제 이름이 올라와 있습니다.”</blockquote><blockquote hidden>“골목집 칸에… 제 이름이.”</blockquote></div>
    </div>
  </section>
  <section class="pn-feature pn-cut" aria-labelledby="pn-cut-title">
    <div class="pn-story">
      <p class="pn-kicker" lang="en">EP. 03 &nbsp; / &nbsp; P. 73–74</p>
      <h2 id="pn-cut-title">아이의 말이 끝나기 전에<br>민서아를 보여 줍니다</h2>
      <p>급수 트럭 앞에서 아이가 묻습니다. 질문이 다 끝나고 화면을 넘기면 민서아가 그 말을 듣는 표정을 놓칩니다. 아이의 목소리를 조금 남겨 둔 채, 몸을 낮추는 민서아를 먼저 보여 줬습니다.</p>
      <p>이번엔 순서를 바꿉니다. 물을 받는 손이 보일 때 민서아의 대답이 먼저 들립니다. 두 사람이 한 화면에 돌아올 때쯤, 대화는 이미 이어지고 있습니다.</p>
    </div>
    <figure class="pn-timeline">
      <figcaption>급수 트럭 앞, 네 컷의 대화</figcaption>
      <div class="pn-tracks">
        <div><span>아이</span><span>민서아</span><span>손</span><span>두 사람</span></div>
        <div><span>아이의 질문</span><span>민서아의 대답</span></div>
      </div>
      <dl><div><dt>L컷</dt><dd>화면이 바뀌어도 앞사람의 말이 이어집니다.</dd></div>
          <div><dt>J컷</dt><dd>다음 화면이 나오기 전에 목소리가 들립니다.</dd></div></dl>
      <p class="pn-fine">화면과 음성의 순서를 보여 주는 예시입니다. 막대 길이는 실제 재생 시간과 다릅니다.</p>
    </figure>
  </section>
  <section class="pn-part" id="reading" aria-labelledby="pn-read-title">
    <p class="pn-kicker" lang="en">READING GUIDE &nbsp; / &nbsp; 24 CHAPTERS</p>
    <h2 id="pn-read-title">막힌 장면부터 찾아 읽으세요</h2>
    <p class="pn-lede">본문 24개 장을 작업 순서에 따라 여섯 구간으로 묶었습니다. 각 질문을 누르면 다루는 내용을 볼 수 있습니다.</p>
    <div class="pn-index">{reading_guide()}</div>
  </section>
  <section class="pn-part pn-info" id="guide" aria-labelledby="pn-guide-title">
    <div><p class="pn-kicker" lang="en">BOOK DETAILS</p><h2 id="pn-guide-title">구매 전 안내</h2>
      <p class="pn-lede">한국어 PC용 가로형 PDF · 디지털 다운로드</p>
      <p class="pn-lede">1탄은 기존 〈낙하: 감찰관〉 1부 제작노트와 같습니다. 리틀리와 래피드에서 판매하는 파일은 같으므로 한 곳에서만 구매하세요.</p>
      <p class="pn-lede">두 권 모두 작품의 주요 장면을 다루며 2탄에는 1부 결말이 포함됩니다.</p>
    </div>
    <div class="pn-faq">
      <details><summary>세트와 단품은 무엇이 다른가요?</summary><p>1탄 81쪽과 2탄 90쪽을 한 번에 결제하고 ZIP 하나로 받습니다. 각 권의 폴더에 PDF와 안내문이 있고, 2탄 폴더에는 ‘연출 프롬프트 작성법과 빈 양식.txt’도 있습니다. 세트 전용 자료나 추가 할인은 없습니다.</p></details>
      <details><summary>첫 AI 드라마를 준비하는데 어디부터 볼까요?</summary><p>1탄 11쪽에서 한 편이 완성되는 순서를 먼저 보세요. 대본이 있다면 2탄 4쪽에서 한 줄의 지문을 다섯 컷으로 나누는 과정을 살펴보세요.</p></details>
      <details><summary>프롬프트와 원본 파일도 받나요?</summary><p>2탄 79~88쪽에서 교육용으로 다시 쓴 프롬프트를 문장별로 설명합니다. 실제 제작에 쓴 지시문 전문, 전체 설정값, 원본 이미지와 시트, 영상·음성·음악 파일, 편집 프로젝트는 포함되지 않습니다.</p></details>
      <details><summary>어떻게 열어 보나요?</summary><p>다운로드한 압축 파일을 풀고 PC에서 내부 링크를 지원하는 PDF 뷰어로 열어 주세요. 영상 강의나 도구 설치 과정, 유료 서비스 이용권은 포함되지 않습니다.</p></details>
      <details><summary>제 작품에도 적용할 수 있나요?</summary><p>제작 방법은 본인 작품에 자유롭게 응용할 수 있습니다. 파일은 구매자 본인만 이용할 수 있으며, 수록 이미지와 캐릭터의 AI 재생성 및 자료의 무단 공유·배포·재판매를 금합니다.</p></details>
      <details><summary>업데이트와 문의는 어디에서 받나요?</summary><p>업데이트본은 구매자에게 무료로 제공하며 처음 구매하신 경로로 안내합니다. 문의는 해당 판매 페이지를 이용해 주세요. 다운로드 후에는 환불이 어려우니 결제 전 판매처의 이용 조건을 확인해 주세요.</p></details>
    </div>
  </section>
  <div class="pn-bottom">
    <div><p class="pn-kicker" lang="en">DRA9ON STORE</p><h2>{STORE} 1·2탄</h2></div>
    <a class="pn-back" href="#overview">가격과 구매처 보기 ↑</a>
  </div>
  <p class="pn-rights">제작노트의 재생성 및 무단 배포를 금합니다.</p>
'''


def build_inspector_notes(out, origin, head, header, footer, base_path=''):
    description = SUBTITLE + '. 1탄 AI 드라마 제작의 모든 과정과 2탄 연출의 기술. 장면과 본문을 미리 보고 단품 또는 171쪽 세트를 선택하세요.'
    schema = {'@context':'https://schema.org', '@type':'CollectionPage', 'name':STORE,
              'description':description, 'url':origin+ROUTE, 'inLanguage':'ko',
              'hasPart':[{'@type':'Book','name':title,'numberOfPages':size,'image':origin+image,
                          'url':origin+ROUTE+'#volume-'+number, 'inLanguage':'ko',
                          'author':{'@type':'Organization','name':'DRA9ON CINEMA'}}
                         for title,size,image,number in [(SECOND,90,COVER_2,'2'),(TITLE,81,COVER_1,'1')]]}
    start = head(STORE+' 1·2탄 | 스토어 | DRA9ON CINEMA', description, ROUTE, schema,
                 share_image=(NOTES_POSTER,'〈낙하: 감찰관〉 1화에서 뒤를 돌아보는 민서아'))
    start = start.replace('content="video.episode"', 'content="website"').replace(
        '</head>', notes_assets(out) + '</head>')
    doc = start + f'''<body class="pn">{header()}
<main id="main">
  {editions()}
{notes_story(out)}</main>{footer()}</body></html>'''
    if base_path:
        doc = re.sub(r'(href|src|poster)="/(?!/)', lambda m:m[1]+'="'+base_path+'/', doc)
    folder = out/ROUTE.strip('/')
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'index.html').write_text(doc, encoding='utf-8')
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    tree = ET.parse(out/'sitemap.xml')
    ET.SubElement(ET.SubElement(tree.getroot(),ns+'url'),ns+'loc').text = origin+ROUTE
    tree.write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True)
