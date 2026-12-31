"""Separate the two series without moving any existing watch URL."""
from html import escape
import json
import re

COPY = {
 'ko': dict(home='메인', choose='작품별로 둘러보기', open='작품 전체 보기', fall='낙하 707', inspector='낙하: 감찰관', fall_desc='현대의 707 대위가 조선에 떨어졌다. 시즌 1–3, 외전과 OST를 한곳에서.', inspector_desc='계급이 전부인 낯선 나라. 감찰관 민서아의 이야기를 프롤로그부터 순서대로.', full='몰아보기', episodes='본편', prologue='프롤로그', season='시즌', spinoff='외전 · 떨어지기 전', ost='OST', trailer='예고편', world='낙하 707 세계관 살펴보기'),
 'en': dict(home='Home', choose='Explore the series', open='Explore all episodes', fall='FALL 707', inspector='FALL: The Inspector', fall_desc='A modern special-forces captain stranded in Joseon. Seasons 1–3, spin-offs and soundtracks.', inspector_desc='In a strange nation where rank is everything, follow Inspector Min Seo-a from the prologue onward.', full='Full movies', episodes='Episodes', prologue='Prologue', season='Season', spinoff='Spin-offs · Before the Fall', ost='OST', trailer='Trailers', world='Explore the world of FALL 707'),
 'ja': dict(home='ホーム', choose='作品から探す', open='作品一覧を見る', fall='FALL 707', inspector='FALL: The Inspector', fall_desc='現代の特殊部隊大尉が朝鮮時代へ。シーズン1〜3、番外編、OSTをまとめて。', inspector_desc='階級がすべての見知らぬ国。監察官ミン・ソアの物語をプロローグから順番に。', full='一挙上映', episodes='本編', prologue='プロローグ', season='シーズン', spinoff='番外編 · Before the Fall', ost='OST', trailer='予告編', world='FALL 707の世界を見る'),
 'es': dict(home='Inicio', choose='Explora las series', open='Ver todos los episodios', fall='FALL 707', inspector='FALL: The Inspector', fall_desc='Una capitana de fuerzas especiales atrapada en Joseon. Temporadas 1–3, historias paralelas y bandas sonoras.', inspector_desc='En un país donde el rango lo es todo, sigue a la inspectora Min Seo-a desde el prólogo.', full='Películas completas', episodes='Episodios', prologue='Prólogo', season='Temporada', spinoff='Historias paralelas · Before the Fall', ost='OST', trailer='Tráilers', world='Explora el mundo de FALL 707'),
}

def series_key(work):
 if work['category']=='inspector' or '/watch/fall-inspector-' in work['path']:
  return 'inspector'
 if work['category'] in ('full','trailer','spinoff','ost') or re.fullmatch(r's\d+',work['category']):
  return 'fall'
 return None

def card(work):
 return ('<article class="card" data-series-work="'+escape(work['id'])+'"><a class="card-open" href="'+escape(work['path'],quote=True)+'">'
  '<img src="'+escape(work['image'],quote=True)+'" width="1280" height="720" loading="lazy" alt="'+escape(work['name'],quote=True)+'">'
  '<p class="card-label">'+escape(work['label'])+' · '+escape(str(work.get('duration') or ''))+'</p><h3 class="card-name">'+escape(work['name'])+'</h3></a></article>')

def inspector_order(work):
 return work.get('inspectorSeason',1),work['episode']

def inspector_listing_order(work):
 # Show recent seasons first, without reversing the viewing sequence.
 season,episode=inspector_order(work)
 return -season,episode

def inspector_sequence(records,current):
 # A compilation continues with the first episode after its covered range.
 episodes=sorted((w for w in records if w['category']=='inspector' and not w.get('compilationThrough')),key=inspector_order)
 end=current.get('compilationThrough')
 if end:
  return [current]+[w for w in episodes if inspector_order(w)>(current.get('inspectorSeason',1),end)]
 return episodes

def sections(records,key,c):
 ordered=sorted(records,key=lambda w:(w.get('episode',0),w.get('part') or 0))
 if key=='inspector':
  groups=[(c['full'],[w for w in ordered if w['category']=='full' or w.get('compilationThrough')]),
   *((c['season']+' '+str(series),[w for w in ordered if w['category']=='inspector' and w.get('episode',0)>0 and w.get('inspectorSeason',1)==series]) for series in sorted({w.get('inspectorSeason',1) for w in ordered if w['category']=='inspector'},reverse=True)),
   (c['prologue'],[w for w in ordered if w['category']=='inspector' and w.get('episode',0)==0 and not w.get('compilationThrough')])]
 else:
  groups=[(c['full'],[w for w in records if w['category']=='full'])]
  for season in sorted({w['season'] for w in records if re.fullmatch(r's\d+',w['category'])}):
   groups.append((c['season']+' '+str(season),[w for w in ordered if w['category']==f's{season}']))
  groups += [(c[label],[w for w in ordered if w['category']==label]) for label in ('spinoff','ost','trailer')]
 return ''.join('<section class="editorial-section"><h2>'+escape(title)+'</h2><div class="series-grid">'+''.join(card(w) for w in items)+'</div></section>' for title,items in groups if items)

def build_categories(out,origin,base_path=''):
 for lang,c in COPY.items():
  prefix='' if lang=='ko' else '/'+lang
  folder=out/prefix.strip('/')
  records=json.loads((folder/'catalog.js').read_text(encoding='utf-8').split(' = ',1)[1].rstrip(';\n'))
  template=(folder/'fall-707/index.html').read_text(encoding='utf-8')
  cards=[]
  for key,route,poster_id in [('fall','/fall-707/','0I75_YXhMSM'),('inspector','/fall-inspector/','uBMvH7GF5x8')]:
   selected=[w for w in records if series_key(w)==key]
   title=c[key];desc=c[key+'_desc'];url=origin+prefix+route
   poster=next(w for w in selected if w['id']==poster_id)['image']
   top='<header class="editorial-hero"><p class="section-eyebrow">DRA9ON CINEMA / SERIES</p><h1>'+escape(title)+'</h1><p>'+escape(desc)+'</p></header>'
   if key=='fall':top+='<a class="text-button" href="'+base_path+prefix+'/fall-707/world/">'+escape(c['world'])+' →</a>'
   if key=='inspector' and lang=='ko':top+='<a class="text-button" href="'+base_path+'/fall-inspector/production-notes/">스토어에서 1부 제작노트 보기 →</a>'
   main='<main id="main" class="editorial-main" data-series-category="'+key+'"><a class="editorial-back" href="'+base_path+prefix+'/">← '+c['home']+'</a>'+top+sections(selected,key,c)+'</main>'
   doc=re.sub(r'<main\b[\s\S]*?</main>',lambda _:main,template,count=1)
   doc=re.sub(r'<title>.*?</title>',lambda _:'<title>'+escape(title)+' | DRA9ON CINEMA</title>',doc,count=1)
   values={('name','description'):desc,('property','og:title'):title+' | DRA9ON CINEMA',('property','og:description'):desc,('property','og:url'):url,('name','twitter:title'):title+' | DRA9ON CINEMA',('name','twitter:description'):desc}
   for (attr,name),value in values.items():
    doc=re.sub(r'<meta\b[^>]*'+attr+'="'+re.escape(name)+'"[^>]*>',lambda _:'<meta '+attr+'="'+name+'" content="'+escape(value,quote=True)+'">',doc)
   doc=re.sub(r'<link rel="canonical"[^>]*>',lambda _:'<link rel="canonical" href="'+escape(url,quote=True)+'">',doc)
   schema={'@context':'https://schema.org','@type':'CollectionPage','name':title,'description':desc,'url':url}
   doc=re.sub(r'<script type="application/ld\+json">[\s\S]*?</script>',lambda _:'<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('</','<\\/')+'</script>',doc)
   target=folder/route.strip('/')/'index.html';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(doc,encoding='utf-8')
   cards.append('<a class="series-door" href="'+base_path+prefix+route+'"><img src="'+escape(poster,quote=True)+'" width="1280" height="720" alt="" loading="lazy"><div><h3>'+escape(title)+'</h3><p>'+escape(desc)+'</p><span>'+escape(c['open'])+' →</span></div></a>')
  home=folder/'index.html';doc=home.read_text(encoding='utf-8')
  entry='<section class="series-directory" aria-labelledby="series-directory-title"><h2 id="series-directory-title">'+c['choose']+'</h2><div class="series-doors">'+''.join(cards)+'</div></section>'
  assert '<div class="catalog"' in doc
  home.write_text(doc.replace('<div class="catalog"',entry+'<div class="catalog"',1),encoding='utf-8')
 # Keep every header and episode breadcrumb in its own language and series.
 for page in out.rglob('*.html'):
  rel=page.relative_to(out).as_posix();lang=rel.split('/')[0] if rel.startswith(('en/','ja/','es/')) else 'ko';c=COPY[lang];prefix='' if lang=='ko' else '/'+lang
  doc=page.read_text(encoding='utf-8')
  anchor=re.search(r'<a class="nav-link" href="'+re.escape(base_path+prefix)+r'/(?:#episodes|fall-707/)">.*?</a>',doc)
  if anchor:
   menu='<a class="nav-link" href="'+base_path+prefix+'/fall-707/">'+c['fall']+'</a><a class="nav-link" href="'+base_path+prefix+'/fall-inspector/">'+c['inspector']+'</a>'
   doc=doc[:anchor.start()]+menu+doc[anchor.end():]
  if '/watch/' in '/'+rel and ('fall-inspector-' in rel or 'fall-707-' in rel):
   key='inspector' if 'fall-inspector-' in rel else 'fall';route='/fall-inspector/' if key=='inspector' else '/fall-707/'
   def breadcrumb(m):
    return re.sub(r'<a\b[^>]*>.*?</a>',lambda _:'<a href="'+base_path+prefix+route+'">'+c[key]+'</a>',m.group(0),count=1) if lang in ('ja','es') else re.sub(r'<a\b[^>]*href="[^"]*(?:#inspector|#spinoffs|#episodes|#originals)[^"]*"[^>]*>.*?</a>',lambda _:'<a href="'+base_path+prefix+route+'">'+c[key]+'</a>',m.group(0))
   doc=re.sub(r'<nav class="breadcrumb"[^>]*>.*?</nav>',breadcrumb,doc,count=1)
  page.write_text(doc,encoding='utf-8')
