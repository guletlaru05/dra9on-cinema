"""Build the static portfolio and its searchable watch pages."""
import json,re,pathlib,html,argparse
root=pathlib.Path(__file__).resolve().parent
from urllib.parse import urlsplit
import shutil
from site_config import CONTACT_EMAIL, SOCIAL_LINKS, ABOUT_PARAGRAPHS, OG_ALT, ready, web_url
from robots_policy import render_robots
from youtube_sync import load_snapshot, merge_portfolio_data, latest_episode, count_html
from series_categories import inspector_sequence, inspector_listing_order
from home_layout import is_home_episode, home_episode_card
p = argparse.ArgumentParser()
p.add_argument('--origin', required=True, help='Host origin, e.g. https://username.github.io')
p.add_argument('--base-path', default='', help='Project path, e.g. /dra9on-cinema; empty for a custom domain')
p.add_argument('--output', default='dist', help='Build output directory')
args = p.parse_args()
host = urlsplit(args.origin)
if host.scheme not in {'http', 'https'} or not host.netloc or host.path not in {'', '/'} or host.query or host.fragment or host.username or host.password:
    p.error('--origin must be an HTTP(S) origin without a path, query, or credentials')
base_path = '/' + args.base_path.strip('/') if args.base_path.strip('/') else ''
if not re.fullmatch(r'(?:/[A-Za-z0-9_-][A-Za-z0-9._-]*)*', base_path):
    p.error('--base-path must contain ordinary URL path segments')
origin = args.origin.rstrip('/') + base_path
out = root / args.output
out.mkdir(parents=True, exist_ok=True)
shutil.copytree(root / 'site-assets', out, dirs_exist_ok=True)
data=json.loads((root/'portfolio-data.json').read_text(encoding='utf-8'))
data=merge_portfolio_data(data,load_snapshot())
esc=lambda s:html.escape(str(s),quote=True)
icons={'play':'<path d="m8 4 13 8-13 8z" fill="currentColor" stroke="none"/>','arrow':'<path d="M5 12h14m-6-6 6 6-6 6"/>','plus':'<path d="M12 5v14M5 12h14"/>','search':'<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>','left':'<path d="m15 5-7 7 7 7"/>','right':'<path d="m9 5 7 7-7 7"/>','close':'<path d="m6 6 12 12M6 18 18 6"/>','external':'<path d="M14 4h6v6M20 4 10 14M10 4H4v16h16v-6"/>'}
def icon(n):return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+icons[n]+'</svg>'
custom={'0I75_YXhMSM':'열지 말라던 문… 그녀는 들어갔다','sFw17ZPE42A':'그들을 두고 돌아갈 수 없다 · 시즌 2 몰아보기','BwOk1ZoKJnE':'시즌 1·2 OST 모음','F-MEc4hmxJU':'끝난 줄 알았어? · 시즌 2 최종화','4f6Zguf7c2M':'FALL 707 시즌 1 — 몰아보기','dGnjxL64HHY':'목포진의 밤 — 시즌 2 EP.1–2','pBti3GK2nkc':'조선귀살특무대','j95SyBMQiNI':'검은 마탑의 청소부','VCd4T8sLFjg':'타깃 : 부재중','OLSjUGODAeE':'그녀가 다시 눈을 뜨다','L53hio-gtv0':'죽지도 않는 미친X과 n번째 저승사자 2','Byh-aCKSDgo':'악령퇴마 관리과 퇴마사','UxrkaAvtsNI':'아이언 레버넌트','iVwqj1gUPDY':'죽지도 않는 미친X과 n번째 저승사자'}
works=[]
for v in data['videos']:
 title=v['title'];fall='FALL 707' in title;season=v.get('season') or (2 if 'S2' in title else 1 if fall else 0)
 m=re.search(r'EP\.?\s*(\d+)',title);ep=v.get('episode') or (int(m.group(1)) if m else 0)
 cat=v.get('category') or ('full' if 'Full Movie' in title else 'trailer' if 'TRAILER' in title else f's{season}' if fall else 'original')
 if cat in ('ost','spinoff','inspector'):season=0
 name=custom.get(v['id'],v.get('name') or title.split('|')[-1].strip());label=f'S{season} · EP.{ep:02}' if re.fullmatch(r's\d+',cat) else {'full':'FULL MOVIE','trailer':'TRAILER','original':'ORIGINAL FILM','ost':'VOCAL OST','inspector':('THE INSPECTOR · PROLOGUE' if ep==0 else f'THE INSPECTOR · EP.{ep:02}'),'spinoff':f'SPIN-OFF · EP.{ep:02}'}[cat]
 slug=('fall-inspector-prologue' if ep==0 else f'fall-inspector-ep{ep}') if cat=='inspector' else f'fall-707-spinoff-ep{ep}' if cat=='spinoff' else v.get('slug','fall-707-ost') if cat=='ost' else f'fall-707-s{season}-ep{ep}' if re.fullmatch(r's\d+',cat) else 'fall-707-season-1-full' if v['id']=='4f6Zguf7c2M' else 'fall-707-season-2-ep1-2' if v['id']=='dGnjxL64HHY' else 'fall-707-season-2-full' if v['id']=='sFw17ZPE42A' else 'film-'+v['id']
 if cat=='inspector' and ep:
  collection=v.get('inspectorSeason',1)
  label=f'THE INSPECTOR · S{collection} · EP.{ep:02}'
  if collection>1:slug=f'fall-inspector-s{collection}-ep{ep}'
 if cat=='inspector' and v.get('compilationThrough'):
  last=int(v['compilationThrough'])
  label=f'THE INSPECTOR · EP.01–{last:02} · FULL'
  slug=f'fall-inspector-ep1-{last}-full'
 if v.get('part') and re.fullmatch(r's\d+',cat):
  label+=f' · Part {int(v["part"])}'
  slug+=f'-part{int(v["part"])}'
 paragraphs=[x.strip() for x in v.get('description','').split('\n\n') if x.strip()]
 korean=[x for x in paragraphs if re.search('[가-힣]',x) and not re.search(r'https?://|CHAPTERS|Business|▶|#',x)]
 summary=v.get('summaryKo') or (korean[0] if korean else f'DRA9ON CINEMA의 {name}. 공식 채널에서 공개한 오리지널 영상 작품을 감상하세요.')
 summary=summary.split('\nA Korean')[0].split('\nDRA9ON CINEMA')[0].strip()
 if len(summary)>420:summary=summary[:417].rsplit(' ',1)[0]+'…'
 works.append({**{k:v.get(k) for k in ['id','title','duration','uploadDate','seconds','releaseAt','preview','source','nameEn','summaryEn','part','thumbnail','apiViewCount','apiStatisticsUpdatedAt']},'name':name,'category':cat,'season':season,'episode':ep,'label':label,'path':f'/watch/{slug}/','image':f'/assets/portfolio/{v["id"]}.jpg','summary':summary})
 if cat=='inspector':works[-1]['inspectorSeason']=v.get('inspectorSeason',1)
 if v.get('compilationThrough'):works[-1]['compilationThrough']=v['compilationThrough']
from youtube_site import prepare_images
prepare_images(works,out,root)
for work in works:work['homeEpisode']=is_home_episode(work)
home_works=[work for work in works if work['homeEpisode']]
byid={v['id']:v for v in works}
season_numbers=sorted({v['season'] for v in works if re.fullmatch(r's[1-9][0-9]*',v['category'])})
season_works={season:sorted([v for v in works if v['category']==f's{season}'],key=lambda v:(v['episode'],v.get('part') or 0)) for season in season_numbers}
s1=season_works.get(1,[]);s2=season_works.get(2,[]);s3=season_works.get(3,[])
(out/'catalog.js').write_text('window.PORTFOLIO = '+json.dumps(works,ensure_ascii=False).replace('</','<\\/')+';\n',encoding='utf-8')
brand='<a href="/" class="wordmark" aria-label="DRA9ON CINEMA 홈"><span>DRA9ON</span><span class="brand-sub">CINEMA</span></a>'
def social_links(css=''):
 return ''.join(f'<a class="{css}" href="{esc(item["url"])}" target="_blank" rel="noopener noreferrer">{esc(item["name"])} {icon("external")}</a>' for item in SOCIAL_LINKS if web_url(item['url']))


def subscribe_button():
 return '<a class="button subscribe-button" href="https://www.youtube.com/@dra9oncinema?sub_confirmation=1" target="_blank" rel="noopener noreferrer">'+icon('play')+'YouTube 구독</a>'

from production_notes import teaser, build_notes
from tutorials import teaser as tutorial_teaser, build_tutorials
from questions import build_questions
from min_stickers import home_teaser, build_sticker_page
from episode_extras import episode_extras
from collaboration import render_collaboration

def header(home=False):
 nav='<a class="nav-link" href="/">홈</a><a class="nav-link" href="/#episodes">FALL 707</a><a class="nav-link" href="/fall-707/world/">세계관</a><a class="nav-link" href="/#originals">작품집</a><a class="nav-link" href="/notes/">제작 비하인드</a><a class="nav-link" href="/tutorials/">튜토리얼</a><a class="nav-link" href="/questions/">질문과 답변</a><a class="nav-link" href="/#collaboration">협업 문의</a><a class="nav-link" href="/#about">ABOUT</a>'
 search=f'<div class="search-wrap" id="search-wrap"><button class="icon-button" id="search-toggle" aria-label="작품 검색" aria-expanded="false">{icon("search")}</button><input type="search" id="search" placeholder="작품, 에피소드 검색" aria-label="작품 또는 에피소드 검색" autocomplete="off" hidden></div>' if home else ''
 return f'<a class="skip-link" href="#main">콘텐츠로 바로 가기</a><header class="header">{brand}<nav class="nav" aria-label="주 메뉴">{nav}</nav><div class="header-actions">{search}{social_links("channel-button")}</div></header>'
def footer():return f'<footer>{brand}<p>AI로 세계관을 실사화하는 크리에이터.<br><span>© 2026 DRA9ON CINEMA. All rights reserved.</span><br><span>작품·이미지·텍스트의 무단 복제, 재업로드 및 상업적 이용을 금합니다. 이용 문의는 이메일로 연락해 주세요.</span></p><div class="footer-links">{social_links()}<a href="/library/">PRIVATE LIBRARY</a><a class="press-kit-link" href="/press/">Press Kit</a><a href="/#collaboration">Collaboration / Business {icon("arrow")}</a><a href="mailto:{CONTACT_EMAIL}">채널 문의 {icon("arrow")}</a></div></footer>'
def card(v):return home_episode_card(v)
def shelf(id,title,subtitle,items):return f'<section class="shelf" id="{id}" aria-labelledby="{id}-title"><div class="shelf-heading"><div><p class="section-eyebrow">{subtitle}</p><h2 class="shelf-title" id="{id}-title">{title}</h2></div><div class="shelf-controls"><button data-scroll="{id}-track" data-direction="-1" aria-label="{title} 이전 보기">{icon("left")}</button><button data-scroll="{id}-track" data-direction="1" aria-label="{title} 다음 보기">{icon("right")}</button></div></div><div class="shelf-track" id="{id}-track">'+''.join(card(v) for v in items)+'</div></section>'
def head(title,desc,path='/',schema=None,*,share_image=None):
 work=next((v for v in works if v['path']==path), None)
 image=work['image'] if work and (out/work['image'].lstrip('/')).is_file() else '/assets/og/og-ko.jpg'
 image_alt=work['name'] if work and image==work['image'] else OG_ALT['ko']
 if share_image: image,image_alt=share_image
 # Read the actual JPEG dimensions; homepage artwork has its own 1200 x 630 crop.
 from image_dimensions import jpeg_size
 image_width,image_height=jpeg_size(out/image.lstrip('/'))
 # Give the refreshed shared artwork a distinct URL for social image caches.
 if image == '/assets/og/og-ko.jpg':
  image += '?v=20260924-fall707'
 schema_text=json.dumps(schema,ensure_ascii=False).replace('</','<\\/') if schema else ''
 return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#101011"><meta name="referrer" content="strict-origin-when-cross-origin"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta name="robots" content="index,follow,max-image-preview:large,max-video-preview:-1"><link rel="canonical" href="{origin}{path}"><meta property="og:type" content="{'website' if path=='/' else 'video.episode'}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{origin}{path}"><meta property="og:site_name" content="DRA9ON CINEMA"><meta property="og:locale" content="ko_KR"><meta property="og:image" content="{origin}{image}"><meta property="og:image:width" content="{image_width}"><meta property="og:image:height" content="{image_height}"><meta property="og:image:alt" content="{esc(image_alt)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{origin}{image}"><meta name="twitter:image:alt" content="{esc(image_alt)}"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%23101011'/%3E%3Cpath d='M8 7h7c13 0 13 18 0 18H8zm5 4v10h2c7 0 7-10 0-10z' fill='%23ed233a'/%3E%3C/svg%3E"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,600;0,700;0,800;1,700;1,800&family=Noto+Sans+KR:wght@400;500;600;700;800;900&display=swap" rel="stylesheet"><link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="/portfolio.css"><link rel="stylesheet" href="/collaboration.css"><script src="/catalog.js" defer></script><script src="/portfolio.js" defer></script><script type="application/ld+json">{schema_text}</script></head>'''
dialogs=f'''<dialog id="detail-dialog" aria-labelledby="detail-title"><div class="detail-art"><img id="detail-image" src="{works[0]["image"]}" alt="{esc(works[0]["name"])}" width="1280" height="720" loading="lazy" decoding="async"><div class="detail-shade"></div><button class="icon-button close-button" id="detail-close" aria-label="상세 정보 닫기">{icon('close')}</button></div><div class="detail-body"><p class="section-eyebrow" id="detail-label"></p><h2 id="detail-title"></h2><div class="detail-actions"><button class="button button-white" id="detail-play">{icon('play')}지금 재생</button><button class="save-button" id="detail-save" aria-pressed="false"></button><a class="icon-button" id="detail-page" aria-label="작품 전용 페이지 열기">{icon('external')}</a></div><p class="detail-description" id="detail-description"></p><div class="detail-footer"><span id="detail-meta"></span><button class="text-button" id="detail-share">링크 복사 {icon('external')}</button></div></div></dialog><dialog id="player-dialog" aria-labelledby="player-title"><div class="player-header"><div><p class="section-eyebrow">DRA9ON CINEMA · NOW PLAYING</p><h2 id="player-title"></h2></div><button class="icon-button" id="player-close" aria-label="영상 닫기">{icon('close')}</button></div><div id="player-mount"></div><div class="player-footer"><a id="player-next">다음 작품 {icon('arrow')}</a></div></dialog><div class="toast" id="toast" role="status" aria-live="polite"></div>'''
schema={'@context':'https://schema.org','@type':'ProfilePage','name':'DRA9ON CINEMA — 낙하 707 · FALL 707 영상 포트폴리오','url':origin+'/','mainEntity':{'@type':'Organization','name':'DRA9ON CINEMA','alternateName':['드래곤시네마','드래곤 시네마'],'description':'AI로 세계관을 실사화하는 크리에이터. 낙하707: 리부트(FALL 707: REBOOT)와 오리지널 AI 영화 제작.','url':origin+'/','sameAs':['https://www.youtube.com/@dra9oncinema']}}
schema['about'] = {'@type':'CreativeWorkSeries','name':'FALL 707: REBOOT','alternateName':['낙하707','낙하 707','FALL 707'],'genre':['밀리터리','판타지','사극','오컬트'],'description':'현대 특수부대와 조선 시대가 만나는 밀리터리 판타지·사극 AI 영화.'}
latest=latest_episode(works);first=s1[0]
latest_label=f'S{latest["season"]} EP.{latest["episode"]:02}'
season_range=f'시즌 {min(season_numbers)}–{max(season_numbers)}'
season_filters='<button class="filter" data-category="inspector" aria-pressed="false">낙하: 감찰관</button>'+('<button class="filter" data-category="spinoff" aria-pressed="false">외전</button>' if any(v['category']=='spinoff' for v in works) else '')+''.join(f'<button class="filter" data-category="s{season}" aria-pressed="false">시즌 {season}</button>' for season in reversed(season_numbers))
main=f'''<body data-page="home">{header(True)}<main id="main"><section class="hero" aria-labelledby="hero-title" id="hero"><img class="hero-image" src="{latest['image']}" width="1280" height="720" alt="FALL 707 REBOOT 시즌 3 — 민 대위" fetchpriority="high" decoding="async"><div class="hero-shade"></div><div class="hero-content"><p class="eyebrow"><span class="original-mark">D9</span> DRA9ON CINEMA ORIGINAL</p><p class="hero-kicker">FALL 707 · S3 EP.01</p><h1 id="hero-title"><span class="hero-korean">FALL</span><span class="hero-number">707</span></h1><p class="hero-english">FALL 707 : REBOOT</p><p class="hero-tagline">열지 말라던 문…<br>그녀는 들어갔다.</p><p class="hero-description">{esc(latest['summary'])}</p><div class="hero-buttons"><a class="button button-white hero-start" href="{first['path']}">{icon('play')}1화부터 보기</a><a class="button button-glass hero-feature-link" href="{latest['path']}">최신 에피소드</a></div><p class="hero-subscribe"><a href="https://www.youtube.com/@dra9oncinema?sub_confirmation=1" target="_blank" rel="noopener noreferrer">YouTube 구독 ↗</a></p><div class="hero-meta"><span>2026</span><span>시즌 1–3</span><span>AI ORIGINAL SERIES</span></div></div><div class="new-episode"><span class="live-label">NOW STREAMING</span><strong>S3 EP.01</strong><span>FALL 707: REBOOT</span></div><div class="hero-bottom"><span>INDEPENDENT VISION. CINEMATIC STORIES.</span><span>01 — SELECTED SERIES</span></div></section><div class="catalog" id="catalog"><div class="filters" aria-label="작품 분류"><button class="filter active" data-category="all" aria-pressed="true">전체 작품</button><button class="filter" data-category="s3" aria-pressed="false">시즌 3</button><button class="filter" data-category="s2" aria-pressed="false">시즌 2</button><button class="filter" data-category="s1" aria-pressed="false">시즌 1</button><button class="filter" data-category="full" aria-pressed="false">몰아보기</button><button class="filter" data-category="original" aria-pressed="false">오리지널</button><button class="filter" data-category="ost" aria-pressed="false">OST</button><button class="filter saved-filter" data-category="saved" aria-pressed="false">찜한 작품</button><span class="filter-caption">{len(works):02} FILMS & EPISODES</span></div><div id="home-rows">'''
main=main.replace('alt="FALL 707 REBOOT 시즌 3 — 민 대위"','alt="'+esc(latest['name'])+' 공식 썸네일"',1)
main=main.replace('FALL 707 · S3 EP.01','FALL 707 · '+latest_label,1).replace('<strong>S3 EP.01</strong>','<strong>'+latest_label+'</strong>',1)
main=main.replace('열지 말라던 문…<br>그녀는 들어갔다.',esc(latest['name']),1).replace('<span>시즌 1–3</span>','<span>'+season_range+'</span>',1)
main=re.sub(r'<button class="filter" data-category="s3".*?<button class="filter" data-category="full"',season_filters+'<button class="filter" data-category="full"',main,count=1)
main=re.sub(r'<button class="filter" data-category="(?:full|original|ost)"[^>]*>.*?</button>','',main)
main=main.replace(f'{len(works):02} FILMS & EPISODES',f'{len(home_works):02} FILMS & EPISODES')
newest=sorted(home_works,key=lambda v:v.get('uploadDate') or '',reverse=True)[:3]
main+='<aside class="world-home-entry"><div><p class="section-eyebrow">FALL 707 / THE WORLD</p><p>처음 보는 분께. FALL 707 세계관과 인물 관계부터 살펴보세요.</p></div><a class="text-button" href="/fall-707/world/">FALL 707 세계관 살펴보기 →</a></aside>'
main+=shelf('latest-episodes','최신 회차','LATEST EPISODES',newest)
inspectors=sorted([v for v in home_works if v['category']=='inspector'],key=inspector_listing_order)
if inspectors:main+=shelf('inspector','낙하: 감찰관','FALL: THE INSPECTOR',inspectors)
spinoffs=sorted([v for v in home_works if v['category']=='spinoff'],key=lambda v:v['episode'])
if spinoffs:main+=shelf('spinoffs','FALL 707 · 외전','BEFORE THE FALL',spinoffs)
for season in reversed(season_numbers):
 shelf_id='episodes' if season==latest['season'] else {1:'season-one',2:'season-two'}.get(season,f'season-{season}')
 title='모든 이야기의 시작, 시즌 1' if season==1 else f'FALL 707 · 시즌 {season}'
 subtitle={2:'THE STORY CONTINUES',3:'THE FORBIDDEN DOOR'}.get(season,'FALL 707 : REBOOT')
 main+=shelf(shelf_id,title,subtitle,[v for v in season_works[season] if v['homeEpisode']])
# Other collections remain available through the existing public links page.
main+='<aside id="originals" class="world-home-entry"><a class="text-button" href="/links/">전체 작품 링크 →</a></aside>'
main+='</div><section id="browse-results" hidden aria-labelledby="browse-title"><h1 id="browse-title"></h1><p id="result-count" aria-live="polite"></p><div class="results-grid" id="results-grid"></div><div class="empty-state" id="empty-state" hidden><h2>아직 작품이 없어요.</h2><p>다른 검색어를 입력하거나 보고 싶은 작품의 + 버튼을 눌러주세요.</p><button class="button button-white" id="reset-browse">전체 작품 보기</button></div></section></div>'
main+=home_teaser()+teaser()+tutorial_teaser(limit=3)+render_collaboration(icon)
about_paragraphs=''.join(f'<p>{esc(text)}</p>' for text in ABOUT_PARAGRAPHS['ko'])
main+=f'<section class="about-section" id="about"><div class="about-copy"><p class="section-eyebrow">BEHIND THE FRAME</p><h2>상상을, 장면으로.<br><span>이야기를, 세계관으로.</span></h2>{about_paragraphs}<div class="about-tags"><span>AI FILMMAKING</span><span>WORLD BUILDING</span><span>VISUAL STORYTELLING</span></div><div class="about-links"><a class="text-button" href="https://www.youtube.com/@dra9oncinema" target="_blank" rel="noopener noreferrer">채널에서 더 보기 {icon("external")}</a></div></div></section></main>{footer()}{dialogs}</body></html>'
main=main.replace('<div class="about-links">','<div class="about-links"><a class="text-button press-kit-link" href="/press/">Press Kit</a>',1)
(out/'index.html').write_text(head('드래곤시네마 DRA9ON CINEMA | 낙하 707 · FALL 707','드래곤시네마의 〈낙하 707: 리부트〉(낙하707, FALL 707). 현대 특수부대와 조선 시대가 만나는 밀리터리 판타지·사극 AI 영화. 시즌 1·2·3과 풀버전을 감상하세요.',schema=schema)+main,encoding='utf-8')
paths=['/']
for v in works:
 seq=inspector_sequence(works,v) if v['category']=='inspector' else sorted([w for w in works if w['category']==v['category']],key=lambda w:(w['episode'],w.get('part',0))) if re.fullmatch(r's\d+',v['category']) or v['category']=='spinoff' else [w for w in works if w['category']==v['category']]
 pos=seq.index(v);next_season=season_works.get(v['season']+1,[]) if re.fullmatch(r's[1-9][0-9]*',v['category']) else []
 nextv=seq[pos+1] if pos+1<len(seq) else next_season[0] if next_season else None
 if v['id']=='sFw17ZPE42A' and s3:nextv=s3[0]
 page_title=f'{"낙하 707 리부트 · FALL 707 " if v["season"] else ""}{v["label"]} {v["name"]} | DRA9ON CINEMA'
 schema={'@context':'https://schema.org','@type':'VideoObject','name':v['title'],'description':v['summary'],'thumbnailUrl':[origin+v['image']],'embedUrl':f'https://www.youtube-nocookie.com/embed/{v["id"]}','url':origin+v['path'],'creator':{'@type':'Organization','name':'DRA9ON CINEMA','sameAs':'https://www.youtube.com/@dra9oncinema'}}
 if v.get('uploadDate'):schema['uploadDate']=v['uploadDate']
 if v.get('seconds'):schema['duration']=f'PT{v["seconds"]}S'
 body=f'<body class="watch-page" data-page="watch" data-id="{v["id"]}">{header()}<main id="main" class="watch-main"><nav class="breadcrumb" aria-label="경로"><a href="/">DRA9ON CINEMA</a><span>/</span><a href="/{"#inspector" if v["category"]=="inspector" else "#spinoffs" if v["category"]=="spinoff" else "#episodes" if v["season"] else "#originals"}">{"낙하: 감찰관" if v["category"]=="inspector" else "FALL 707 · 외전" if v["category"]=="spinoff" else "FALL 707 REBOOT" if v["season"] else "오리지널 작품"}</a><span>/</span><span>{v["label"]}</span></nav><div class="watch-layout"><div class="watch-primary"><div class="watch-screen"><iframe src="https://www.youtube-nocookie.com/embed/{v["id"]}?rel=0&amp;playsinline=1&amp;enablejsapi=1&amp;origin={esc(origin)}" title="{esc(v["title"])}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div><div class="watch-heading"><div><p class="section-eyebrow">{v["label"]} · {v["duration"] or ""}</p><h1>{esc(v["name"])}</h1></div><button class="save-button" data-save="{v["id"]}" aria-label="{esc(v["name"])} 찜하기" aria-pressed="false">{icon("plus")}찜하기</button></div><p class="watch-description">{esc(v["summary"])}</p><div class="watch-meta"><span>DRA9ON CINEMA</span><span>{esc((v.get("uploadDate") or "")[:10])}</span><span>{v["duration"] or ""}</span></div><div class="watch-actions">{subscribe_button()}<a class="text-button" href="https://www.youtube.com/watch?v={v["id"]}" target="_blank" rel="noopener noreferrer">YouTube에서 보기 {icon("external")}</a><button class="text-button" data-share="{v["id"]}">이 작품 공유하기 {icon("external")}</button></div><p class="playback-hint">플레이어에서 재생이 제한되면 ‘YouTube에서 보기’를 눌러주세요.</p>'
 body+=episode_extras(v,icon)
 if nextv:body+=f'<a class="next-episode" href="{nextv["path"]}"><img src="{nextv["image"]}" alt="" width="160" height="90"><div><p class="section-eyebrow">다음 이야기 · {nextv["label"]}</p><h2>{esc(nextv["name"])}</h2></div>{icon("arrow")}</a>'
 body+='</div><aside class="watch-episodes" aria-label="관련 작품"><h2>'+('에피소드' if v['season'] else '다른 작품')+'</h2>'
 for sibling in seq:
  current=' aria-current="page"' if sibling==v else ''
  body+=f'<a href="{sibling["path"]}" class="episode-item{" active" if sibling==v else ""}"{current}><img src="{sibling["image"]}" alt="" width="160" height="90" loading="lazy" decoding="async"><div><span>{sibling["label"]} · {sibling["duration"] or ""}</span><strong>{esc(sibling["name"])}</strong></div></a>'
 body+=f'</aside></div></main>{footer()}<div class="toast" id="toast" role="status" aria-live="polite"></div></body></html>'
 folder=out/v['path'].strip('/');folder.mkdir(parents=True,exist_ok=True);(folder/'index.html').write_text(head(page_title,('낙하707: 리부트. ' if v['season'] else '')+v['summary'][:170],v['path'],schema)+body,encoding='utf-8');paths.append(v['path'])
(out/'robots.txt').write_text(render_robots(origin),encoding='utf-8')
(out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{esc(origin+p)}</loc></url>' for p in paths)+'</urlset>',encoding='utf-8')
(out/'404.html').write_text(head('페이지를 찾을 수 없습니다 | DRA9ON CINEMA','홈에서 다른 작품을 만나보세요.')+f'<body class="watch-page">{header()}<main class="not-found"><p class="section-eyebrow">404 · SCENE NOT FOUND</p><h1>이 장면은 찾을 수 없어요.</h1><a href="/" class="button button-white">작품 둘러보기</a></main>{footer()}</body></html>',encoding='utf-8')
print(json.dumps({'works':len(works),'pages':len(paths),'seasons':{str(season):len(items) for season,items in season_works.items()},'origin':origin}))

from localization import localize_site
from link_page import build_links
build_links(out, origin, works, head, icon)
from privacy_page import build_privacy
build_privacy(out, origin, head, header, footer)
from terms_page import build_terms
build_terms(out, origin, head, header, footer)
build_notes(out, origin, head, header, footer)
build_sticker_page(out, origin, head, header, footer)
build_tutorials(out, origin, head, header, footer)
build_questions(out, origin, head, header, footer)
from presskit import build_press
build_press(out, origin, works, data, head, header, footer)
from international import build_series_index, build_languages
build_series_index(out,origin,works,head,header,footer)
from world import build_world
build_world(out,origin,head,header,footer)
localize_site(out, works, origin, base_path)
build_languages(out,origin,works,data,head,header,footer,base_path)
from lighting_tutorial import build_all as build_lighting_all
build_lighting_all(out,origin,head,header,footer,base_path)
from importlib.util import find_spec
if find_spec('notes_update') is not None:
 from notes_update import build as build_notes_update
 build_notes_update(out,origin,head,base_path)
from notes_workflow import build as build_notes_workflow
build_notes_workflow(out,origin,base_path)
from lounge import build as build_lounge
build_lounge(out,origin,works,head,base_path)
from actors import build as build_actors
build_actors(out,origin,works,head,base_path)
from international import update_language_links
from series_categories import build_categories
build_categories(out,origin,base_path)
from inspector_notes import build_inspector_notes, inject_journal_offer
build_inspector_notes(out,origin,head,header,footer,base_path)
from storefront import build_storefront
build_storefront(out,origin,head,header,footer,base_path)
from drama_making import build_drama_guide
build_drama_guide(out,origin,head,header,footer,base_path)
from lecture import build_lecture
build_lecture(out,origin,head,header,footer,base_path)
from ost import build_ost
build_ost(out, origin, head, header, footer, base_path)
update_language_links(out,origin,works,base_path)
# Public ownership proof for the owner's Google and Naver webmaster properties.
verification_tag = (
 '<meta name="google-site-verification" content="PYrvbyrAOQQDNSZzhI9SdsjlhtRdl0l_tHM6tUelxnU">'
 '<meta name="naver-site-verification" content="f8539e272fb651d0f1d9c63533879922377ddd47">'
)
for homepage in ('index.html', 'en/index.html'):
 page = out / homepage
 document = page.read_text(encoding='utf-8')
 page.write_text(document.replace('</head>', verification_tag + '</head>', 1), encoding='utf-8')
print('Built public routes in Korean, English, Japanese and Spanish with versioned assets.')

(out / '.nojekyll').touch()

# RSS feed for Naver and feed readers, updated from the published episode catalog.
from xml.etree import ElementTree as ET
from datetime import datetime, timezone
from email.utils import format_datetime
rss = ET.Element('rss', version='2.0')
channel = ET.SubElement(rss, 'channel')
for key, value in [('title', 'DRA9ON CINEMA'), ('link', origin + '/'), ('description', 'DRA9ON CINEMA original films and FALL 707 episodes'), ('language', 'ko')]:
 ET.SubElement(channel, key).text = value
for work in sorted(works, key=lambda v: v.get('uploadDate') or '', reverse=True):
 item = ET.SubElement(channel, 'item')
 ET.SubElement(item, 'title').text = work['title']
 url = origin + work['path']
 ET.SubElement(item, 'link').text = url
 ET.SubElement(item, 'guid', isPermaLink='true').text = url
 ET.SubElement(item, 'description').text = '<p><img src="' + origin + work['image'] + '" alt="' + esc(work['name']) + '"></p><p>' + esc(work['summary']) + '</p>'
 date = work.get('uploadDate') or ''
 if date:
  ET.SubElement(item, 'pubDate').text = format_datetime(datetime.fromisoformat(date))
ET.indent(rss)
ET.ElementTree(rss).write(out / 'rss.xml', encoding='utf-8', xml_declaration=True)
for homepage in ('index.html', 'en/index.html'):
 page = out / homepage
 document = page.read_text(encoding='utf-8')
 page.write_text(document.replace('</head>', '<link rel="alternate" type="application/rss+xml" title="DRA9ON CINEMA" href="' + origin + '/rss.xml"></head>', 1), encoding='utf-8')

# External media preferences are independent of cookie-free numeric analytics.
from hashlib import sha256
consent_version = sha256((out/'consent.js').read_bytes() + (out/'consent.css').read_bytes()).hexdigest()[:12]
for page in out.rglob('*.html'):
 document=page.read_text(encoding='utf-8')
 language=page.relative_to(out).parts[0]
 en=language in ('en','ja','es')
 privacy_url=base_path+('/en' if en else '')+'/privacy/'
 terms_url=base_path+('/en' if en else '')+'/terms/'
 labels=['Terms of use','Privacy policy','External media settings'] if en else ['이용약관','개인정보처리방침','외부 콘텐츠 설정']
 if language in ('ja','es'):
  from international_content import text
  labels=[text(label,language) for label in labels]
 controls=f'<div class="privacy-controls"><a href="{terms_url}">{labels[0]}</a><a href="{privacy_url}">{labels[1]}</a><button type="button" data-cookie-settings>{labels[2]}</button></div>'
 assets=f'<link rel="stylesheet" href="{base_path}/consent.css?v={consent_version}"><script src="{base_path}/consent.js?v={consent_version}" defer></script>'
 document=document.replace('</head>',assets+'</head>',1).replace('</body>',controls+'</body>',1)
 page.write_text(document,encoding='utf-8')

# The public visit ledger is added after translation, with its own hashed assets.
# Site visit totals are owner-only; public collection continues without a widget.
from tutorial_catalog import inject_catalog
inject_catalog(out,base_path)
from tutorial_images import inject_images
inject_images(out,base_path)
from tutorial_metrics import inject_metrics
analytics_configuration=inject_metrics(out,base_path)
from youtube_site import inject_youtube_counts
inject_youtube_counts(out,works,data,base_path)
from continue_watching import inject_continue_watching
inject_continue_watching(out,base_path)

# Scheduled episodes ship as announcement pages; the browser unlocks at releaseAt.
from datetime import datetime,timezone
release_version = sha256((out/'release.js').read_bytes()).hexdigest()[:12]
for page in out.rglob('*.html'):
 document=page.read_text(encoding='utf-8')
 english=page.relative_to(out).parts[0]=='en'
 for work in works:
  if not work.get('releaseAt') or datetime.fromisoformat(work['releaseAt'].replace('Z','+00:00'))<=datetime.now(timezone.utc):continue
  if f'data-id="{work["id"]}"' in document:
   document=re.sub(r'<iframe src="([^"]+)"',r'<iframe hidden data-release-src="\1"',document,count=1)
   label='Premieres October 2, 18:10 KST (09:10 UTC)' if english else '10월 2일 오후 6시 10분 공개 (한국 시간)'
   document=document.replace('<div class="watch-screen">','<div class="watch-screen"><div class="release-notice" role="status"><p>FALL 707 · S2 EP.06</p><h2>'+label+'</h2><p>'+('Playback opens automatically at the scheduled time.' if english else '공개 시각이 되면 재생 화면이 자동으로 열립니다.')+'</p></div>',1)
 document=re.sub(r'(<script[^>]+src="[^"]*/?portfolio(?:\.[a-f0-9]+)?\.js[^>]*>)',lambda m:'<script src="'+base_path+'/release.js?v='+release_version+'" defer></script>'+m.group(1),document,count=1)
 page.write_text(document,encoding='utf-8')

# Keep the four home pages small before final CSP hashes are computed.
from home_layout import simplify_home_links,contain_hero_media
for home_path in ("index.html", "en/index.html", "ja/index.html", "es/index.html"):
 page=out/home_path
 page.write_text(contain_hero_media(simplify_home_links(page.read_text(encoding="utf-8"))),encoding="utf-8")

from hero_rotation import inject as inject_work_hero
inject_work_hero(out,base_path)

# Prevent third-party requests before the visitor chooses a media/service.
for page in out.rglob('*.html'):
 document=page.read_text(encoding='utf-8')
 document=re.sub(r'(<iframe\b[^>]*?)\ssrc="([^"]+)"',r'\1 data-external-src="\2"',document,flags=re.I)
 document=re.sub(r'(<script\b[^>]*?)\ssrc="([^"]*(?:/community\.js|/library\.js)[^"]*)"',r'\1 data-service-src="\2"',document,flags=re.I)
 page.write_text(document,encoding='utf-8')

from cinema_interactions import inject_cinema_interactions
inject_cinema_interactions(out,base_path)

inject_journal_offer(out,base_path)

from seo import optimize as optimize_seo
optimize_seo(out)

from social_cards import build_social_cards
build_social_cards(out,origin,base_path,works=works)

from performance import optimize as optimize_performance
optimize_performance(out,base_path)

from pwa import build_pwa
build_pwa(out,origin,works,base_path)

# GitHub Pages does not support custom response headers. Apply the supported
# CSP directives in HTML, before any resources; frame-ancestors needs a header.
import base64
import re
for page in out.rglob('*.html'):
 document=page.read_text(encoding='utf-8')
 inline_hashes=[]
 for attrs, code in re.findall(r'<script\b([^>]*)>(.*?)</script>',document,re.S|re.I):
  if not re.search(r'\bsrc\s*=',attrs,re.I):
   inline_hashes.append("'sha256-"+base64.b64encode(sha256(code.encode('utf-8')).digest()).decode('ascii')+"'")
 # Firebase popup sign-in loads Google's iframe transport dynamically.
 # Keep these additional origins limited to the private library shell.
 private_library = page.relative_to(out).as_posix() in ['library/index.html','questions/index.html','en/questions/index.html','lounge/index.html','en/lounge/index.html','ja/lounge/index.html','es/lounge/index.html']
 auth_scripts = " https://apis.google.com" if private_library else ""
 auth_connections = " https://dra9on-cinema-stats.firebaseapp.com" if private_library else ""
 # Owner-only API reads are functional library requests, independent of analytics collection.
 private_connections = " https://dra9on-tutorial-metrics.tutorial-metrics.workers.dev" if page.relative_to(out).as_posix()=='library/index.html' else ""
 # This article alone embeds the owner's supplied Instagram Reel. Keep the
 # permitted frame URL exact; no Instagram script or connection origins.
 newtake_article = page.relative_to(out).as_posix() in ['tutorials/claude-mcp-newtake/index.html','en/tutorials/claude-mcp-newtake/index.html']
 instagram_frame = " https://www.instagram.com/reel/DelRHYDunY-/embed/" if newtake_article else ""
 actor_inquiry = bool(re.fullmatch(r'(?:en/|ja/|es/)?actors/(?:min-seoa|yeonhwa|yuna|haseul)/index.html',page.relative_to(out).as_posix()))
 casting_scripts = ' https://challenges.cloudflare.com' if actor_inquiry or page.relative_to(out).as_posix()=='lecture/index.html' else ''
 casting_connections = ' https://dra9on-casting.tutorial-metrics.workers.dev' if casting_scripts else ''
 policy="; ".join([
  "default-src 'self'",
  "worker-src 'self'", "manifest-src 'self'",
  "script-src 'self' https://www.gstatic.com/firebasejs/ https://www.gstatic.com/recaptcha/ https://www.google.com/recaptcha/ https://www.youtube.com"+(" https://static.cloudflareinsights.com" if analytics_configuration['cloudflareEnabled'] else "")+" "+' '.join(inline_hashes)+auth_scripts+casting_scripts,
  "script-src-attr 'none'",
  "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
  "font-src 'self' https://fonts.gstatic.com",
  "img-src 'self' data: https:",
  "media-src 'self' blob:" if page.relative_to(out).as_posix()=='ost/index.html' else "media-src 'self'",
  "connect-src 'self' https://dra9on-episode-push.tutorial-metrics.workers.dev https://content-firebaseappcheck.googleapis.com https://firebaseappcheck.googleapis.com https://www.google.com/recaptcha/ https://firestore.googleapis.com https://identitytoolkit.googleapis.com https://securetoken.googleapis.com https://firebaseinstallations.googleapis.com"+auth_connections+private_connections+casting_connections+(" https://cloudflareinsights.com" if analytics_configuration['cloudflareEnabled'] else "")+(" "+analytics_configuration['metricsEndpoint'] if analytics_configuration['metricsEndpoint'] else ""),
  "frame-src https://www.google.com/recaptcha/ https://recaptcha.google.com/recaptcha/ https://www.youtube-nocookie.com https://www.youtube.com https://dra9on-cinema-stats.firebaseapp.com"+instagram_frame+casting_scripts,
  "object-src 'none'", "base-uri 'none'", "form-action 'none'",
  "upgrade-insecure-requests"
 ])
 marker='<meta charset="utf-8">'
 assert marker in document, f'Missing charset: {page}'
 document=document.replace(marker,marker+'<meta http-equiv="Content-Security-Policy" content="'+esc(policy)+'">',1)
 page.write_text(document,encoding='utf-8')

# Only public tutorial HTML feeds the owner workspace reference index.
from tutorial_references import build_reference_index
build_reference_index(out, origin)

