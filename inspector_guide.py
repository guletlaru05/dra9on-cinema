"""Series-specific character guide, using stills from the owner's episode masters."""
from html import escape
from lounge_content import row

INSPECTOR = '/fall-inspector/characters/'
SERIES = row('낙하: 감찰관', 'FALL: The Inspector', '落下：監察官', 'FALL: El inspector')
GUIDE = row('인물 도감','Characters','人物図鑑','Personajes')
INTRO = row('다섯 겹의 성벽으로 나뉜 나라. 감찰관 민서아와 그 곁의 사람들을 만납니다.',
            'Meet Inspector Min Seo-a and the people of a nation divided by five walls.',
            '五重の壁に隔てられた国で、監察官ミン・ソアと出会う人々を紹介します。',
            'Conoce a la inspectora Min Seo-a y a los habitantes de un país dividido por cinco murallas.')

# Slug, episode number, still time in seconds, name, role, profile.
CAST = (
    ('min-seoa', 5, 1024, row('민서아','Min Seo-a','ミン・ソア','Min Seo-a'),
     row('감찰관','Inspector','監察官','Inspectora'),
     row('낯선 나라에서 눈을 뜬 707 대위. 감찰관의 권한으로 원로회가 끊어 놓은 5계급 마을의 물길을 되찾으려 한다.',
         'A captain from the 707 wakes up in a foreign land. As Inspector, she challenges the Elders over a village cut off from its water supply.',
         '異国で目を覚ました707部隊の大尉。監察官の権限で、元老会が止めた第5階級の村の水を取り戻そうとする。',
         'La capitana de la unidad 707 despierta en un país desconocido. Como inspectora, se enfrenta a los ancianos que dejaron sin agua a una aldea de quinta clase.')),
    ('yun-gahyeok', 6, 523, row('윤가혁','Yun Gahyeok','ユン・ガヒョク','Yun Gahyeok'),
     row('1계급 관리','First Class official','第1階級の官吏','Funcionario de primera clase'),
     row('민서아의 곁을 지키는 관리. 감찰관을 직접 겨눌 수 없는 원로회가 그의 직책과 가족의 이름을 노린다.',
         'An official who stands by Seo-a. Unable to strike at the Inspector directly, the Elders target his position and his family’s place on the register.',
         'ソアを支える官吏。監察官に直接手を出せない元老会に、地位と家族の名前を狙われる。',
         'Un funcionario leal a Seo-a. Como no pueden atacar a la inspectora, los ancianos ponen en peligro su cargo y la inscripción de su familia en el registro.')),
    ('seo-jinmyeong', 6, 742, row('서진명','Seo Jin-myeong','ソ・ジンミョン','Seo Jin-myeong'),
     row('수정의 아버지','Su-jeong’s father','スジョンの父','Padre de Su-jeong'),
     row('5계급 마을에서 가족과 살아간다. 딸이 학교에 가는 날, 온 가족을 성벽 밖으로 내보내라는 명령이 도착한다.',
         'He lives with his family in a Fifth Class village. On his daughter’s first day of school, an order arrives to exile them all beyond the walls.',
         '第5階級の村で家族と暮らす。娘の入学式の日、一家を壁の外へ追放する命令が届く。',
         'Vive con su familia en una aldea de quinta clase. El primer día de clase de su hija llega una orden de expulsión para toda la familia.')),
    ('su-jeong', 6, 114, row('수정','Su-jeong','スジョン','Su-jeong'),
     row('5계급 마을의 아이','Fifth Class student','第5階級の村の少女','Alumna de quinta clase'),
     row('태어날 때부터 명부에 이름이 없던 아이. 입학식 날 민서아의 손을 잡고 처음으로 학교에 간다.',
         'Her name has been missing from the register since birth. Seo-a accompanies her to school for the very first time.',
         '生まれた時から名簿に名前がなかった少女。入学式の朝、ソアと一緒に初めて学校へ向かう。',
         'Su nombre nunca figuró en el registro. El día de la ceremonia de ingreso, Seo-a la acompaña por primera vez a la escuela.')),
    ('guard-captain', 5, 701, row('근위대장','Captain of the Guard','近衛隊長','Capitán de la guardia'),
     row('탑 근위대','Tower Guard','塔の近衛隊','Guardia de la torre'),
     row('탑을 지키는 근위대를 이끈다. 감찰관의 명령에도 움직이지 않던 그가 5계급 마을의 위기 앞에서 선택을 내린다.',
         'He commands the Tower Guard. Until now he has ignored the Inspector’s orders, but an attack on the village forces a choice.',
         '塔を守る近衛隊を率いる。監察官の命令にも動かなかった彼が、第5階級の村の危機を前に決断を迫られる。',
         'Dirige la guardia de la torre. Hasta ahora ha ignorado las órdenes de la inspectora, pero el ataque a la aldea lo obliga a tomar una decisión.')),
    ('grand-elder', 5, 933, row('대원로','Grand Elder','大元老','Gran Anciano'),
     row('원로회','Council of Elders','元老会','Consejo de Ancianos'),
     row('계급 질서를 지키려는 원로회의 중심인물. 민서아가 내린 판결의 대가를 그녀와 가까운 사람들에게 묻는다.',
         'A leading voice on the Council of Elders. To preserve the class system, he makes those closest to Seo-a pay for her rulings.',
         '階級制度を守ろうとする元老会の中心人物。ソアの裁きの代償を、彼女に近い人々に負わせる。',
         'Figura central del consejo, defiende el sistema de clases. Hace pagar a los allegados de Seo-a por las decisiones de la inspectora.')),
)

def switcher(lang, prefix, fall, current):
    links = []
    for route, label in ((fall, 'FALL 707'), (INSPECTOR, SERIES[lang])):
        selected = ' aria-current="page"' if current == route else ''
        links.append(f'<a href="{prefix}{route}"{selected}>{escape(label)}</a>')
    return f'<nav class="guide-switch" aria-label="{GUIDE[lang]}">{"".join(links)}</nav>'

def render(lang, prefix, fall, back, works):
    available = {work['path'] for work in works if work.get('category') == 'inspector'}
    cards = []
    for slug, episode, seconds, name, role, bio in CAST:
        src = f'/assets/characters/inspector/{slug}.webp'
        route = f'/watch/fall-inspector-ep{episode}/'
        watch = row(f'{episode}화 보기',f'Watch episode {episode}',f'第{episode}話を見る',f'Ver episodio {episode}')[lang]
        link = f'<a class="guide-watch" href="{prefix}{route}">{watch} <span aria-hidden="true">→</span></a>' if route in available else ''
        loading = 'eager' if not cards else 'lazy'
        cards.append(f"""<article class="guide-card" id="{slug}">
          <a class="lounge-image" href="{src}"><img src="{src}" width="1152" height="502" loading="{loading}" alt="{escape(name[lang])} · EP.{episode:02d}"></a>
          <div><p class="guide-role">{escape(role[lang])}</p><h2>{escape(name[lang])}</h2>
          <p class="guide-bio">{escape(bio[lang])}</p>{link}</div></article>""")
    return f"""<main id="main" class="editorial-main guide-page">
      <a class="editorial-back" href="{prefix}/lounge/#characters">← {back}</a>
      <header class="editorial-hero"><p class="section-eyebrow">FALL: THE INSPECTOR / CHARACTERS</p>
      <h1>{GUIDE[lang]}</h1><p>{INTRO[lang]}</p></header>
      {switcher(lang,prefix,fall,INSPECTOR)}
      <div class="guide-grid">{''.join(cards)}</div></main>"""
