"""Single Korean lecture page. Only public Turnstile settings reach HTML."""
from html import escape
from hashlib import sha256
from xml.etree import ElementTree as ET
import re
from casting import configuration

TITLE = 'AI 영상 강의 · 협업 문의'
SUBTITLE = '직접 만든 AI 드라마의 제작 과정을 알려드립니다'
INTRO = '「FALL 707」, 「낙하: 감찰관」을 만든 DRA9ON CINEMA가 실제 작업에 쓰는 방법을 나눕니다. 모션그래픽 경력 20년을 바탕으로 합니다.'
TOPICS = [
    'AI 영상 제작의 전체 흐름',
    '기획·시나리오에서 캐릭터 만들기까지',
    '장면이 바뀌어도 인물을 똑같이 유지하는 법',
    '영화처럼 보이는 연출과 카메라 구도',
    '업무·광고 영상에 적용하기',
]

def build_lecture(out, origin, head, header, footer, base_path=''):
    config = configuration()
    endpoint = config['endpoint'].rsplit('/', 1)[0] + '/lecture'
    schema = {'@context':'https://schema.org','@type':'ContactPage','name':TITLE,
              'description':SUBTITLE, 'url':origin+'/lecture/'}
    start = head(TITLE+' | DRA9ON CINEMA', SUBTITLE, '/lecture/', schema)
    start = start.replace('content="video.episode"', 'content="website"')
    version = sha256((out/'lecture.js').read_bytes()+(out/'lecture.css').read_bytes()).hexdigest()[:12]
    start = start.replace('</head>', f'<link rel="stylesheet" href="/lecture.css?v={version}"><script src="/lecture.js?v={version}" defer></script></head>')
    end = re.sub(r'<a href="mailto:[^"]*">.*?</a>', '', footer(), flags=re.S)
    items = ''.join(f'<li>{item}</li>' for item in TOPICS)
    doc = start+f'''<body class="lecture-page">{header()}
<main id="main">
  <section class="lec-hero" aria-labelledby="lecture-heading">
    <img src="/assets/hero/01-s3ep3-poster.c6e77f0d1ec1.jpg" width="1920" height="1080" alt="" fetchpriority="high">
    <div class="lec-wrap">
      <h1 id="lecture-heading">AI 영상 강의 <span>· 협업 문의</span></h1>
      <p class="lec-lead">{SUBTITLE}</p>
      <p class="lec-intro">{INTRO}</p>
      <a class="lec-cta" href="#inquiry">강의 문의하기 <span aria-hidden="true">↓</span></a>
    </div>
  </section>
  <div class="lec-wrap lec-columns">
    <section class="lec-course" aria-labelledby="course-heading">
      <h2 id="course-heading">강의 내용</h2>
      <ol>{items}</ol>
      <h3>이런 분께</h3><p>기업 교육, 학교·기관 특강, 크리에이터 워크숍</p>
      <img src="/assets/hero/inspector-ep1-poster.463f8bb2cd2e.jpg" width="1920" height="1080" loading="lazy" alt="낙하 감찰관의 민서아">
    </section>
    <section id="inquiry" tabindex="-1" aria-labelledby="inquiry-title">
      <div class="lec-head"><h2 id="inquiry-title">강의 문의</h2><small><b>*</b> 필수 항목</small></div>
      <form id="lecture-form" method="post" data-endpoint="{escape(endpoint)}" data-sitekey="{escape(config['sitekey'])}">
        <div class="lec-fields">
          <label>이름 <b>*</b><input required name="name" autocomplete="name" maxlength="80"></label>
          <label>이메일 <b>*</b><input required name="email" type="email" autocomplete="email" maxlength="254"></label>
          <label>소속<input name="organization" autocomplete="organization" maxlength="120"></label>
          <label>인원<input name="attendees" type="number" inputmode="numeric" min="1" max="999999" placeholder="예) 30"></label>
          <label>희망 일정<input name="schedule" maxlength="120" placeholder="예) 3월 중 평일 오후"></label>
          <label>강의 시간<input name="duration" maxlength="80" placeholder="예) 2시간"></label>
          <label class="lec-wide">원하는 주제 <b>*</b><textarea required name="topic" rows="5" maxlength="4000"></textarea></label>
        </div>
        <input name="website" hidden tabindex="-1" autocomplete="off" aria-hidden="true">
        <div class="lec-consent">
          <label><input type="checkbox" name="consent" required>개인정보 수집·이용 동의 <b>*</b></label>
          <p>수집 항목은 이름, 이메일, 원하는 주제와 입력하신 소속, 인원, 희망 일정, 강의 시간입니다. 문의 답변을 위해 수집하며 접수일로부터 1년간 보관합니다.</p>
        </div>
        <div id="lecture-check"></div>
        <button type="button" id="lecture-retry" hidden>보안 확인 다시 시도</button>
        <noscript>문의를 보내려면 자바스크립트를 켜 주세요.</noscript>
        <button type="submit" class="lec-cta" disabled>강의 문의하기 <span aria-hidden="true">→</span></button>
      </form>
      <p id="lecture-status" role="status" tabindex="-1" aria-live="polite"></p>
    </section>
  </div>
</main>{end}</body></html>'''
    if base_path:
        doc = re.sub(r'(href|src)="/(?!/)', lambda m:m[1]+'="'+base_path+'/', doc)
    folder = out/'lecture'
    folder.mkdir(exist_ok=True)
    (folder/'index.html').write_text(doc,encoding='utf-8')
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    tree = ET.parse(out/'sitemap.xml')
    ET.SubElement(ET.SubElement(tree.getroot(),ns+'url'),ns+'loc').text = origin+'/lecture/'
    tree.write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True)
