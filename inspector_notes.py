"""Korean product page for the first Inspector production journal."""
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import json
import re

ROUTE = '/fall-inspector/production-notes/'
TITLE = '낙하: 감찰관 제작노트'
SUBTITLE = '10개 에피소드를 만들며 한 선택과 고친 것'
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


def build_inspector_notes(out, origin, head, header, footer, base_path=''):
    data = json.loads(Path(__file__).with_name('hero_rotation_config.json').read_text(encoding='utf-8'))
    clip = next(c for c in data['clips'] if c['id'] == 'inspector-ep1' and c['approved'])
    files = clip['files']
    w, h = clip['dimensions']['desktop']
    # The stills are the official episode 1 and 3 thumbnails already in the catalog.
    poster = '/assets/portfolio/uBMvH7GF5x8.jpg'
    art = '/assets/portfolio/Tn-UP6zV7ZI.jpg'
    description = SUBTITLE + '. 〈낙하: 감찰관〉 1부의 기획부터 프롬프트, 제작비, 공개 전 체크리스트까지 81페이지에 담았습니다.'
    schema = {'@context':'https://schema.org', '@type':'Book', 'name':TITLE,
              'description':description, 'url':origin+ROUTE, 'numberOfPages':81,
              'image':origin+poster, 'inLanguage':'ko', 'author':{'@type':'Organization','name':'DRA9ON CINEMA'}}
    start = head(TITLE+' | DRA9ON CINEMA', description, ROUTE, schema,
                 share_image=(poster,'낙하: 감찰관 1화 유튜브 썸네일'))
    version = sha256((out/'inspector-notes.css').read_bytes() + (out/'inspector-notes.js').read_bytes()).hexdigest()[:12]
    start = start.replace('content="video.episode"', 'content="book"').replace('</head>',
        f'<link rel="stylesheet" href="/inspector-notes.css?v={version}"><script src="/inspector-notes.js?v={version}" defer></script></head>')
    assets = out/'assets/inspector-notes'
    trailer = [(excerpt(assets,'eyes'),8),('/assets/hero/'+files['mp4'],1),(excerpt(assets,'entrance'),2)]
    shots = ''.join(f'<button type="button" data-src="{src}" data-episode="{episode:02}" aria-label="{episode}화 장면 보기" aria-pressed="{str(i==0).lower()}"><i></i></button>' for i,(src,episode) in enumerate(trailer))
    tabs, panels = [], []
    for i,(name,pages,key,ep,question,answer) in enumerate(CHAPTERS,1):
        tabs.append(f'''<button type="button" id="pn-tab-{i}" role="tab" aria-selected="{str(i==1).lower()}" aria-controls="pn-panel-{i}" tabindex="{0 if i==1 else -1}" data-src="{excerpt(assets,key)}" data-episode="{ep:02}"><span>{i:02}</span>{name}{PLAY}</button>''')
        panels.append(f'''<div role="tabpanel" id="pn-panel-{i}" aria-labelledby="pn-tab-{i}" tabindex="0" {'' if i==1 else 'hidden'}><small>PART 01 &nbsp; / &nbsp; p. {pages}</small><h3>{question}</h3><p>{answer}</p></div>''')
    doc = start + f'''<body class="pn">{header()}
<main id="main">
  <div class="pn-banner"><strong>NEW</strong> · 〈낙하: 감찰관〉 1부 제작노트 · 출시 할인 2주 한정</div>
  <section class="pn-hero" aria-labelledby="pn-title" id="overview">
    <div class="pn-film">
      <video width="{w}" height="{h}" poster="{poster}" muted playsinline preload="none" disablepictureinpicture aria-hidden="true"><img src="{poster}" alt="" width="1280" height="720"></video>
      <div class="pn-reel">
        <span>EP. <b>08</b></span>
        <div class="pn-shots" role="group" aria-label="배경 장면 선택">{shots}</div>
        <button class="pn-toggle" type="button" aria-label="배경 영상 재생">{PLAY}</button>
      </div>
    </div>
    <div class="pn-copy">
      <p class="pn-kicker" lang="en">THE INSPECTOR &nbsp; / &nbsp; PART 01</p>
      <h1 id="pn-title">낙하: 감찰관 <span>제작노트</span></h1>
      <p class="pn-sub">{SUBTITLE}</p>
      <div class="pn-price"><strong aria-label="이벤트가 39,900원">39,900<small>원</small></strong><del aria-label="정가 55,000원">55,000원</del><b>27% 할인</b></div>
      <div class="pn-shop">
        {shop_controls(LATPEED_URL, LITTLY_URL)}
      </div>
    </div>
  </section>
  <dl class="pn-stats">
    <div><dt>제작노트 분량</dt><dd>81<small>페이지</small></dd></div>
    <div><dt>제작비 공개</dt><dd><small>약</small>400~500<small>만 원</small></dd></div>
    <div><dt>제작 기록</dt><dd>10<small>개 에피소드</small></dd></div>
  </dl>
  <nav class="pn-jump" aria-label="제작노트 둘러보기"><a href="#chapters">목차 미리보기</a><a href="#rewrite">대사 비교</a><a href="#reviews">후기</a><a href="#overview">가격 보기 ↑</a></nav>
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
  <section class="pn-rewrite" id="rewrite" aria-labelledby="pn-edit-title">
    <div class="pn-context"><p class="pn-kicker" lang="en">SCRIPT EDIT &nbsp; / &nbsp; P. 27</p>
    <h2 id="pn-edit-title">말을 끝맺지 않은 이유</h2>
    <p>2화에서 원로가 명단에 오른 자기 이름을 발견합니다. 놀란 사람이 어디까지 말할 수 있을지, 두 대사를 비교해 보세요.</p></div>
    <div class="pn-script">
      <div class="pn-drafts" role="group" aria-label="2화 대사 비교"><button type="button" aria-pressed="true">초고</button><button type="button" aria-pressed="false">수정본</button></div>
      <p class="pn-role">안경 원로</p>
      <div aria-live="polite"><blockquote>“대원로님, 골목집 칸에... 제 이름이 올라와 있습니다.”</blockquote><blockquote hidden>“골목집 칸에... 제 이름이.”</blockquote></div>
    </div>
  </section>
  <section class="pn-reviews" id="reviews" aria-labelledby="pn-review-title">
    <div><p class="pn-kicker" lang="en">REVIEWS</p><h2 id="pn-review-title">독자 후기</h2></div>
    <div class="pn-review-list"></div>
  </section>
  <p class="pn-rights">제작노트의 재생성 및 무단 배포를 금합니다.</p>
</main>{footer()}</body></html>'''
    if base_path:
        doc = re.sub(r'(href|src|poster)="/(?!/)', lambda m:m[1]+'="'+base_path+'/', doc)
    folder = out/ROUTE.strip('/')
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'index.html').write_text(doc, encoding='utf-8')
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    tree = ET.parse(out/'sitemap.xml')
    ET.SubElement(ET.SubElement(tree.getroot(),ns+'url'),ns+'loc').text = origin+ROUTE
    tree.write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True)
