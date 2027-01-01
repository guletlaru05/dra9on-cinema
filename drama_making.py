"""Feature article for readers of the Korean production journal."""
from hashlib import sha256
import re
from xml.etree import ElementTree as ET
from inspector_notes import ROUTE, LATPEED_URL, LITTLY_URL, TITLE as BOOK_TITLE, SUBTITLE as BOOK_SUBTITLE, purchase

GUIDE = '/notes/ai-drama-making/'
TITLE = 'AI 드라마 제작법 | 〈낙하: 감찰관〉 열 편을 만든 순서'
DESC = ('시나리오 한 줄에서 시작해 인물과 카메라 구도, 대사와 목소리, 편집과 제작비까지. '
        '〈낙하: 감찰관〉의 추방식과 급수차 장면을 따라 AI 드라마를 만드는 순서를 읽어 보세요.')
ENDING = '<aside class="tutorial-ending">'
REFERRALS = {
    '/notes/': ('<div class="note-tiles">', '', 'AI 드라마 제작법 · 〈낙하: 감찰관〉 열 편을 만든 순서'),
    '/tutorials/': ('<section class="tutorial-teaser"', '', 'AI 드라마 제작법 · 대본 한 줄에서 마지막 편집까지'),
    '/tutorials/character-sheet/': (ENDING, '#cast', 'AI 드라마를 만들 때 엑스트라도 캐릭터 시트가 필요할까?'),
    '/tutorials/blender-previs/': (ENDING, '#blocking', '추방식이 아침 조회처럼 보였던 이유와 구도를 바꾼 과정'),
    '/tutorials/camera-framing/': (ENDING, '#edit', '아이가 질문을 끝내기 전에 화면을 바꾼 이유'),
    ROUTE: ('<div class="pn-bottom">', '', '무료로 읽는 AI 드라마 제작법 · 〈낙하: 감찰관〉 제작기'),
}


def build_drama_guide(out, origin, head, header, footer, base_path=''):
    photo = '/assets/hero/inspector-ep1-poster.463f8bb2cd2e.jpg'
    cover = '/assets/inspector-notes/cover.c3289e12ef47.jpg'
    schema = {
        '@context': 'https://schema.org', '@type': 'Article',
        'headline': TITLE, 'name': TITLE, 'description': DESC, 'inLanguage': 'ko',
        'url': origin + GUIDE, 'mainEntityOfPage': origin + GUIDE,
        'author': {'@type': 'Organization', 'name': 'DRA9ON CINEMA', 'url': origin+'/'},
        'image': [origin+photo], 'datePublished': '2027-01-01',
    }
    version = sha256((out/'drama-making.css').read_bytes()).hexdigest()[:12]
    style = f'<link rel="stylesheet" href="{base_path}/drama-making.css?v={version}">'
    doc = head(TITLE+' | DRA9ON CINEMA', DESC, GUIDE, schema,
               share_image=(photo, '〈낙하: 감찰관〉 1화에서 뒤를 돌아보는 민서아'))
    doc = doc.replace('content="video.episode"', 'content="article"')
    doc += f'''<body class="dm-page">{header()}
<main id="main">
<article class="dm">
  <div class="dm-mast">
    <img width="1280" height="558" src="{photo}" fetchpriority="high" alt="〈낙하: 감찰관〉 1화에서 뒤를 돌아보는 민서아">
    <div class="dm-head">
      <a class="dm-label" href="/notes/">제작 비하인드</a>
      <h1>AI 드라마 제작법 <span>〈낙하: 감찰관〉 <br>열 편을 만든 순서</span></h1>
      <p>드래곤시네마 <i>·</i> <time datetime="2027-01-01">2027. 1. 1.</time></p>
    </div>
  </div>
  <nav class="dm-links" aria-label="제작 순서">
    <a href="#story">대본</a><a href="#cast">인물</a><a href="#blocking">구도</a>
    <a href="#voice">목소리</a><a href="#edit">편집</a><a href="#cost">제작비</a>
  </nav>
  <div class="dm-read">
    <p class="dm-first">대본에는 ‘추방식’이라고 썼습니다. 그런데 화면을 보니 아침 조회를 하고 있었습니다.</p>
    <p>줄을 맞춰 선 사람도, 그 앞을 지키는 관리도 있었습니다. 딱 하나가 안 보였습니다. 쫓겨날 사람이 걸어 나갈 길이요.</p>
    <p>AI 드라마를 처음 만든다면 한 장면만 골라 보세요. 대본에서 관객이 놓치면 안 될 행동 하나를 찾고, 그 행동이 보이게 인물과 카메라를 놓습니다. 정지 화면에서 동선이 읽히면 짧은 영상으로 만들고 대사와 반응을 붙입니다. <a href="/fall-inspector/">〈낙하: 감찰관〉 1부</a> 열 편을 만들면서 저도 장면이 막힐 때마다 이 순서로 돌아갔습니다.</p>

    <section id="story">
      <h2><b>01</b>대본 한 줄을 화면에 보이는 행동으로</h2>
      <p>‘이 마을 사람들은 감찰관을 두려워한다.’ 이 한 줄을 설명하는 데 내레이션을 얼마나 써야 할까요? 1화 골목집 마당에서 어른 셋이 일제히 허리를 숙입니다. 아이만 고개를 들고 묻습니다.</p>
      <blockquote>“언니는 누구예요?”</blockquote>
      <p>어미가 아이를 끌어당깁니다. 대사만 들으면 평범한 인사인데, 어미의 손이 들어오는 순간 이 마을에서 그 질문이 얼마나 위험한지 보입니다.</p>
      <p>그 손을 보려면 어디까지 화면에 담아야 할까요? 이 질문을 먼저 해 두면 아이 얼굴을 크게 찍을 때와 마당을 넓게 보여 줄 때를 고르기가 쉬워집니다.</p>
    </section>
    <section id="cast">
      <h2><b>02</b>다음 컷에도 나올 인물을 고릅니다</h2>
      <p>여러 장면을 오가는 인물은 얼굴과 머리, 옷을 확인할 기준 이미지가 필요합니다. 옷만 바꾸려는 날에는 이전 컷과 새 컷을 나란히 두고 눈매와 얼굴 윤곽부터 봅니다. 옷이 맞아도 다른 사람으로 보이면 바로 다음 장면에 쓸 수 없으니까요.</p>
      <p>반대로 한 컷을 지나가는 주민들까지 한 명씩 따로 만들면 준비가 길어집니다. 다시 등장할 필요가 없는 인물은 가능한 한 배경과 함께 장면 이미지 안에서 해결했습니다.</p>
      <a class="dm-next" href="/tutorials/character-sheet/">캐릭터 시트 만드는 순서 보기 →</a>
    </section>
    <section id="blocking">
      <h2><b>03</b>카메라 구도는 인물이 걸어갈 길로 확인합니다</h2>
      <p>다시 추방식입니다. 처음엔 문을 열고 관리만 서 있게 했습니다. 주민들을 무릎 꿇리자 누가 명령하고 누가 복종하는지는 금방 보였습니다. 그런데 그다음에 일어날 일은 여전히 짐작하기 어려웠습니다.</p>
      <p>주민들을 왼쪽으로 옮겼습니다. 열린 문에서 들어온 빛을 바닥까지 길게 남겼습니다. 그제야 누군가 곧 저 길을 걸어 나가야 한다는 생각이 들었습니다.</p>
      <p>영상을 다시 생성하기 전에 첫 프레임을 멈춰 보세요. 인물의 출발점에서 도착점까지 손가락으로 짚어 갈 수 있나요? 그 선을 누가 가리고 있는지부터 확인합니다.</p>
      <a class="dm-next" href="{ROUTE}#staging">추방식 구도 세 가지 비교하기 →</a>
    </section>
    <figure>
      <img src="/assets/characters/inspector/grand-elder.webp" alt="찻잔을 든 채 옆을 살피는 대원로" width="1152" height="502" loading="lazy">
      <figcaption>〈낙하: 감찰관〉의 대원로. 대화의 속도를 정할 때 듣는 인물의 표정도 살펴봅니다.</figcaption>
    </figure>
    <section id="voice">
      <h2><b>04</b>같은 대사도 어디서 숨을 쉬느냐가 다릅니다</h2>
      <p>2화에서 안경 원로가 명부를 읽다가 자기 이름을 발견합니다. 처음 쓴 보고를 끝까지 읽으면 정작 놀랄 틈이 없었습니다. 그래서 끝을 덜어 냈습니다.</p>
      <blockquote>“골목집 칸에… 제 이름이.”</blockquote>
      <p>이 문장을 또박또박 읽으면 보고가 됩니다. ‘칸에’에서 잠깐 멎고 뒤늦게 ‘제 이름이’를 꺼내면 읽던 사람이 방금 무슨 뜻인지 알아차린 것처럼 들립니다. 같은 문장을 두 번 녹음해서 눈을 감고 비교해 보세요.</p>
      <p>목소리 톤과 쉬는 위치를 글로 먼저 정하고, 오디오를 참고시킬 때는 그 연기가 이미 담긴 음성을 고릅니다. 글만으로 잘 안 잡히면 원하는 호흡으로 짧게 연기한 시드 오디오를 준비합니다. 발음이 자꾸 틀어지면 문제 단어 하나만 바꾸고 앞뒤 문장과 이어 들어 봅니다.</p>
    </section>
    <section id="edit">
      <h2><b>05</b>아이의 질문이 끝나기 전에 화면을 넘깁니다</h2>
      <p>3화 급수차 앞에서 아이가 민서아를 올려다봅니다. 아이의 말이 끝나자마자 화면을 바꾸면 질문과 대답은 정확히 맞습니다. 대신 민서아가 질문을 듣는 동안 어떤 표정을 지었는지 놓치게 됩니다.</p>
      <div class="dm-timeline" role="img" aria-label="화면이 아이에서 민서아로 먼저 넘어간 뒤에도 아이의 목소리가 잠시 이어집니다.">
        <div><b>화면</b><span>아이</span><span>민서아</span></div>
        <div><b>음성</b><span>아이의 질문</span><span>대답</span></div>
      </div>
      <p>편집할 때 아이의 소리는 그대로 두고 민서아의 화면만 조금 앞당겨 봅니다. 말끝이 다음 화면까지 이어지는 이 편집을 L컷이라고 합니다. 이제 아이의 질문을 들으며 민서아가 몸을 낮추는 모습을 볼 수 있습니다.</p>
      <p>마지막에는 둘을 함께 보여 줍니다. 1화에서 어른들이 허리를 숙이던 그 사람을, 이제는 아이와 같은 눈높이에서 보게 됩니다.</p>
      <a class="dm-next" href="/tutorials/camera-framing/">샷 크기에 따라 달라지는 이야기 보기 →</a>
    </section>
    <section id="cost">
      <h2><b>06</b>AI 드라마 제작비를 셀 때 빠지기 쉬운 컷</h2>
      <p>예를 들어 5초짜리 영상을 네 번 생성하고 한 번만 썼다면, 완성본은 5초여도 생성한 분량은 20초입니다. 장면마다 시도한 횟수, 한 번에 차감된 크레딧, 최종 사용 시간을 같이 적어 두면 어디에 비용이 몰렸는지 보입니다.</p>
      <p>저는 다시 쓸 만한 컷을 모아 두고 편집에 남길 컷을 고른 다음 해상도를 높였습니다. 제작노트 8쪽의 10화 합계와 회당 평균은 <strong>480p 영상 생성 기준</strong>입니다. 더 높은 해상도로 생성하면 비용이 더 듭니다.</p>
      <p>다시 추방식으로 돌아가면 가장 먼저 확인할 것은 아주 간단합니다. 문까지 가는 길이 보이는가. 이걸 알아내는 데는 영상 한 편을 더 만들 필요가 없었습니다.</p>
    </section>
  </div>
  <aside class="dm-book" aria-labelledby="dm-product">
    <a href="{ROUTE}#volume-1"><img src="{cover}" width="1920" height="1080" alt="〈낙하: 감찰관〉 1부 제작노트 표지와 상세 소개 보기" loading="lazy"></a>
    <div>
      <p class="dm-label">스토어 &nbsp; / &nbsp; 1탄 · PC용 PDF 81쪽</p>
      <h2 id="dm-product">{BOOK_TITLE}</h2>
      <p><strong>{BOOK_SUBTITLE}</strong></p>
      <p>1탄에서는 열 편을 완성하기까지의 시행착오를, 2탄 〈연출의 기술〉에서는 대본 한 줄을 여러 컷으로 나누고 연기와 카메라를 지시하는 방법을 다룹니다.</p>
      <a class="dm-next" href="{ROUTE}">1·2탄 세트와 단품 비교하기 →</a>
      <a class="dm-next" href="{ROUTE}#direction">2탄 본문 미리보기 →</a>
      <div class="dm-shops">{purchase(LITTLY_URL,'리틀리에서 보기','dm-store')}{purchase(LATPEED_URL,'래피드에서 보기','dm-store')}</div>
      <small>위 두 버튼은 1탄 구매처입니다. 이미 1탄을 갖고 계시다면 스토어에서 2탄만 선택하세요.</small>
    </div>
  </aside>
</article></main>{footer()}</body></html>'''
    if base_path:
        doc = re.sub(r'(href|src)="/(?!/)', lambda m: m[1]+'="'+base_path+'/', doc)
    folder = out / GUIDE.strip('/')
    folder.mkdir(parents=True, exist_ok=True)
    (folder/'index.html').write_text(doc.replace('</head>', style+'</head>', 1), encoding='utf-8')
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    tree = ET.parse(out/'sitemap.xml')
    ET.SubElement(ET.SubElement(tree.getroot(), ns+'url'), ns+'loc').text = origin+GUIDE
    tree.write(out/'sitemap.xml', encoding='utf-8', xml_declaration=True)
    for route, (marker, fragment, title) in REFERRALS.items():
        page = out/route.strip('/')/'index.html'
        html = page.read_text(encoding='utf-8')
        if marker not in html:
            raise ValueError(f'Missing production article slot on {route}')
        link = (f'<a class="dm-related" href="{base_path}{GUIDE}{fragment}">'
                f'<span>{title}</span><b aria-hidden="true">→</b></a>')
        html = html.replace(marker, link+marker, 1).replace('</head>', style+'</head>', 1)
        page.write_text(html, encoding='utf-8')
