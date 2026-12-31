"""Fan lounge layout. No sample posts or external resources."""
from html import escape
from inspector_guide import INSPECTOR, SERIES
from hashlib import sha256
from pathlib import Path
import re

ICONS = {
    "left": "M15 5l-7 7 7 7",
    "right": "M9 5l7 7-7 7",
    "close": "M6 6l12 12M6 18L18 6",
    "arrow": "M3 12h18m-7-7 7 7-7 7",
    "home": "M3 10L12 3l9 7v11h-6v-7H9v7H3Z",
    "install": "M12 2v13m-5-5 5 5 5-5M4 15v5h16v-5",
    "pen": "M4 16L17 3a2 2 0 013 3L7 19l-4 1 1-4Zm10-10 4 4",
    "horn": "M3 10h5l12-5v14L8 14H3ZM6 14l1 6h3l-1-5",
    "play": "M8 5l11 7-11 7Z",
    "chat": "M5 4h14a2 2 0 012 2v10a2 2 0 01-2 2H9l-5 3v-3a2 2 0 01-1-2V6a2 2 0 012-2Z",
    "music": "M9 17V5l12-2v12M9 17a3 3 0 11-6 0 3 3 0 016 0m12-2a3 3 0 11-6 0 3 3 0 016 0",
    "profile": "M16 7a4 4 0 11-8 0 4 4 0 018 0M4 21a8 7 0 0116 0Z",
    "film": "M3 5h18v14H3ZM7 5v14M17 5v14M3 10h4m10 0h4M3 14h4m10 0h4"
}

def icon(name):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[name]}"/></svg>'


def arrange(board, events, lang, prefix, out):
    board_version = sha256((Path(__file__).parent/'site-assets/community.js').read_bytes()).hexdigest()[:12]
    def tr(text):
        return escape(text.split('|')[('ko','en','ja','es').index(lang)])

    def still(slug):
        matches = list((out/'assets/hero').glob(slug+'-poster.*.jpg'))
        if len(matches) != 1:
            raise ValueError('Expected a unique poster for '+slug)
        return '/assets/hero/'+matches[0].name

    lounge = tr('팬 라운지|Fan Lounge|ファンラウンジ|Foro')
    fan = tr('팬 게시판|Fan board|ファン掲示板|Fans')
    qa = tr('질문 답변|Q&A|質問と回答|Preguntas')
    news = tr('공지·이벤트|News & events|お知らせ・イベント|Novedades')
    cast = tr('인물 도감|Characters|人物図鑑|Personajes')
    install = tr('홈 화면에 추가|Install app|ホーム画面に追加|Instalar app')
    close = tr('닫기|Close|閉じる|Cerrar')
    people = prefix+'/fall-707/characters/'
    shots = [
        ('inspector-ep1', '민서아에게 딱 한마디를/건넬 수 있다면?|What would you say/to Min Seo-a?|ミン・ソアに一言だけ/伝えるなら？|¿Qué le dirías/a Min Seo-a?'),
        ('s3-ep4-part2', '민 대위의 어떤 순간을/다시 보고 싶나요?|Which Captain Min scene/would you watch again?|ミン大尉のどの場面を/もう一度見たいですか？|¿Qué escena de la capitana Min/volverías a ver?'),
        ('s3-ep5-part2', '다음 외전의 주인공은/누구였으면 하나요?|Who should star in/the next spin-off?|次の外伝の主人公は/誰がいいですか？|¿Quién debería protagonizar/la próxima historia?')
    ]
    slides = ''
    for i,(slug,q) in enumerate(shots):
        flag = 'hidden' if i else ''
        loading = 'loading="lazy"' if i else 'fetchpriority="high"'
        slides += f'<div class="fl-slide" {flag}><img src="{still(slug)}" alt="" {loading}><h1>{tr(q).replace("/", "<br>")}</h1></div>'
    hero = f"""
    <section class="fl-hero">
      <div class="fl-wrap fl-lead">
        <button type="button" class="fl-install" data-install>{icon('install')}{install}</button>
        <p class="fl-label">FAN LOUNGE　/　{tr('이번 주 질문|Question of the week|今週の質問|Pregunta semanal')}</p>
        <div aria-live="polite">{slides}</div>
        <div class="fl-actions">
          <a href="#ask" id="fl-answer">{icon('pen')}{tr('한마디 남기기|Join in|ひとこと書く|Participar')}</a>
          <div class="fl-pager"><span id="fl-number">01</span> / 03
            <button type="button" data-step="-1" aria-label="{tr('이전 질문|Previous question|前の質問|Anterior')}">{icon('left')}</button>
            <button type="button" data-step="1" aria-label="{tr('다음 질문|Next question|次の質問|Siguiente')}">{icon('right')}</button>
          </div>
        </div>
      </div>
    </section>
    <div class="fl-wrap">
      <a class="fl-news" href="/ost/"><b>{icon('horn')}{tr('공지|News|お知らせ|Aviso')}</b>
        <span id="hub-official">{tr('두 작품의 OST 44곡을 한곳에서 만나보세요|Explore 44 tracks from both series|両作品のOST全44曲を聴こう|Descubre 44 temas de las dos series')}</span>{icon('right')}</a>
    """
    tabs = ''.join(f'<a href="#{key}" id="{key}" data-feed="{key}">{label}</a>' for key,label in
                   [('latest',tr('전체|All|すべて|Todo')),('news',news),('fans',fan),('questions',qa)])
    heading = f"""<div class="fl-title"><h2 id="posts-heading">{lounge}</h2>
      <a href="#ask" id="fl-write">{icon('pen')}{tr('글쓰기|Write|投稿|Escribir')}</a></div>
      <nav class="fl-tabs" aria-label="{lounge}">{tabs}</nav>"""
    chooser = f"""<label for="hub-kind">{tr('게시판|Board|掲示板|Sección')}</label>
       <select id="hub-kind"><option value="qa">{qa}</option><option value="fan">{fan}</option></select>"""
    backup = f"""<button class="button button-glass" type="button" id="hub-backup">{tr('글·답변·보관함 백업|Export posts, replies and archive|投稿・回答・保管庫を書き出す|Exportar publicaciones, respuestas y archivo')}</button><p role="status" id="hub-export-state"></p>"""
    board = board.replace('<form id="board-form">','<form id="board-form">'+chooser)
    board = board.replace('id="board-owner-panel" hidden>', 'id="board-owner-panel" hidden>'+backup)
    board, owner = board.split('<section class="qna-panel">',1)
    owner = '<details class="fl-admin"><summary>'+owner.split('</h2>')[0][4:]+'</summary><section class="qna-panel">'+owner.split('</h2>',1)[1]+'</details>'
    events = re.sub(r'<p class="section-eyebrow">.*?</p>', '', events, count=1)
    poster = still('01-s3ep3')
    rail = f"""
    <aside class="fl-side">
      <h2>{tr('작품 더 보기|Explore|作品をもっと見る|Explorar')}</h2>
      <a class="fl-record" href="/ost/#track/t478"><span>LOUNGE OST</span>
        <h3>{tr('끝까지 함께|Together to the End|最後まで一緒に|Juntos hasta el final')}</h3><p>{tr('낙하: 감찰관|FALL · The Inspector|落下 · 監察官|FALL · El inspector')}</p>
        <strong>{icon('play')}{tr('OST 듣기|Listen|OSTを聴く|Escuchar')}</strong>
        <div class="fl-lp"><img alt="" loading="lazy" src="/ost-sleeves/t478.webp"></div></a>
      <section id="characters" class="fl-guides" aria-label="{cast}">
        <a class="fl-cast" href="{people}"><img src="{poster}" alt="" loading="lazy">
          <span>{cast}</span><h3>FALL 707 {icon('arrow')}</h3></a>
        <a class="fl-cast fl-inspector" href="{prefix}{INSPECTOR}"><img src="/assets/characters/inspector/min-seoa.webp" alt="" loading="lazy">
          <span>{cast}</span><h3>{SERIES[lang]} {icon('arrow')}</h3></a>
      </section>
      <button type="button" class="fl-add" data-install><img src="/pwa/icon-192.png" alt="">
        <span>{tr('홈 화면에서 바로 열기|Open from your home screen|ホーム画面から開く|Abrir desde el inicio')}
        <small>{tr('앱 설치 방법 보기|Installation guide|インストール方法|Guía de instalación')}</small></span>{icon('right')}</button>
    </aside>"""
    routes = [('home',prefix+'/',tr('홈|Home|ホーム|Inicio')),('film',prefix+'/#originals',tr('작품|Films|作品|Series')),
              ('music','/ost/','OST'),('chat',prefix+'/lounge/',lounge),('profile','#characters',cast)]
    dock = ''.join(f'<a href="{url}"'+(' aria-current="page"' if key=='chat' else '')+f'>{icon(key)}{name}</a>' for key,url,name in routes)
    dialog = f"""<dialog id="fl-guide" aria-labelledby="fl-guide-title"><form method="dialog">
      <button aria-label="{close}">{icon('close')}</button></form><h2 id="fl-guide-title">{install}</h2>
      <p data-guide="ios">{tr('iPhone·iPad에서 Safari로 열고 공유 메뉴에서 ‘홈 화면에 추가’를 선택하세요.|In Safari on iPhone or iPad, tap Share, then Add to Home Screen.|Safariの共有メニューで「ホーム画面に追加」を選びます。|En Safari, toca Compartir y luego Añadir a pantalla de inicio.')}</p>
      <p data-guide="android">{tr('Android에서는 Chrome 메뉴에서 ‘홈 화면에 추가’를 누른 뒤 설치를 선택하세요.|In Chrome on Android, select Add to Home screen and then Install.|Android版Chromeで「ホーム画面に追加」からインストールします。|En Chrome para Android, pulsa Añadir a pantalla de inicio e Instalar.')}</p>
      <p data-guide="desktop">{tr('컴퓨터에서는 Chrome이나 Edge 주소창의 설치 아이콘을 누르세요. 설치 항목이 없으면 북마크로 저장할 수 있어요.|In Chrome or Edge, use the install icon in the address bar. If unavailable, bookmark this page.|ChromeまたはEdgeのアドレスバーからインストールできます。表示されない場合はブックマークしてください。|En Chrome o Edge, usa el icono de instalación. Si no aparece, guarda la página en favoritos.')}</p>
    </dialog>"""
    return f"""<main id="main" class="lounge-main fl-home">{hero}
      <div class="fl-grid"><div class="fl-feed">{heading}{board}{events}</div>{rail}</div>{owner}</div>
      <nav class="fl-dock" aria-label="{tr('바로가기|Shortcuts|ショートカット|Accesos')}">{dock}</nav>{dialog}
    </main><script src="/engagement-config.js"></script><script type="module" src="/community.js?v={board_version}"></script>"""
