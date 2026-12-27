"""The public build never reads local review data or audio originals."""
import re,hashlib,json
from pathlib import Path
import xml.etree.ElementTree as ET
def build_ost(out,origin,head,header,footer,base_path):
    title='OST | DRA9ON CINEMA'
    start=head(title,'FALL 707과 낙하: 감찰관의 오리지널 사운드트랙과 곡별 가사를 만나보세요.','/ost/',{'@context':'https://schema.org','@type':'CollectionPage','name':title,'url':origin+'/ost/'}).replace('content="video.episode"','content="website"')
    v=hashlib.sha256(b''.join((out/('ost.'+ext)).read_bytes() for ext in ('js','css'))).hexdigest()[:12]
    start=start.replace('</head>',f'<link rel="stylesheet" href="/ost.css?v={v}"><script defer src="/ost.js?v={v}"></script></head>')
    body='''<main id="main" class="ost-main">
    <div id="os-view" tabindex="-1"><div class="os-hero"><img alt="" src="/assets/hero/inspector-ep1-poster.463f8bb2cd2e.jpg"><div class="os-head"><h1>OST</h1><p role="status">음원 목록을 불러오고 있습니다.</p></div></div></div>
    <p id="os-notice" role="status" aria-live="polite"></p>
    <p class="os-rights">음원의 무단 복제와 재배포를 금합니다</p>
    </main>
    <audio preload="none" id="os-audio" playsinline></audio>
    <section id="os-player" hidden aria-label="음악 재생기"></section>
    <dialog id="os-list" aria-label="재생 목록"></dialog>'''
    doc=start+'<body class="ost-page">'+header()+body+footer()+'</body></html>'
    if base_path:doc=re.sub(r'(href|src)="/(?!/)',lambda m:m[1]+'="'+base_path+'/',doc)
    d=out/'ost';d.mkdir(exist_ok=True)
    (d/'index.html').write_text(doc,encoding='utf8')
    catalog=Path(__file__).with_name('ost-catalog.json').read_text(encoding='utf8')
    rows=json.loads(catalog)
    if not rows or len({r['id'] for r in rows})!=len(rows) or any(
        set(r)!=set('id title album lyrics duration added'.split()) or
        not re.fullmatch(r't[0-9]+',r['id']) or r['album'] not in ('707','inspector')
        for r in rows):
        raise ValueError('Invalid OST catalog')
    (d/'catalog.json').write_text(catalog,encoding='utf8')

    ns='{http://www.sitemaps.org/schemas/sitemap/0.9}'
    tree=ET.parse(out/'sitemap.xml')
    if origin+'/ost/' not in {node.text for node in tree.iter(ns+'loc')}:
        ET.SubElement(ET.SubElement(tree.getroot(),ns+'url'),ns+'loc').text=origin+'/ost/'
        tree.write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True)
