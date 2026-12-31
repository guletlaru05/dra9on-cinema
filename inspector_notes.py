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


def inject_journal_offer(out, base_path):
    """Show the launch offer only on the four home pages."""
    labels = {
        '': ('AI 드라마 제작 기록', '〈낙하: 감찰관〉', '1부 제작노트', SUBTITLE,
             '81페이지 · 실제 제작비 공개 · 제작 과정 수록', '원', '제작노트 자세히 보기', '오늘 하루 보지 않기', '닫기'),
        'en/': ('Behind the AI drama', 'FALL: The Inspector', 'Part 1 Journal',
                'What we chose and reworked across 10 episodes.',
                '81 pages in Korean · Real costs and workflow', ' KRW', 'Explore the journal', 'Hide for today', 'Close'),
        'ja/': ('AIドラマの制作記録', '『落下：監察官』', '第1部 制作ノート',
                '全10話で選んだこと、作り直したこと',
                '韓国語版・全81ページ・実際の制作費と制作工程を公開', 'ウォン', '制作ノートの詳細を見る', '今日は表示しない', '閉じる'),
        'es/': ('Drama creado con IA', 'FALL: El inspector', 'Diario de rodaje · Parte 1',
                'Qué elegimos y qué cambiamos en 10 episodios.',
                '81 páginas en coreano · Costes y proceso de producción', ' KRW', 'Ver el diario', 'No mostrar hoy', 'Cerrar'),
    }
    def asset(ext):
        name = f'journal-offer.{ext}'
        digest = sha256((out / name).read_bytes()).hexdigest()[:12]
        return f'{base_path}/{name}?v={digest}'
    head = f'<link rel="stylesheet" href="{asset("css")}"><script defer src="{asset("js")}"></script>'
    for folder, (tag, title, book, sub, info, currency, action, hide, close) in labels.items():
        page = out / folder / 'index.html'
        popup = f"""
<dialog id="journal-offer" aria-labelledby="jo-title" aria-describedby="jo-sub jo-info">
  <div class="jo-art" aria-hidden="true"></div>
  <button type="button" class="jo-x" aria-label="{close}" autofocus>×</button>
  <div class="jo-body">
    <p class="jo-tag">NEW <span>·</span> {tag}</p>
    <h2 id="jo-title">{title}<br>{book}</h2>
    <p id="jo-sub">{sub}</p>
    <p id="jo-info">{info}</p>
    <div class="jo-price"><s>55,000{currency}</s> <strong>39,900{currency}</strong> <b>27% OFF</b></div>
    <a class="jo-link" href="{base_path}{ROUTE}">{action} <span aria-hidden="true">→</span></a>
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
      <p class="pn-intro">한 장면을 다시 만들 때 어디부터 손볼까요? 대본의 한 줄부터 인물의 자리, 컷을 넘기는 순간까지 실제로 바꾼 이유를 담았습니다.</p>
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
  <nav class="pn-jump" aria-label="제작노트 둘러보기"><a href="#staging">제작 사례</a><a href="#chapters">영상 목차</a><a href="#reading">본문 안내</a><a href="#guide">구매 안내</a><a href="#overview">가격 ↑</a></nav>
  <section class="pn-staging pn-feature" id="staging" aria-labelledby="pn-staging-title" data-step="0">
    {staging_preview()}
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
      <p class="pn-amount">한 편 평균 <strong>40~50</strong>만 원</p>
      <p class="pn-fine">1부 10개 에피소드 기준 추정 평균 · 2026년 12월</p>
    </div>
    <div class="pn-essay">
      <h3>잠깐 나오는 주민에게도 인물 시트가 필요할까?</h3>
      <p>한 장면에만 등장하는 주민까지 한 명씩 따로 만들면 옷이나 얼굴을 고칠 때마다 작업이 늘어납니다. 잠깐 나오는 인물은 가급적 배경과 함께 장면 안에서 만들었습니다.</p>
      <h3>어떤 컷을 고해상도로 남길까?</h3>
      <p>먼저 480p로 영상을 만들고, 다시 쓸 만한 컷은 따로 모아 뒀습니다. 편집에 쓸 컷을 고른 뒤에만 해상도를 높였습니다. 총제작비 약 400~500만 원에는 영상을 다시 만든 비용과 업스케일 비용이 포함됩니다.</p>
      <p class="pn-fine">생성 해상도와 사용하는 서비스, 제작 시기에 따라 실제 비용은 달라집니다.</p>
    </div>
  </section>
  <section class="pn-rewrite" id="rewrite" aria-labelledby="pn-edit-title">
    <div class="pn-context"><p class="pn-kicker" lang="en">SCRIPT EDIT &nbsp; / &nbsp; P. 27</p>
    <h2 id="pn-edit-title">말을 끝맺지 않은 이유</h2>
    <p>2화에서 원로가 명단에 오른 자기 이름을 발견합니다. 초고에서는 원로가 끝까지 상황을 보고합니다. 수정본에서는 자기 이름을 입에 올린 순간 말이 끊깁니다. 두 버전을 소리 내어 읽어 보세요.</p></div>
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
      <p>급수 트럭 앞에서 아이가 묻습니다. 질문이 채 끝나기 전에 화면은 아이에게 몸을 숙이는 민서아로 넘어갑니다. 이때도 아이의 목소리는 조금 더 남겨 둡니다.</p>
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
      <p class="pn-lede">한국어 PDF · 81쪽 · 디지털 다운로드</p>
      <p class="pn-lede">1부 전체의 제작 과정을 다룹니다. 수정 전후 비교는 1~4화에 집중하며, 작품의 주요 내용이 일부 공개됩니다.</p>
    </div>
    <div class="pn-faq">
      <details><summary>첫 AI 드라마를 준비하는데 어디부터 볼까요?</summary><p>11쪽에서 한 편이 완성되는 순서를 먼저 보세요. 대본이 있다면 등장인물과 배경을 정리하는 30쪽부터, 이미 영상을 만들었다면 컷을 이어 붙이는 63쪽부터 읽어도 좋습니다.</p></details>
      <details><summary>프롬프트와 원본 파일도 받나요?</summary><p>프롬프트의 구조와 일부 설정 예시를 담았습니다. 지시문 전문, 전체 설정값, 원본 이미지와 시트, 영상·음성·음악 파일, 편집 프로젝트는 포함되지 않습니다.</p></details>
      <details><summary>어떻게 열어 보나요?</summary><p>다운로드한 압축 파일을 풀고 PC에서 내부 링크를 지원하는 PDF 뷰어로 열어 주세요. 10쪽 목차에서 필요한 장으로 이동할 수 있습니다. 영상 강의나 도구 설치 과정, 유료 서비스 이용권은 포함되지 않습니다.</p></details>
      <details><summary>제 작품에도 적용할 수 있나요?</summary><p>제작 방법은 본인 작품에 자유롭게 응용할 수 있습니다. 파일은 구매자 본인만 이용할 수 있으며, 수록 이미지와 캐릭터의 AI 재생성 및 자료의 무단 공유·배포·재판매를 금합니다.</p></details>
      <details><summary>업데이트와 문의는 어디에서 받나요?</summary><p>업데이트본은 구매자에게 무료로 제공하며 처음 구매하신 경로로 안내합니다. 문의는 해당 판매 페이지를 이용해 주세요. 다운로드 후에는 환불이 어려우니 결제 전 판매처의 이용 조건을 확인해 주세요.</p></details>
    </div>
  </section>
  <section class="pn-reviews" id="reviews" aria-labelledby="pn-review-title">
    <div><p class="pn-kicker" lang="en">REVIEWS</p><h2 id="pn-review-title">독자 후기</h2></div>
    <div class="pn-review-list"></div>
  </section>
  <div class="pn-bottom">
    <div><p class="pn-kicker" lang="en">DRA9ON CINEMA</p><h2>{TITLE}</h2></div>
    <a class="pn-back" href="#overview">가격과 구매처 보기 ↑</a>
  </div>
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
