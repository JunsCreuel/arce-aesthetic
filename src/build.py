import re
import json
import html
import hashlib
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://arceaesthetic.com'
CONTENT = ROOT / 'content'


def load(name):
    return json.loads((CONTENT / name).read_text(encoding='utf-8'))


def esc(v):
    return html.escape(str(v or '').strip())


def para(v):
    return esc(v).replace('\r', '').replace('\n', '<br>')


INFO = load('site.json')
NOTICE = load('notice.json')
RV = load('reviews.json')
REVIEWS = RV['reviews']
DIRECTOR = load('director.json')

DAYS = ['월', '화', '수', '목', '금', '토', '일']
DAYS_EN = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
OPEN_IDX = sorted({DAYS.index(d) for d in INFO.get('open_days', []) if d in DAYS})


def day_range(long=True):
    groups = []
    for i in OPEN_IDX:
        if groups and i == groups[-1][-1] + 1:
            groups[-1].append(i)
        else:
            groups.append([i])
    suf, dash = ('요일', ' – ') if long else ('', '–')
    parts = [f'{DAYS[g[0]]}{suf}{dash}{DAYS[g[-1]]}{suf}' if len(g) > 2 else ', '.join(DAYS[i] + suf for i in g) for g in groups]
    return ', '.join(parts)


T_OPEN, T_CLOSE = esc(INFO.get('open_time')), esc(INFO.get('close_time'))
HOURS = f'{day_range()} {T_OPEN} – {T_CLOSE}'
HOURS_SHORT = f'{day_range(False)} {T_OPEN}–{T_CLOSE}'
CLOSED = esc(INFO.get('closed_note'))
ADDR = INFO.get('address', '').strip()
PHONE_NO = INFO.get('phone', '').strip()


def js_str(v):
    return "'" + str(v).replace('\\', '\\\\').replace("'", "\\'") + "'"


def sync_js_config():
    f = ROOT / 'assets' / 'js' / 'site.js'
    js = f.read_text(encoding='utf-8')
    vals = {
        'phone': PHONE_NO,
        'kakaoUrl': INFO.get('kakao_url', '').strip(),
        'address': ADDR,
        'geoAddress': re.sub(r'\s+\S*호$', '', ADDR),
    }
    for k, v in vals.items():
        js = re.sub(rf"(\n  {k}: )'(?:[^'\\]|\\.)*'", lambda m: m.group(1) + js_str(v), js, count=1)
    f.write_text(js, encoding='utf-8')


sync_js_config()


def _ver():
    h = hashlib.sha1()
    files = [ROOT / 'src' / 'build.py', ROOT / 'src' / 'input.css', ROOT / 'tailwind.config.js', ROOT / 'assets' / 'js' / 'site.js']
    files += sorted(CONTENT.rglob('*.json'))
    for f in files:
        h.update(f.read_bytes())
    return h.hexdigest()[:10]


VER = _ver()

ALT = {
    'consult.webp': '대표원장이 상담실에서 고객과 마주 앉아 상담하는 모습',
    'corridor.webp': '아르쎄에스테틱 대리석 복도와 안내 데스크',
    'stock-drop.webp': '세럼 스포이트를 손바닥 위로 떨어뜨리는 모습',
    'stock-serum.webp': '대리석 선반 위에 놓인 스킨케어 제품',
    'entrance.webp': '아르쎄에스테틱 입구 유리문',
    'interior-hero.webp': '아르쎄에스테틱 로고가 걸린 안내 데스크',
    'hero-2.webp': '얼굴에 팩을 바르는 페이스 관리 모습',
    'lounge.webp': '아르쎄에스테틱 라운지와 대기 공간',
    'stock-aging.webp': '얼굴 피부를 정돈하며 관리받는 모습',
    'stock-body.webp': '등을 관리받는 바디 관리 모습',
    'stock-face.webp': '목과 얼굴 라인을 손으로 관리하는 모습',
    'stock-hero3.webp': '쇄골과 목 라인을 관리받는 모습',
    'method-2.webp': '대표원장이 장비로 어깨 라인을 관리하는 모습',
    'method-3.webp': '대표원장이 장비로 목 라인을 관리하는 모습',
    'lounge-masks.webp': '아르쎄에스테틱 라운지 수납장과 의자',
    'logo.webp': '아르쎄에스테틱 로고',
}

WRAP = 'w-full max-w-site mx-auto px-gutter'
SERIF = 'font-sans font-semibold tracking-[-.03em] leading-[1.38]'
DISP = 'font-display font-normal leading-[1.05] tracking-[.01em]'
PILL = 'inline-flex items-center gap-2 h-11 px-6 rounded-full border border-current text-[14px] font-medium tracking-[.02em] transition-colors duration-200 hover:bg-ink hover:text-ivory hover:border-ink'
EN = 'font-mark text-[12px] tracking-[.36em]'
SUB_TEXT = 'text-sub text-[clamp(15px,.6vw+12px,18px)]'
EASE = 'ease-soft'

ARROW = '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 8 H13 M9 4 L13 8 L9 12"/></svg>'
PHONE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>'
KAKAO = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 3.5c-5 0-9 3.1-9 7 0 2.5 1.7 4.7 4.2 6l-1 3.6c-.1.3.3.6.6.4l4.2-2.8h1c5 0 9-3.1 9-7s-4-7.2-9-7.2z"/></svg>'

BTN_BASE = f'inline-flex items-center justify-center gap-2.5 rounded-[2px] font-medium tracking-[.04em] transition-[background-color,color,transform] duration-150 {EASE} active:scale-[.97] [-webkit-tap-highlight-color:transparent] [&_svg]:w-5 [&_svg]:h-5 [&_svg]:flex-none'
BTN_SIZE = {
    'md': 'h-[54px] px-[30px] text-[15px]',
    'sm': 'h-[42px] px-[22px] text-[14px]',
    'bar': 'h-[52px] px-3 text-[15px]',
    'dir': 'h-[52px] px-[30px] text-[15px]',
}
BTN_KIND = {
    'kakao': 'bg-ink text-ivory hover:bg-bronze',
    'kakao-light': 'bg-ivory text-ink hover:bg-white',
    'ink': 'bg-ink text-white hover:bg-bronze',
    'line': 'border border-current hover:bg-text hover:text-white hover:border-text',
}


def btn_cls(kind, size='md', extra=''):
    return f'{BTN_BASE} {BTN_SIZE[size]} {BTN_KIND[kind]} {extra}'.strip()


def kakao_btn(light=False, size='md', extra='', icon=True):
    return f'<a class="{btn_cls("kakao-light" if light else "kakao", size, extra)} js-kakao" href="#">{KAKAO if icon else ""}카카오톡 상담</a>'


MORE = f'inline-flex items-center gap-2 font-medium tracking-[.04em] min-h-12 border-b border-current [&_svg]:transition-transform [&_svg]:duration-200 [&_svg]:{EASE} [&:hover_svg]:translate-x-1'

MENU = [
    ('ARCÉ', 'brand.html', 'brand', [('브랜드 소개', 'brand.html#about', 'ABOUT'), ('원장 약력', 'director.html', 'DIRECTOR'), ('공간', 'brand.html#space', 'SPACE'), ('관리 현장', 'brand.html#care', 'IN CARE')]),
    ('조막얼굴메소드®', 'method.html', 'method', [('메소드 소개', 'method.html', 'SIGNATURE METHOD'), ('관리 전후', 'method.html#result', 'BEFORE & AFTER')]),
    ('관리 프로그램', 'program-face.html', 'program', [('페이스 윤곽 케어', 'program-face.html', 'FACE CONTOUR'), ('안티에이징 케어', 'program-aging.html', 'ANTI-AGING'), ('바디 밸런스 케어', 'program-body.html', 'BODY BALANCE'), ('산전·산후 케어', 'program-mom.html', 'PRENATAL & POSTPARTUM')]),
    ('장비', 'equipment.html', 'equipment', [('LPG® 알리안스', 'equipment.html#lpg', 'LPG'), ('써마웨이브™', 'equipment.html#thermawave', 'THERMAWAVE'), ('자이오닉', 'equipment.html#zionic', 'ZIONIC')]),
    ('고객후기', 'review.html', 'review', [('방문자 리뷰', 'review.html', 'REVIEW')]),
    ('소식', 'news.html', 'news', [('공지·이벤트', 'news.html', 'NEWS')]),
    ('상담·오시는 길', 'contact.html', 'contact', [('상담 문의', 'contact.html#reserve', 'CONTACT'), ('오시는 길', 'contact.html#clinic', 'LOCATION')]),
]


def header(cur):
    items = ''
    for label, href, key, subs in MENU:
        weight = 'font-medium' if key == cur else 'font-normal'
        links = ''.join(
            f'<a class="relative block py-2.5 px-3.5 rounded-[10px] text-[14px] font-medium whitespace-nowrap hover:bg-beige" href="{h}">{t}<small class="block font-mark text-[11px] tracking-[.12em] text-sub mt-0.5">{e}</small></a>'
            for t, h, e in subs)
        items += (
            f'<div class="group relative">'
            f'<a class="relative flex items-center gap-1.5 py-3 px-4 min-h-12 text-[15px] tracking-[.04em] {weight} max-[1180px]:px-2.5 max-[1180px]:text-[14px]" href="{href}">{label}</a>'
            f'<div class="absolute top-full left-1/2 min-w-[200px] p-3 bg-ivory text-text rounded-2xl shadow-[0_12px_32px_rgba(52,41,32,.14)] opacity-0 invisible -translate-x-1/2 translate-y-1.5 transition-[opacity,transform,visibility] duration-200 {EASE} group-hover:opacity-100 group-hover:visible group-hover:translate-y-0 group-focus-within:opacity-100 group-focus-within:visible group-focus-within:translate-y-0">{links}</div>'
            f'</div>')
    groups = ''.join(
        f'<div class="border-b border-line py-3"><a class="{SERIF} text-[24px] block py-1.5" href="{href}">{label}</a>'
        f'<div class="flex flex-wrap gap-x-4 gap-y-1 mt-1.5">'
        + ''.join(f'<a class="text-[15px] text-sub py-2 min-h-10 inline-flex items-center" href="{h}">{t}</a>' for t, h, _ in subs)
        + '</div></div>'
        for label, href, key, subs in MENU)
    return f'''<header id="hdr" class="fixed inset-x-0 top-0 z-50 h-[calc(var(--hh)+env(safe-area-inset-top,0px))] pt-[env(safe-area-inset-top,0px)] bg-ivory text-text shadow-[0_1px_0_#E2D6C4] transition-[background-color,transform,box-shadow] duration-300 {EASE} [&.hide]:-translate-y-full">
  <div class="{WRAP} h-hh flex items-center justify-between gap-6">
    <a href="index.html" class="flex items-center min-h-12" aria-label="아르쎄에스테틱 홈"><img class="block w-auto h-[38px] sm:h-[46px]" src="assets/logo-header.png" width="152" height="56" alt="ARCÉ 아르쎄에스테틱"></a>
    <nav class="hidden xl:flex gap-1" aria-label="주요 메뉴">{items}</nav>
    <a href="#" class="{btn_cls('ink', 'sm', 'hidden xl:flex !text-ivory')} js-kakao">카카오톡 예약</a>
    <button class="group grid xl:hidden w-12 h-12 place-items-center -mr-3" id="burger" aria-label="메뉴 열기" aria-expanded="false" aria-controls="drawer"><span class="flex flex-col"><i class="block w-6 h-[1.5px] bg-text transition-transform duration-[250ms] {EASE} group-aria-expanded:translate-y-[4.25px] group-aria-expanded:rotate-45"></i><i class="block w-6 h-[1.5px] mt-[7px] bg-text transition-transform duration-[250ms] {EASE} group-aria-expanded:-translate-y-[4.25px] group-aria-expanded:-rotate-45"></i></span></button>
  </div>
</header>
<div id="drawer" class="fixed inset-0 z-[49] flex flex-col gap-2 overflow-y-auto bg-ivory pt-[calc(var(--hh)+32px+env(safe-area-inset-top,0px))] px-gutter pb-[calc(32px+env(safe-area-inset-bottom,0px))] opacity-0 invisible transition-[opacity,visibility] duration-200 {EASE} [&.open]:opacity-100 [&.open]:visible" aria-hidden="true">
  {groups}
  <div class="mt-8 flex flex-wrap gap-x-8 gap-y-2">
    <a class="{MORE} js-kakao" href="#">카카오톡 상담 {ARROW}</a>
    <a class="{MORE} js-tel" href="#">전화 문의 {ARROW}</a>
  </div>
</div>'''


FOOTER = f'''<footer class="bg-paper text-ink pt-[72px] pb-[calc(104px+env(safe-area-inset-bottom,0px))] xl:pb-[72px] text-[13px]">
  <div class="{WRAP}">
    <p class="mb-10 leading-[0]"><img class="block w-auto h-[clamp(120px,14vw,190px)]" src="assets/logo.webp" width="260" height="267" alt="ARCÉ" loading="lazy"></p>
    <dl class="flex flex-wrap gap-x-8 gap-y-2">
      <div class="flex gap-2"><dt class="font-medium">상호</dt><dd>아르쎄에스테틱</dd></div>
      <div class="flex gap-2"><dt class="font-medium">대표</dt><dd>조외현</dd></div>
      <div class="flex gap-2"><dt class="font-medium">사업자등록번호</dt><dd class="tabular-nums">641-43-00735</dd></div>
      <div class="flex gap-2"><dt class="font-medium">전화</dt><dd class="js-tel-text tabular-nums"></dd></div>
      <div class="flex gap-2"><dt class="font-medium">주소</dt><dd class="js-addr"></dd></div>
    </dl>
    <p class="mt-8"><a class="inline-flex items-center min-h-10 font-semibold underline underline-offset-4" href="privacy.html">개인정보처리방침</a></p>
    <p class="mt-2">© ARCÉ AESTHETIC</p>
  </div>
</footer>
<aside id="quick" class="fixed right-0 z-40 bottom-[calc(84px+env(safe-area-inset-bottom,0px))] xl:bottom-auto xl:top-1/2 xl:-translate-y-1/2" aria-label="빠른 연락">
  <div class="rounded-l-2xl bg-white/60 backdrop-blur-md shadow-[0_8px_30px_rgba(52,41,32,.12)] overflow-hidden">
    <a class="hidden xl:flex items-center justify-center xl:justify-start gap-3 w-12 h-12 xl:w-auto xl:h-auto xl:px-5 xl:py-3.5 text-[13px] text-text transition-colors duration-200 hover:bg-white/70 js-kakao" href="#" aria-label="카카오톡 상담"><svg class="w-[22px] h-[22px] flex-none" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 3.5c-5 0-9 3.1-9 7 0 2.5 1.7 4.7 4.2 6l-1 3.6c-.1.3.3.6.6.4l4.2-2.8h1c5 0 9-3.1 9-7s-4-7.2-9-7.2z"/></svg><span class="hidden xl:inline">카톡 상담</span></a>
    <a class="hidden xl:flex items-center justify-center xl:justify-start gap-3 w-12 h-12 xl:w-auto xl:h-auto xl:px-5 xl:py-3.5 text-[13px] text-text transition-colors duration-200 hover:bg-white/70 js-tel" href="#" aria-label="전화 문의"><svg class="w-[22px] h-[22px] flex-none" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg><span class="hidden xl:inline">전화 문의</span></a>
    <a class="flex items-center justify-center xl:justify-start gap-3 w-12 h-12 xl:w-auto xl:h-auto xl:px-5 xl:py-3.5 text-[13px] text-text transition-colors duration-200 hover:bg-white/70" href="contact.html#clinic" aria-label="오시는 길"><svg class="w-[22px] h-[22px] flex-none" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg><span class="hidden xl:inline">오시는 길</span></a>
    <button class="block w-full h-11 xl:h-12 border-t border-line/80 font-mark text-[12px] xl:text-[14px] tracking-[.12em] text-text transition-colors duration-200 hover:bg-white/70" id="toTop" type="button" aria-label="맨 위로">TOP</button>
  </div>
</aside>
<nav id="mbar" class="xl:hidden fixed inset-x-0 bottom-0 z-40 grid grid-cols-2 gap-2 px-3 pt-2 pb-[calc(8px+env(safe-area-inset-bottom,0px))] bg-ivory/95 backdrop-blur-md shadow-[0_-1px_0_#E2D6C4]" aria-label="빠른 상담">
  <a class="{btn_cls('line', 'bar', 'text-ink bg-white/60')} js-tel" href="#">{PHONE}전화 문의</a>
  <a class="{btn_cls('kakao', 'bar')} js-kakao" href="#">{KAKAO}카카오톡 상담</a>
</nav>'''


LD_BIZ = json.dumps({
    '@context': 'https://schema.org',
    '@type': 'BeautySalon',
    'name': '아르쎄에스테틱',
    'alternateName': 'ARCÉ AESTHETIC',
    'url': SITE + '/',
    'image': SITE + '/assets/og.jpg',
    'logo': SITE + '/assets/logo.webp',
    'telephone': '+82-' + PHONE_NO.lstrip('0'),
    'address': {
        '@type': 'PostalAddress',
        'streetAddress': ' '.join(ADDR.split()[2:]),
        'addressLocality': (ADDR.split()[1:2] or [''])[0],
        'addressRegion': '경상남도',
        'addressCountry': 'KR',
    },
    'openingHoursSpecification': [{
        '@type': 'OpeningHoursSpecification',
        'dayOfWeek': [DAYS_EN[i] for i in OPEN_IDX],
        'opens': INFO.get('open_time', ''),
        'closes': INFO.get('close_time', ''),
    }],
    'hasMap': 'https://map.naver.com/p/entry/place/2088530746',
    'sameAs': ['https://map.naver.com/p/entry/place/2088530746'],
}, ensure_ascii=False)

def page(fn, title, desc, cur, body, og='assets/corridor.webp'):
    html = f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script>if('scrollRestoration' in history)history.scrollRestoration='manual'</script>
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}/assets/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="{SITE}/{"" if fn == "index.html" else fn}">
<link rel="canonical" href="{SITE}/{"" if fn == "index.html" else fn}">{'<script type="application/ld+json">' + LD_BIZ + '</script>' if fn in ('index.html', 'contact.html') else ''}
<meta property="og:type" content="website">
<meta name="theme-color" content="#1E3A4C">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Noto+Serif+KR:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="icon" href="assets/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="stylesheet" href="assets/css/site.css?v={VER}">
</head>
<body>
{header(cur)}
<main>
{body}
</main>
{FOOTER}
<script src="assets/js/site.js?v={VER}"></script>
</body>
</html>
'''
    (ROOT / fn).write_text(html, encoding='utf-8')


def sh(en, title, desc=''):
    p = f'<p class="mt-4 {SUB_TEXT} max-w-[36em] leading-[1.75]">{desc}</p>' if desc else ''
    return f'<div class="mb-[clamp(32px,4vw,56px)]"><h2 class="{SERIF} text-[clamp(28px,3vw,44px)]">{title}</h2>{p}</div>'


def phero(img, en, title, desc, crumbs, pos='50% 50%'):
    trail = '<a class="underline underline-offset-[3px] decoration-white/35" href="index.html">홈</a>'
    for label, href in crumbs:
        trail += ' <span aria-hidden="true">/</span> '
        trail += f'<a class="underline underline-offset-[3px] decoration-white/35" href="{href}">{label}</a>' if href else f'<span>{label}</span>'
    return f'''<section id="top" class="relative isolate flex items-end min-h-[min(62svh,560px)] overflow-hidden bg-ink text-white before:content-[''] before:absolute before:inset-0 before:-z-[1] before:bg-[linear-gradient(180deg,rgba(52,41,32,.45)_0%,rgba(52,41,32,.35)_40%,rgba(52,41,32,.88)_100%)]">
  <div class="absolute inset-0 -z-[2]" aria-hidden="true" data-par><img class="w-full h-full object-cover will-change-transform" src="assets/{img}" alt="{ALT.get(img, "")}" style="object-position:{pos}"></div>
  <div class="{WRAP} pt-[calc(var(--hh)+48px)] pb-[clamp(40px,6vw,72px)]">
    <nav class="flex gap-2 text-[13px] text-white/75 mb-5" aria-label="현재 위치">{trail}</nav>
    <h1 class="{SERIF} text-[clamp(32px,4vw,56px)]">{title}</h1>
    <p class="mt-4 text-[clamp(15px,.8vw+11px,19px)] font-light text-white/85 max-w-[34em] leading-[1.7]">{desc}</p>
  </div>
</section>'''


def ctaband(title, desc, care=None):
    return f'''<section class="bg-ivory border-t border-line py-[clamp(72px,8vw,112px)]">
  <div class="{WRAP} flex flex-wrap justify-between items-center gap-x-10 gap-y-6">
    <div><h2 class="{SERIF} text-[clamp(22px,2.2vw,32px)] text-ink">{title}</h2><p class="mt-2.5 text-ink opacity-80">{desc}</p></div>
    <div class="flex flex-wrap gap-2">
      {kakao_btn(extra='!text-ivory')}
    </div>
  </div>
</section>'''


CHK = 'grid gap-3.5 [&>li]:grid [&>li]:grid-cols-[20px_minmax(0,1fr)] [&>li]:gap-3.5 [&>li]:items-start [&>li]:text-[clamp(16px,.4vw+14px,18px)] [&>li]:leading-[1.6] [&>li]:before:content-[\'\'] [&>li]:before:w-5 [&>li]:before:h-px [&>li]:before:mt-[.85em] [&>li]:before:bg-bronze'
LEAD = 'text-[clamp(18px,1vw+13px,24px)] leading-[1.75] font-light max-w-[30em] [&+&]:mt-5'
SPLIT = 'grid gap-10 items-center lg:grid-cols-[6fr_5fr] lg:gap-24'
SPLIT_IMG = 'aspect-[4/5] overflow-hidden rounded-[4px] max-w-[520px] w-full bg-beige'
SEC = 'py-[clamp(96px,11vw,160px)]'

HS = [
    ('corridor.webp', '50% 40%', 'FACE CONTOUR, REBALANCED', '얼굴을 더하지 않고,<br>흩어진 균형을 바로잡습니다', '26년간 윤곽관리 한 분야에 집중해 온 대표원장이 해부학을 바탕으로 직접 진단하고 관리합니다.'),
    ('hero-2.webp', '60% 20%', '1:1 PERSONAL CONSULTATION', '관리 전, 원장이<br>직접 진단합니다', '얼굴 비율과 좌우 균형, 근육의 긴장도를 먼저 분석하고 지금 필요한 관리만 제안합니다.'),
    ('stock-hero3.webp', '60% 45%', 'HAND TECHNIQUE × PREMIUM DEVICE', '정교한 손기술 위에<br>엄선한 정품 장비', '프랑스 LPG®, 스페인 Termosalud 등 검증된 장비를 손기술과 함께 설계해 관리의 깊이를 더합니다.'),
]


def hero_slider():
    slides = ''.join(
        f'<div class="group absolute inset-0 -z-[2] opacity-0 [&>img]:will-change-transform transition-opacity duration-[1200ms] {EASE} [&.on]:opacity-100{" on" if i == 0 else ""}" aria-hidden="true" data-hs="slide">'
        f'<img class="w-full h-full object-cover scale-[1.08] transition-transform duration-[7000ms] ease-linear group-[.on]:scale-100" src="assets/{img}" alt="{ALT.get(img, "")}" style="object-position:{pos}"{" fetchpriority=high" if i == 0 else " loading=lazy"}></div>'
        for i, (img, pos, *_r) in enumerate(HS))
    txts = ''.join(
        f'<div class="hidden [&.on]:block [&.on]:animate-swap-slow{" on" if i == 0 else ""}" data-hs="txt">'
        f'<p class="font-sans font-semibold tracking-[-.03em] leading-[1.35] text-[clamp(30px,4vw,56px)]">{t}</p>'
        f'<p class="mt-6 text-[clamp(15px,1vw+10px,19px)] text-white/85 max-w-[34em] mx-auto leading-[1.7]">{d}</p></div>'
        for i, (_img, _pos, en, t, d) in enumerate(HS))
    dots = ''.join(
        f'<button class="group w-10 h-6 flex items-center{" on" if i == 0 else ""}" type="button" aria-label="{i + 1}번째 슬라이드" data-hs="dot">'
        f'<i class="relative block w-full h-px bg-white/35 overflow-hidden after:content-[\'\'] after:absolute after:inset-0 after:bg-white after:scale-x-0 after:origin-left group-[.on]:after:animate-fill-6 group-[.is-done]:after:scale-x-100"></i></button>'
        for i in range(len(HS)))
    return f'''<section id="hs" class="relative isolate flex items-center justify-center min-h-[100svh] overflow-hidden bg-ink text-white text-center before:content-[''] before:absolute before:inset-0 before:-z-[1] before:bg-[rgba(46,38,33,.42)]">
  <h1 class="sr-only">아르쎄에스테틱 김해 장유 윤곽관리 · 조막얼굴메소드®</h1>
  {slides}
  <div class="{WRAP} pt-hh">
    <div id="top" class="absolute inset-0 pointer-events-none"></div>
    {txts}
    <div class="flex items-center justify-center gap-5 mt-12 text-[13px] text-white/80">
      <button class="font-display text-[15px] tracking-[.06em] hover:text-white" type="button" data-hs="prev">Prev</button>
      <div class="flex gap-1.5">{dots}</div>
      <button class="font-display text-[15px] tracking-[.06em] hover:text-white" type="button" data-hs="next">Next</button>
    </div>
    <span class="sr-only" id="hsNum">01 / 03</span>
  </div>
  <div class="absolute left-1/2 bottom-8 -translate-x-1/2 flex flex-col items-center gap-2 text-white/70" aria-hidden="true"><span class="font-display text-[14px] tracking-[.08em]">Scroll down</span><span class="block w-px h-10 bg-white/50"></span></div>
</section>'''


METHOD_IMGS = [
    ('consult.webp', 1080, 1186, '대표원장이 상담실에서 고객과 마주 앉아 상담하는 모습', '70% 50%'),
    ('method-2.webp', 900, 1600, '원장이 목과 쇄골 라인을 이완하는 관리 장면', '50% 45%'),
    ('method-3.webp', 900, 1600, '원장이 얼굴 라인을 정돈하는 관리 장면', '50% 58%'),
    ('lounge-masks.webp', 900, 1600, '홈케어 제품이 진열된 아르쎄에스테틱 라운지', '60% 50%'),
]
STEP_NAMES = ['진단', '이완', '정돈', '유지']


def method_sec():
    steps = ''.join(
        f'<li><button class="group w-full text-left tracking-normal pt-4 pb-2 min-h-16 text-linen opacity-40 cursor-pointer transition-opacity duration-200 {EASE} hover:opacity-75 aria-selected:opacity-100" role="tab" aria-selected="{"true" if i == 0 else "false"}" aria-controls="stepCopy" data-i="{i}"{"" if i == 0 else " tabindex=-1"}>'
        f'<span class="block h-0.5 bg-[rgba(243,235,221,.16)] overflow-hidden mb-4"><i class="block h-full bg-champagne scale-x-0 origin-left group-[.is-done]:scale-x-100 group-aria-selected:animate-fill-step [.paused_[aria-selected=true]_&]:animate-none [.paused_[aria-selected=true]_&]:scale-x-100" data-bar></i></span>'
        f'<span class="block text-[13px] tabular-nums tracking-[.08em]">0{i + 1}</span><span class="block text-[17px] font-medium mt-0.5">{t}</span></button></li>'
        for i, t in enumerate(STEP_NAMES))
    imgs = ''.join(
        f'<img class="absolute inset-0 w-full h-full object-cover opacity-0 scale-[1.06] transition-[opacity,transform] duration-[700ms,5000ms] ease-[var(--ease),linear] motion-reduce:transition-none [&.on]:opacity-100 [&.on]:scale-100{" on" if i == 0 else ""}" src="assets/{src}" width="{w}" height="{h}" alt="{alt}" loading="lazy" style="object-position:{pos}">'
        for i, (src, w, h, alt, pos) in enumerate(METHOD_IMGS))
    return f'''<section id="method" class="bg-espresso text-linen py-[clamp(96px,11vw,160px)] overflow-hidden" aria-labelledby="methodT">
  <div class="{WRAP} grid gap-12 items-center lg:grid-cols-[7fr_5fr] lg:gap-20">
    <div>
      <h2 id="methodT" class="{SERIF} text-[clamp(28px,3vw,44px)] [&_sup]:text-[.4em] [&_sup]:font-normal [&_sup]:align-top [&_sup]:ml-0.5">조막얼굴메소드<sup>®</sup></h2>
      <p class="mt-4 text-[rgba(243,235,221,.66)] text-[clamp(15px,.6vw+12px,18px)] max-w-[24em]">해부학을 바탕으로 직접 개발하고 상표로 등록한, 아르쎄의 윤곽관리입니다.</p>
      <ol class="mt-12 grid grid-cols-4 gap-2" role="tablist" aria-label="관리 단계" id="steps">{steps}</ol>
      <div class="mt-10 min-h-[150px]" id="stepCopy" role="tabpanel" aria-live="polite">
        <p class="{SERIF} text-[clamp(40px,4.6vw,68px)] !leading-[1.1]" id="stepT">진단</p>
        <p class="mt-5 text-[clamp(16px,.8vw+12px,20px)] text-[rgba(243,235,221,.66)] max-w-[22em]" id="stepD">좌우 비율과 근육의 긴장을 원장이 직접 확인합니다.</p>
      </div>
    </div>
    <figure class="relative w-full max-w-[480px] justify-self-center aspect-[4/5] overflow-hidden rounded-[4px] bg-ink" id="face" data-reveal>{imgs}</figure>
  </div>
</section>'''


EQ_TAB = f'flex-none min-h-12 px-[22px] rounded-[2px] border border-line bg-transparent text-[15px] font-medium tracking-[.02em] text-sub transition-[background-color,color,border-color] duration-200 {EASE} aria-selected:bg-ink aria-selected:border-ink aria-selected:text-ivory'
EQ_FACTS = 'mt-8 grid border-t border-line [&>div]:grid [&>div]:grid-cols-[88px_minmax(0,1fr)] [&>div]:gap-4 [&>div]:py-4 [&>div]:border-b [&>div]:border-line [&>div]:text-[15px] [&_dt]:text-bronze [&_dt]:font-medium [&_dd]:text-sub'


def eq_sec(head=True):
    tabs = ''.join(
        f'<button class="{EQ_TAB}" role="tab" aria-selected="{"true" if i == 0 else "false"}" aria-controls="eqPanel" data-i="{i}"{"" if i == 0 else " tabindex=-1"}>{n}</button>'
        for i, n in enumerate(['LPG® 알리안스', '써마웨이브™', '자이오닉']))
    head_html = f'''<div>
      <h2 id="eqT" class="{SERIF} text-[clamp(28px,3vw,44px)]">손기술 위에,<br>정품 장비</h2>
      <p class="mt-4 {SUB_TEXT} max-w-[28em]">엄선한 프리미엄 장비로 관리의 깊이를 더합니다.</p>
    </div>''' if head else '<h2 id="eqT" class="sr-only">장비 소개</h2>'
    return f'''<section id="equipment" class="py-[clamp(120px,14vw,200px)] bg-mist" aria-labelledby="eqT">
  <div class="{WRAP}">
    {head_html}
    <div class="flex gap-2 {"mt-10" if head else ""} overflow-x-auto [scrollbar-width:none] [&::-webkit-scrollbar]:hidden" role="tablist" aria-label="장비 선택" id="eqTabs">{tabs}</div>
    <div class="grid gap-8 mt-8 items-center lg:grid-cols-[6fr_5fr] lg:gap-20" id="eqPanel" role="tabpanel" aria-live="polite">
      <div class="relative aspect-square max-h-[640px] w-full overflow-hidden [perspective:900px] bg-[radial-gradient(closest-side,#EEE3D2_0%,#EEE3D2_62%,rgba(210,237,233,0)_100%)]" id="eqStage" data-reveal><div class="absolute inset-0 transition-transform duration-500 ease-soft [transform-style:preserve-3d]" id="eqTilt"><div class="absolute inset-0 motion-safe:animate-float"><img class="absolute inset-0 m-auto w-[72%] h-[84%] object-contain drop-shadow-[0_24px_32px_rgba(52,41,32,.16)] animate-rise" id="eqImg" src="assets/eq-lpg.webp" alt="LPG 알리안스 장비" width="530" height="852" loading="lazy"></div></div></div>
      <div class="animate-swap" id="eqText">
        <p class="my-3 font-mark text-[12px] tracking-[.24em] text-bronze" id="eqBrand">LPG® · 프랑스</p>
        <h3 class="mt-2 {SERIF} text-[clamp(30px,3vw,44px)] !leading-[1.2]" id="eqName">LPG® 알리안스</h3>
        <p class="mt-4 text-[clamp(17px,.8vw+13px,22px)] leading-[1.6] max-w-[24em]" id="eqOne">롤러와 음압으로 피부를 부드럽게 집어 올리고 굴려, 뭉친 조직을 풀고 순환을 돕는 엔더몰로지 장비입니다.</p>
        <dl class="{EQ_FACTS}" id="eqFacts"></dl>
      </div>
    </div>
  </div>
</section>'''


def review_title(body):
    t = str(body).strip()
    first = re.split(r'(?<=[.!?~])\s|\n', t)[0].strip()
    first = re.sub(r'[\s~.!]+$', '', first)
    return first if len(first) <= 34 else first[:32].rstrip() + '…'


def review_card(r, extra=''):
    kw = ''.join(f'<span class="text-[12px] py-1 px-2.5 rounded-full bg-mist text-ink">{esc(k)}</span>' for k in r.get('kw') or [])
    return f'''<article class="group flex flex-col rounded-xl border border-line bg-white overflow-hidden {extra}" data-rv data-reveal>
        <div class="flex-1 flex flex-col p-6">
          <h3 class="text-[17px] font-semibold tracking-[-.02em] leading-[1.45] line-clamp-2">{esc(review_title(r['body']))}</h3>
          <p class="mt-3 text-[14px] text-sub leading-[1.75] line-clamp-4 group-[.open]:line-clamp-none" data-rv-body>{para(r['body'])}</p>
          <button class="self-start mt-2 text-[13px] font-medium text-bronze min-h-8" type="button" hidden data-rv-more>더보기</button>
          <div class="mt-auto pt-5 flex flex-wrap gap-1.5">{kw}</div>
        </div>
        <div class="flex justify-between items-center gap-3 px-6 py-3.5 bg-mist text-[13px] text-sub"><span class="font-medium text-text">{esc(r['who'])}</span><span>{esc(r['when'])}</span></div>
      </article>'''


NAVER = 'https://m.place.naver.com/place/2088530746/review/visitor'


def safe_url(u):
    u = str(u or '').strip()
    return html.escape(u) if re.match(r'^(https?://|[a-z0-9-]+\.html(#[\w-]*)?$|#)', u) else ''


def notice_bar():
    if not NOTICE.get('show') or not str(NOTICE.get('text') or '').strip():
        return ''
    url = safe_url(NOTICE.get('link_url'))
    ext = ' target="_blank" rel="noopener"' if url.startswith('http') else ''
    link = f'<a class="{MORE} self-start sm:self-auto flex-none text-champagne" href="{url}"{ext}>{esc(NOTICE.get("link_label")) or "자세히 보기"} {ARROW}</a>' if url else ''
    return f'''<aside class="bg-espresso text-linen" aria-label="공지">
  <div class="{WRAP} flex flex-col sm:flex-row sm:items-center gap-x-8 gap-y-2 py-6">
    <p class="flex-none font-mark text-[12px] tracking-[.3em] text-champagne">NOTICE</p>
    <p class="flex-1 text-[15px] leading-[1.75]">{para(NOTICE.get('text'))}</p>
    {link}
  </div>
</aside>
'''


MAP_Q = '%EA%B2%BD%EB%82%A8%20%EA%B9%80%ED%95%B4%EC%8B%9C%20%EC%9C%A8%ED%95%98%EC%88%B2%EA%B8%B8%2021'
LOC_BTN = 'inline-flex items-center gap-2 h-11 px-5 rounded-full border border-line bg-white text-[14px] font-medium transition-colors duration-200 hover:bg-ink hover:text-ivory hover:border-ink'


def location_sec(sid='clinic', title_tag='h2'):
    rows = [
        ('주소', '<span class="js-addr"></span>'),
        ('영업시간', HOURS),
        ('휴무', CLOSED),
        ('주차', esc(INFO.get('parking'))),
        ('전화', '<a class="js-tel js-tel-text underline underline-offset-4 decoration-line" href="#"></a>'),
        ('상담', '<a class="js-kakao underline underline-offset-4 decoration-line" href="#">카카오톡 상담</a>'),
    ]
    dl = ''.join(f'<div class="grid grid-cols-[88px_minmax(0,1fr)] gap-4 py-4 border-b border-line"><dt class="text-[14px] font-semibold text-bronze">{k}</dt><dd class="text-[15px] leading-[1.7]">{v}</dd></div>' for k, v in rows)
    return f"""<section id="{sid}" class="{SEC} bg-mist" aria-labelledby="{sid}T">
  <div class="{WRAP}">
    <div class="text-center mb-[clamp(40px,5vw,64px)]">
      <{title_tag} id="{sid}T" class="{DISP} text-[clamp(44px,5vw,72px)] text-ink">Location</{title_tag}>
      <p class="mt-4 text-[clamp(16px,1vw+10px,19px)] text-sub">오시는 길</p>
    </div>
    <div class="grid gap-8 lg:grid-cols-[7fr_5fr] lg:gap-14 items-stretch">
      <div class="relative min-h-[320px] lg:min-h-[480px] overflow-hidden rounded-2xl bg-beige border border-line" data-reveal>
        <div class="absolute inset-0 grid place-content-center justify-items-center gap-4 p-8 text-center">
          <svg class="w-11 h-11 text-bronze" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>
          <p class="text-[clamp(18px,1.4vw,22px)] font-semibold tracking-[-.02em] text-ink"><span class="js-addr"></span></p>
          <p class="text-[14px] text-sub">건물 지하주차장 이용 가능</p>
          <a class="{btn_cls('ink', 'sm', 'mt-2 !text-ivory')} js-map" href="#" target="_blank" rel="noopener">네이버 지도에서 위치 보기 {ARROW}</a>
        </div>
        <div class="js-nmap absolute inset-0 opacity-0 pointer-events-none transition-opacity duration-500 [&.on]:opacity-100 [&.on]:pointer-events-auto" role="region" aria-label="아르쎄에스테틱 위치 네이버 지도"></div>
      </div>
      <div class="flex flex-col" data-reveal>
        <img class="w-auto h-[64px] self-start" src="assets/logo.webp" width="260" height="267" alt="{ALT["logo.webp"]}" loading="lazy">
        <p class="mt-4 text-[clamp(22px,2vw,28px)] font-semibold tracking-[-.02em]">아르쎄에스테틱</p>
        <dl class="mt-5 border-t border-text">{dl}</dl>
        <div class="mt-6 flex flex-wrap gap-2">
          <a class="{LOC_BTN} js-map" href="#" target="_blank" rel="noopener">네이버 지도 길찾기 {ARROW}</a>
          <a class="{LOC_BTN}" href="https://map.kakao.com/link/search/{MAP_Q}" target="_blank" rel="noopener">카카오맵 {ARROW}</a>
          <a class="{LOC_BTN}" href="https://www.google.com/maps/search/?api=1&query={MAP_Q}" target="_blank" rel="noopener">구글 지도 {ARROW}</a>
        </div>
      </div>
    </div>
  </div>
</section>"""


def ba_solo():
    tag = 'absolute top-3 z-[2] text-[11px] font-bold tracking-[.12em] py-1.5 px-2.5 rounded-full bg-white/90 text-ink'
    return f'''<div class="grid justify-items-center gap-2">
      <div class="relative w-full max-w-[360px] mx-auto aspect-[346/639] overflow-hidden rounded-[4px] bg-ivory touch-pan-y select-none [--p:50%]" data-ba>
        <img class="absolute inset-0 w-full h-full object-cover pointer-events-none" src="assets/ba-after.webp" width="346" height="639" alt="조막얼굴 윤곽관리 후 얼굴 라인" loading="lazy">
        <img class="absolute inset-0 w-full h-full object-cover pointer-events-none [clip-path:inset(0_calc(100%-var(--p))_0_0)]" src="assets/ba-before.webp" width="346" height="639" alt="조막얼굴 윤곽관리 전 얼굴 라인" loading="lazy">
        <span class="{tag} left-3">BEFORE</span><span class="{tag} right-3">AFTER</span>
        <span class="absolute inset-y-0 left-[var(--p)] w-0.5 -ml-px bg-white z-[2] pointer-events-none" aria-hidden="true"><span class="absolute top-1/2 left-1/2 w-11 h-11 -mt-[22px] -ml-[22px] rounded-full bg-white grid place-items-center text-ink shadow-[0_2px_10px_rgba(52,41,32,.25)]"><svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M7 5 L2 10 L7 15 M13 5 L18 10 L13 15"/></svg></span></span>
        <input class="absolute inset-0 w-full h-full m-0 opacity-0 cursor-ew-resize z-[3]" type="range" min="0" max="100" value="50" aria-label="관리 전후 비교, 좌우로 움직여 보세요">
      </div>
      <p class="mt-2 text-[12px] text-sub text-center">실제 고객 관리 전후 사진입니다. 개인에 따라 결과는 다를 수 있습니다.</p>
    </div>'''


PCARDS = [
    ('program-face.html', 'stock-face.webp', '35% 45%', 'FACE CONTOUR', '페이스 윤곽 케어', '붓기·비대칭·턱선을 정돈하는 시그니처'),
    ('program-aging.html', 'stock-aging.webp', '65% 45%', 'ANTI-AGING', '안티에이징 케어', '시술 없이 탄력과 결을 회복하는 웰에이징'),
    ('program-body.html', 'stock-body.webp', '55% 55%', 'BODY BALANCE', '바디 밸런스 케어', '목·어깨·승모근부터 이어지는 체형 균형'),
    ('program-mom.html', 'lounge.webp', '40% 60%', 'PRENATAL &amp; POSTPARTUM', '산전·산후 케어', '시기에 맞춘 안전한 회복 관리'),
]

HOME_FIND = [
    ('붓기 · 비대칭 · 턱선', 'program-face.html'), ('탄력과 피부결', 'program-aging.html'), ('목 · 어깨 · 승모근', 'program-body.html'),
    ('산전 · 산후 회복', 'program-mom.html'), ('조막얼굴메소드®', 'method.html'), ('정품 장비', 'equipment.html'),
]

class _Clean(HTMLParser):
    TAGS = {'p', 'br', 'strong', 'b', 'em', 'i', 'u', 's', 'del', 'a', 'img', 'h2', 'h3', 'h4', 'ul', 'ol', 'li', 'blockquote', 'hr'}
    VOID = {'br', 'img', 'hr'}
    DROP = {'script', 'style', 'iframe', 'object', 'embed', 'form', 'input', 'button', 'textarea', 'select', 'svg', 'math'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.stack, self.skip = [], [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.DROP:
            self.skip += tag not in self.VOID
            return
        if self.skip:
            return
        tag = {'h1': 'h2', 'h5': 'h4', 'h6': 'h4'}.get(tag, tag)
        if tag not in self.TAGS:
            return
        a = dict(attrs)
        extra = ''
        if tag == 'a':
            href = (a.get('href') or '').strip()
            if not re.match(r'^(https?://|mailto:|tel:|#|[\w-]+\.html(#[\w-]*)?$)', href):
                return
            extra = f' href="{html.escape(href)}"' + (' target="_blank" rel="noopener"' if href.startswith('http') else '')
        if tag == 'img':
            src = (a.get('src') or '').strip()
            if not re.match(r'^(/assets/|assets/|https://)', src):
                return
            extra = f' src="{html.escape(src)}" alt="{html.escape(a.get("alt") or "")}" loading="lazy"'
        self.out.append(f'<{tag}{extra}>')
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in self.DROP:
            self.skip = max(0, self.skip - 1)
            return
        tag = {'h1': 'h2', 'h5': 'h4', 'h6': 'h4'}.get(tag, tag)
        if self.skip or tag not in self.stack:
            return
        while self.stack:
            t = self.stack.pop()
            self.out.append(f'</{t}>')
            if t == tag:
                break

    def handle_data(self, data):
        if not self.skip:
            self.out.append(html.escape(data, quote=False))


def clean_html(src):
    c = _Clean()
    c.feed(str(src or ''))
    c.close()
    return ''.join(c.out) + ''.join(f'</{t}>' for t in reversed(c.stack))


def ymd(v):
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', str(v or ''))
    return m.groups() if m else None


def dot(v):
    d = ymd(v)
    return '.'.join(d) if d else ''


def load_posts():
    out = []
    for f in sorted((CONTENT / 'posts').glob('*.json')):
        slug = re.sub(r'[^a-z0-9-]', '', f.stem.lower())
        if not slug:
            continue
        d = json.loads(f.read_text(encoding='utf-8'))
        if d.get('published') is False or not str(d.get('title') or '').strip():
            continue
        d['slug'] = slug
        d['url'] = f'news-{slug}.html'
        d['is_event'] = d.get('category') == '이벤트'
        out.append(d)
    out.sort(key=lambda d: (str(d.get('date') or ''), d['slug']), reverse=True)
    out.sort(key=lambda d: not d.get('pinned'))
    return out


POSTS = load_posts()
CAT_BADGE = 'inline-flex items-center h-6 px-2.5 rounded-full text-[12px] font-semibold tracking-[.02em]'


def post_meta(d):
    cat = f'<span class="{CAT_BADGE} {"bg-bronze text-white" if d["is_event"] else "bg-beige text-ink"}">{esc(d.get("category") or "공지")}</span>'
    pin = f'<span class="{CAT_BADGE} border border-line text-sub">고정</span>' if d.get('pinned') else ''
    period = ''
    if d['is_event'] and (d.get('event_start') or d.get('event_end')):
        period = f'<span class="text-sub">기간 {dot(d.get("event_start"))} – {dot(d.get("event_end"))}</span>'
        if ymd(d.get('event_end')):
            period += f'<span class="{CAT_BADGE} hidden [&.on]:inline-flex bg-ink text-ivory [&[data-st=end]]:bg-mist [&[data-st=end]]:text-sub" data-ev-start="{"-".join(ymd(d.get("event_start")) or ())}" data-ev-end="{"-".join(ymd(d.get("event_end")))}"></span>'
    return f'<div class="flex flex-wrap items-center gap-x-3 gap-y-2 text-[13px]">{pin}{cat}{period}</div>'


def post_thumb(d, cls):
    t = d.get('thumbnail')
    if t:
        src = t.lstrip('/') if t.startswith('/') else t
        return f'<div class="{cls} overflow-hidden bg-beige"><img class="w-full h-full object-cover" src="{esc(src)}" alt="{esc(d.get("title"))}" loading="lazy"></div>'
    return f'<div class="{cls} grid place-items-center bg-beige"><img class="w-auto h-12 opacity-60" src="assets/logo.webp" width="260" height="267" alt="" loading="lazy"></div>'


def post_card(d):
    return f'''<a class="group flex flex-col rounded-xl border border-line bg-white overflow-hidden" href="{d["url"]}" data-cat="{esc(d.get("category") or "공지")}" data-reveal>
        {post_thumb(d, "aspect-[16/10]")}
        <div class="flex-1 flex flex-col p-6">
          {post_meta(d)}
          <h3 class="mt-3 text-[17px] font-semibold tracking-[-.02em] leading-[1.45] line-clamp-2 group-hover:underline underline-offset-4">{esc(d.get("title"))}</h3>
          <p class="mt-auto pt-4 text-[13px] text-sub tabular-nums">{dot(d.get("date"))}</p>
        </div>
      </a>'''


def news_home():
    if not POSTS:
        return ''
    return f'''<section class="{SEC}" aria-labelledby="newsT">
  <div class="{WRAP}">
    <div class="flex flex-wrap justify-between items-end gap-4 mb-[clamp(32px,4vw,48px)]">
      <div><h2 id="newsT" class="{DISP} text-[clamp(44px,5vw,72px)] text-ink">News</h2><p class="mt-3 text-[clamp(16px,1vw+10px,19px)] text-sub">아르쎄의 공지와 이벤트 소식입니다.</p></div>
      <a class="{PILL}" href="news.html">전체 보기 {ARROW}</a>
    </div>
    <div class="grid gap-4 md:grid-cols-3">{''.join(post_card(d) for d in POSTS[:3])}</div>
  </div>
</section>
'''


PROSE = '[&>*+*]:mt-4 [&_h2]:mt-10 [&_h2]:text-[22px] [&_h2]:font-semibold [&_h2]:tracking-[-.02em] [&_h3]:mt-8 [&_h3]:text-[19px] [&_h3]:font-semibold [&_h4]:mt-6 [&_h4]:font-semibold [&_ul]:list-disc [&_ul]:pl-5 [&_ol]:list-decimal [&_ol]:pl-5 [&_li]:mt-1 [&_a]:underline [&_a]:underline-offset-4 [&_a]:text-bronze [&_img]:w-full [&_img]:h-auto [&_img]:rounded-xl [&_img]:my-6 [&_blockquote]:border-l-2 [&_blockquote]:border-bronze [&_blockquote]:pl-4 [&_blockquote]:text-sub [&_hr]:my-10 [&_hr]:border-line [&_strong]:font-semibold'
FIELD = 'w-full rounded-lg border border-line bg-white px-4 text-[16px] focus:outline-none focus:border-ink'


def comment_block(d):
    if d.get('comments') is False:
        return ''
    return f'''<section id="comments" class="mt-16 pt-10 border-t border-line" data-post="{d["slug"]}" aria-labelledby="cmT" hidden>
      <h2 id="cmT" class="text-[20px] font-semibold tracking-[-.02em]">댓글 <span class="text-bronze tabular-nums" data-cm-count></span></h2>
      <ol class="mt-6 grid gap-4" data-cm-list></ol>
      <p class="mt-6 text-[14px] text-sub" data-cm-empty hidden>아직 공개된 댓글이 없습니다.</p>
      <form class="mt-10 grid gap-3 rounded-2xl bg-white/70 border border-line p-6" data-cm-form novalidate>
        <label class="grid gap-1.5 text-[14px] font-medium">닉네임<input class="{FIELD} h-12" name="name" maxlength="20" autocomplete="nickname" required></label>
        <label class="grid gap-1.5 text-[14px] font-medium">댓글<textarea class="{FIELD} py-3 min-h-[120px] resize-y" name="body" maxlength="1000" required></textarea></label>
        <label class="absolute -left-[9999px] w-px h-px overflow-hidden" aria-hidden="true">홈페이지<input name="website" tabindex="-1" autocomplete="off"></label>
        <p class="text-[13px] text-sub leading-[1.7]">댓글은 원장님 확인 후 공개됩니다. 연락처 등 개인정보는 적지 말아 주세요. 닉네임과 댓글 내용의 처리는 <a class="underline underline-offset-4" href="privacy.html">개인정보처리방침</a>을 따릅니다.</p>
        <div class="flex flex-wrap items-center gap-4"><button class="{btn_cls('ink', 'sm', '!text-ivory')}" type="submit">댓글 남기기</button><p class="text-[14px]" role="status" data-cm-msg></p></div>
      </form>
    </section>'''


def news_pages():
    keep = {d['url'] for d in POSTS}
    for f in ROOT.glob('news-*.html'):
        if f.name not in keep:
            f.unlink()
    tab = 'inline-flex items-center h-10 px-5 rounded-full text-[14px] border border-line bg-ivory text-sub transition-colors duration-200 hover:border-ink hover:text-text aria-pressed:bg-ink aria-pressed:text-ivory aria-pressed:border-ink'
    tabs = ''.join(f'<button class="{tab}" type="button" data-news-tab="{v}" aria-pressed="{"true" if v == "" else "false"}">{t}</button>' for t, v in (('전체', ''), ('공지', '공지'), ('이벤트', '이벤트')))
    grid = ''.join(post_card(d) for d in POSTS) if POSTS else ''
    body = phero('corridor.webp', 'NEWS', '공지·이벤트', '아르쎄의 공지와 이벤트 소식을 전해 드립니다.', [('공지·이벤트', None)], '50% 50%') + f'''
<section class="{SEC}">
  <div class="{WRAP}">
    <nav class="flex flex-wrap gap-2 mb-8" aria-label="분류">{tabs}</nav>
    <div class="grid gap-4 sm:grid-cols-2 xl:grid-cols-3" data-news-grid>{grid}</div>
    <p class="py-20 text-center text-sub"{"" if not POSTS else " hidden"} data-news-empty>등록된 소식이 없습니다.</p>
  </div>
</section>
'''
    page('news.html', '공지·이벤트 | 아르쎄에스테틱', '아르쎄에스테틱의 공지와 이벤트 소식.', 'news', body)
    for i, d in enumerate(POSTS):
        t = d.get('thumbnail')
        hero_img = ''
        if t:
            src = t.lstrip('/') if t.startswith('/') else t
            hero_img = f'<img class="mt-10 w-full h-auto rounded-2xl" src="{esc(src)}" alt="{esc(d.get("title"))}">'
        desc = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html.unescape(clean_html(d.get('body'))))).strip()
        desc = esc((desc[:110] + '…') if len(desc) > 110 else desc) or esc(d.get('title'))
        body = f'''<article class="pt-[calc(var(--hh)+clamp(48px,6vw,88px))] pb-[clamp(96px,11vw,160px)]">
  <div class="{WRAP}"><div class="max-w-[760px] mx-auto">
    <nav class="text-[13px] text-sub" aria-label="현재 위치"><a class="underline underline-offset-[3px]" href="index.html">홈</a> <span aria-hidden="true">/</span> <a class="underline underline-offset-[3px]" href="news.html">공지·이벤트</a></nav>
    <div class="mt-6">{post_meta(d)}</div>
    <h1 class="mt-4 {SERIF} text-[clamp(26px,3vw,40px)] text-ink">{esc(d.get("title"))}</h1>
    <p class="mt-3 text-[14px] text-sub tabular-nums">{dot(d.get("date"))}</p>
    {hero_img}
    <div class="mt-10 text-[16px] leading-[1.85] {PROSE}">{clean_html(d.get("body"))}</div>
    {comment_block(d)}
    <div class="mt-16 flex justify-center"><a class="{PILL}" href="news.html">목록으로 {ARROW}</a></div>
  </div></div>
</article>
'''
        page(d['url'], f'{esc(d.get("title"))} | 아르쎄에스테틱', desc, 'news', body)
    index = [{'slug': d['slug'], 'title': str(d.get('title')), 'date': str(d.get('date') or ''), 'comments': d.get('comments') is not False} for d in POSTS]
    (ROOT / 'news-index.json').write_text(json.dumps(index, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


home = f'''{hero_slider()}
{notice_bar()}
<section class="grid lg:grid-cols-2">
  <div class="bg-beige flex flex-col items-center justify-center text-center px-gutter py-[clamp(80px,9vw,140px)] lg:min-h-[640px]" data-reveal>
    <h2 class="{DISP} text-[clamp(48px,5.4vw,80px)] text-ink">About Us</h2>
    <p class="mt-8 text-[clamp(17px,1.2vw+10px,21px)] font-semibold tracking-[-.02em] leading-[1.6] max-w-[22em]">윤곽관리 26년 경력의 조외현 대표원장이<br>직접 진단하고 관리합니다.</p>
    <p class="mt-5 text-[15px] text-sub leading-[1.8] max-w-[30em]">유행하는 시술 대신, 얼굴과 몸이 가진 본래의 균형을 해부학적으로 읽어내고 정돈하는 것. 처음에는 느리지만 시간이 갈수록 가속도가 붙는 변화를 지향합니다.</p>
    <a class="{PILL} mt-10" href="brand.html">View More {ARROW}</a>
  </div>
  <figure class="relative min-h-[360px] overflow-hidden" data-par><img class="absolute inset-0 w-full h-full object-cover" src="assets/interior-hero.webp" alt="아르쎄에스테틱 리셉션" loading="lazy" style="object-position:50% 50%"></figure>
</section>

<section class="{SEC}">
  <div class="{WRAP}">
    <div class="text-center mb-[clamp(40px,5vw,64px)]">
      <h2 class="{DISP} text-[clamp(44px,5vw,72px)] text-ink">Care Program</h2>
      <p class="mt-4 text-[clamp(16px,1vw+10px,19px)] text-sub">고민에 맞춘 네 가지 관리 프로그램</p>
    </div>
    <div class="grid grid-cols-2 gap-x-4 gap-y-10 sm:gap-x-6 sm:gap-y-12 2xl:grid-cols-4">
''' + '\n'.join(
    f'''      <a class="group block" href="{href}" data-reveal><figure class="aspect-[4/3] overflow-hidden rounded-xl bg-beige"><img class="w-full h-full object-cover transition-transform duration-[600ms] {EASE} group-hover:scale-[1.05]" src="assets/{img}" alt="{ALT.get(img, "")}" loading="lazy" style="object-position:{pos}"></figure><p class="mt-4 sm:mt-5 text-[16px] sm:text-[20px] font-semibold tracking-[-.02em]">{t}</p><p class="mt-1.5 text-[14px] text-sub">{d}</p><span class="{PILL} mt-5 h-10 px-5 text-[13px] group-hover:bg-ink group-hover:text-ivory group-hover:border-ink">View More {ARROW}</span></a>'''
    for href, img, pos, en, t, d in PCARDS) + f'''
    </div>
  </div>
</section>

{news_home()}<section id="reviews" class="{SEC} bg-mist" aria-labelledby="rvT">
  <div class="{WRAP}">
    <div class="text-center mb-[clamp(40px,5vw,64px)]">
      <h2 id="rvT" class="{DISP} text-[clamp(44px,5vw,72px)] text-ink">Review</h2>
      <p class="mt-4 text-[clamp(16px,1vw+10px,19px)] text-sub">네이버 플레이스에 고객님들이 직접 남겨주신 후기입니다.</p>
    </div>
    <div class="flex justify-between items-end gap-4 mb-5 text-[14px] text-sub"><p>Total <b class="text-bronze tabular-nums" data-count>{int(RV.get('total') or len(REVIEWS))}</b>건</p><a class="inline-flex items-center gap-1.5 hover:text-text" href="{NAVER}" target="_blank" rel="noopener">네이버에서 보기 {ARROW}</a></div>
    <div class="grid grid-flow-col auto-cols-[82%] gap-4 overflow-x-auto snap-x snap-mandatory [scrollbar-width:none] [&::-webkit-scrollbar]:hidden -mx-gutter px-gutter scroll-px-gutter md:mx-0 md:px-0 md:grid-flow-row md:auto-cols-auto md:grid-cols-2 xl:grid-cols-4 md:overflow-visible">
      {''.join(review_card(r, 'snap-start') for r in REVIEWS[:4])}
    </div>
    <div class="mt-12 text-center"><a class="{PILL}" href="review.html">후기 모두 보기 {ARROW}</a></div>
  </div>
</section>

{location_sec('location')}

<section class="pt-[clamp(80px,9vw,140px)] pb-[clamp(96px,11vw,160px)] bg-mist">
  <div class="{WRAP} text-center">
    <h2 class="text-[clamp(24px,2.4vw,34px)] font-semibold tracking-[-.03em]">나에게 맞는 관리 찾기</h2>
    <div class="mt-10 grid gap-3 grid-cols-2 lg:grid-cols-3 max-w-[960px] mx-auto">
''' + ''.join(
    f'''      <a class="flex items-center justify-between gap-3 min-h-[56px] px-5 rounded-md border border-line bg-ivory text-[15px] text-left transition-colors duration-200 hover:border-ink hover:bg-white" href="{h}">{t}{ARROW}</a>
''' for t, h in HOME_FIND) + '''    </div>
  </div>
</section>
'''
page('index.html', '아르쎄에스테틱 | 김해 장유 윤곽관리 · 조막얼굴메소드®', '윤곽관리 26년, 조외현 대표원장이 직접 진단하고 관리하는 김해 장유 아르쎄에스테틱. 해부학 기반 조막얼굴메소드®.', 'home', home)

VALS = [
    ('진단이 먼저입니다', '모든 관리는 대표원장의 1:1 진단에서 시작합니다. 얼굴 비율과 근육의 긴장, 생활 습관까지 살핀 뒤 필요한 관리만 제안합니다.'),
    ('해부학에 근거합니다', '한방피부미용학 석사, 국제 CIDESCO 자격을 바탕으로 근육과 근막의 구조를 따라 관리하는 조막얼굴메소드®를 개발했습니다.'),
    ('시술 없이 아름답게', '무언가를 더하기보다 본래의 균형을 회복하는 방식으로, 건강하고 자연스럽게 나이 드는 웰에이징을 지향합니다.'),
]
CV_EDU = [esc(x) for x in DIRECTOR['education']]
CV_CAREER = [esc(x) for x in DIRECTOR['career']]
CV_CERT = [(esc(c['name']), [esc(x) for x in c['sub']]) if c.get('sub') else esc(c['name']) for c in DIRECTOR['certificates']]
CV_UL = 'grid gap-2 text-[15px] text-sub'


def cv_list(items):
    out = ''
    for it in items:
        if isinstance(it, tuple):
            out += f'<li>{it[0]}<ul class="grid gap-1 mt-1.5 pl-4 text-[14px]">' + ''.join(f'<li>{x}</li>' for x in it[1]) + '</ul></li>'
        else:
            out += f'<li>{it}</li>'
    return f'<ul class="{CV_UL}">{out}</ul>'


GAL = [
    ('interior-hero.webp', 1500, 2000, '민트색 리셉션 데스크와 아르쎄 간판', '리셉션', False),
    ('lounge.webp', 1500, 2000, '핑크 벨벳 소파가 놓인 라운지', '라운지', False),
    ('mirror.webp', 2000, 1500, '조명이 들어간 타원형 거울과 화장대', '파우더룸', True),
    ('lounge-masks.webp', 1500, 2000, '얼굴 모형이 진열된 선반과 라운지', '라운지 · 얼굴 모형 선반', False),
]
CARE = [
    ('care-1', '원장이 장비로 목과 쇄골 라인을 관리하는 영상'),
    ('care-2', '원장이 장비로 어깨와 목을 관리하는 영상'),
    ('care-3', '원장이 얼굴 라인을 관리하는 영상'),
]
H4 = 'mb-3 text-[14px] font-bold text-bronze'

FEED = [('consult.webp', '60% 50%', '관리 전, 원장이', '직접 진단합니다', '얼굴 비율과 좌우 균형, 근육의 긴장도를 먼저 분석하고 지금 필요한 관리만 제안합니다.'), ('stock-drop.webp', '50% 45%', '정교한 손기술 위에', '엄선한 정품 장비', '프랑스 LPG®, 스페인 Termosalud 등 검증된 장비를 손기술과 함께 설계해 관리의 깊이를 더합니다.'), ('stock-serum.webp', '50% 60%', '대표원장이 직접,', '처음부터 끝까지.', '상담부터 관리, 사후 홈케어 가이드까지 한 분이 책임집니다.')]
CIRCLES = [('diag', 'DIAGNOSIS FIRST', '진단이 먼저입니다', '대표원장의 1:1 진단 후<br>필요한 관리만 제안합니다.'), ('anat', 'ANATOMY BASED', '해부학에 근거합니다', '근육과 근막의 구조를 따라<br>관리하는 조막얼굴메소드®'), ('well', 'WELL AGEING', '시술 없이 아름답게', '본래의 균형을 회복하는<br>웰에이징 관리'), ('one', 'ONE DIRECTOR', '처음부터 끝까지', '상담부터 관리, 홈케어 가이드까지<br>대표원장이 직접')]
CIRCLE_ICON = {'diag': '<path d="M12 4a4 4 0 0 1 4 4c0 3-4 5-4 5s-4-2-4-5a4 4 0 0 1 4-4z"/><path d="M6 20c1-3 3.5-4.5 6-4.5s5 1.5 6 4.5"/><path d="M17 8h3M18.5 6.5v3"/>', 'anat': '<path d="M12 3v18"/><path d="M8 6c-2 2-2 5 0 7M16 6c2 2 2 5 0 7"/><path d="M6 17c2 1.5 4 2 6 2s4-.5 6-2"/>', 'well': '<path d="M12 21c-4-3-7-6.5-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 3.5-3 7-7 10z"/><path d="M9 12h6M12 9v6"/>', 'one': '<circle cx="12" cy="8" r="3.5"/><path d="M5 20c1.2-3.5 3.8-5.5 7-5.5s5.8 2 7 5.5"/><path d="M4 4l2 2M20 4l-2 2"/>'}
FIND = [('붓기 · 비대칭 · 턱선', 'program-face.html'), ('탄력과 피부결', 'program-aging.html'), ('목 · 어깨 · 승모근', 'program-body.html'), ('산전 · 산후 회복', 'program-mom.html'), ('조막얼굴메소드®', 'method.html'), ('정품 장비', 'equipment.html')]
HL = 'bg-[linear-gradient(transparent_55%,#E6D3B8_55%)] px-1 -mx-1'


def feed_row(i, img, pos, t1, t2, d):
    rev = i % 2 == 1
    return f"""    <article class="grid items-center lg:grid-cols-2">
      <div class="px-gutter py-12 lg:py-0 {'lg:order-2 lg:pl-20' if rev else 'lg:pl-[max(var(--gutter),calc((100vw-1360px)/2+var(--gutter)))] lg:pr-20'}" data-reveal>
        <h3 class="text-[clamp(24px,2.2vw,34px)] font-semibold tracking-[-.03em] leading-[1.45]">{t1}<br><span class="{HL}">{t2}</span></h3>
        <p class="mt-6 text-sub text-[15px] leading-[1.85] max-w-[26em]">{d}</p>
      </div>
      <figure class="relative aspect-[4/3] lg:aspect-auto lg:h-[min(46vw,560px)] overflow-hidden bg-beige {'lg:order-1' if rev else ''}" data-par><img class="w-full h-full object-cover" src="assets/{img}" alt="{ALT.get(img, "")}" loading="lazy" style="object-position:{pos}"></figure>
    </article>"""


brand = f"""<section id="about" class="relative isolate overflow-hidden bg-espresso text-linen pt-[calc(var(--hh)+clamp(96px,12vw,180px))] pb-[clamp(120px,15vw,220px)] min-h-[100svh] flex items-center text-center before:content-[''] before:absolute before:inset-0 before:-z-[1] before:bg-[rgba(46,38,33,.62)]" aria-label="아르쎄의 철학">
  <div id="top" class="absolute inset-0 pointer-events-none"></div>
  <div class="absolute inset-0 -z-[2]" aria-hidden="true" data-par><img class="w-full h-full object-cover" src="assets/corridor.webp" alt="{ALT["corridor.webp"]}" loading="lazy" style="object-position:50% 40%"></div>
  <div class="{WRAP}">
    <h1 class="sr-only">아르쎄에스테틱 브랜드 소개</h1>
    <p class="text-[clamp(36px,5vw,72px)] font-semibold tracking-[-.04em] text-ivory">아르쎄에스테틱</p>
    <p class="mt-10 text-[clamp(15px,1vw+10px,18px)] text-ivory/85 leading-[2]">같은 골격이라도 씹는 습관, 자세, 순환 상태에 따라<br class="max-sm:hidden"> 얼굴의 윤곽은 달라집니다.<br><br>아르쎄는 무언가를 더하기보다<br class="max-sm:hidden"> 흩어진 균형을 제자리로 돌려놓습니다.</p>
    <p class="mt-10 text-[clamp(17px,1.2vw+10px,22px)] font-semibold text-champagne leading-[1.7]">처음에는 느리지만,<br>시간이 갈수록 가속도가 붙는 변화.</p>
  </div>
</section>
<section class="{SEC}">
  <div class="{WRAP}">
    <div class="grid grid-cols-2 lg:grid-cols-4 max-w-[1240px] mx-auto border-t border-text">
""" + ''.join(
    f"""      <div class="group relative pt-8 pb-10 px-5 sm:px-7 border-b border-line {'lg:border-r' if i < 3 else ''} {'max-lg:border-r' if i % 2 == 0 else ''} transition-colors duration-300 hover:bg-white" data-reveal><span class="absolute top-0 left-0 h-[2px] w-0 bg-bronze transition-[width] duration-500 ease-soft group-hover:w-full"></span><div class="flex items-start justify-between"><span class="font-display text-[clamp(36px,3.4vw,52px)] leading-none text-champagne">0{i + 1}</span><svg class="w-8 h-8 sm:w-9 sm:h-9 text-bronze" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{CIRCLE_ICON[ic]}</svg></div><p class="mt-8 font-mark text-[10px] sm:text-[11px] tracking-[.2em] text-bronze">{en}</p><p class="mt-2 text-[16px] sm:text-[19px] font-semibold tracking-[-.02em]">{t}</p><p class="mt-3 text-[13px] sm:text-[14px] text-sub leading-[1.7]">{d.replace('<br>', ' ')}</p></div>
""" for i, (ic, en, t, d) in enumerate(CIRCLES)) + f"""    </div>
  </div>
</section>
<section id="space" class="py-[clamp(96px,10vw,140px)] bg-mist" aria-labelledby="spaceT">
  <div class="{WRAP} text-center mb-10">
    <h2 id="spaceT" class="{SERIF} text-[clamp(26px,2.6vw,38px)]">아르쎄의 공간</h2>
    <p class="mt-3 {SUB_TEXT}">밝고 깨끗한 공간에서, 관리에만 집중하세요.</p>
  </div>
  <div class="{WRAP} max-w-[1100px]">
    <div class="relative" id="gal" aria-roledescription="carousel" aria-label="매장 사진">
      <div class="relative aspect-[4/3] md:aspect-[16/9] overflow-hidden rounded-2xl bg-beige">
""" + ''.join(
    f"""        <figure class="group absolute inset-0 opacity-0 transition-opacity duration-700 {EASE} [&.on]:opacity-100{' on' if i == 0 else ''}" data-slide aria-hidden="{'false' if i == 0 else 'true'}"><img class="w-full h-full object-cover scale-[1.03] transition-transform duration-[4000ms] ease-out group-[.on]:scale-100" src="assets/{src}" width="{w}" height="{h}" alt="{alt}" loading="lazy"><figcaption class="absolute left-1/2 bottom-5 -translate-x-1/2 rounded-full bg-[rgba(58,48,41,.72)] text-ivory text-[14px] px-6 py-1.5 backdrop-blur-sm">{cap}</figcaption></figure>
""" for i, (src, w, h, alt, cap, wide) in enumerate(GAL)) + f"""      </div>
      <button class="absolute left-2 md:-left-6 top-1/2 -translate-y-1/2 w-12 h-12 rounded-full bg-white/80 backdrop-blur grid place-items-center text-ink shadow-[0_4px_16px_rgba(52,41,32,.12)]" type="button" data-gal="prev" aria-label="이전 사진"><svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M11 3 L5 9 L11 15"/></svg></button>
      <button class="absolute right-2 md:-right-6 top-1/2 -translate-y-1/2 w-12 h-12 rounded-full bg-white/80 backdrop-blur grid place-items-center text-ink shadow-[0_4px_16px_rgba(52,41,32,.12)]" type="button" data-gal="next" aria-label="다음 사진"><svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M7 3 L13 9 L7 15"/></svg></button>
      <div class="flex justify-center gap-2 mt-6">""" + ''.join(
    f'<button class="h-1.5 rounded-full bg-mute transition-all duration-300 w-1.5 [&.on]:w-6 [&.on]:bg-bronze{" on" if i == 0 else ""}" type="button" data-gal-dot aria-label="{i + 1}번째 사진"></button>'
    for i in range(len(GAL))) + f"""</div>
    </div>
  </div>
</section>
<section class="py-[clamp(48px,6vw,96px)]">
  <div class="grid gap-[clamp(24px,4vw,64px)]">
""" + '\n'.join(feed_row(i, *r) for i, r in enumerate(FEED)) + f"""
  </div>
</section>
<section id="care" class="py-[clamp(96px,10vw,140px)] bg-mist" aria-labelledby="careT">
  <div class="{WRAP} flex flex-wrap justify-between items-end gap-x-10 gap-y-3 mb-10">
    <h2 id="careT" class="{SERIF} text-[clamp(26px,2.6vw,38px)]">관리 현장</h2>
    <p class="{SUB_TEXT}">원장이 직접, 처음부터 끝까지 관리합니다.</p>
  </div>
  <div class="flex gap-4 overflow-x-auto snap-x snap-mandatory [scrollbar-width:none] [&::-webkit-scrollbar]:hidden px-gutter scroll-px-gutter lg:max-w-site lg:mx-auto lg:justify-center lg:overflow-visible" id="careRow">
""" + ''.join(
    f"""    <figure data-reveal class="flex-[0_0_min(64vw,300px)] snap-start aspect-[9/16] rounded-[4px] overflow-hidden bg-beige lg:flex-[1_1_0] lg:max-w-[340px]"><video class="block w-full h-full object-cover" poster="assets/{n}.jpg" muted loop playsinline preload="none" aria-label="{a}"><source src="assets/{n}.mp4" type="video/mp4"><source src="assets/{n}.webm" type="video/webm"></video></figure>
""" for n, a in CARE) + f"""  </div>
</section>
<section class="{SEC}">
  <div class="{WRAP} text-center">
    <h2 class="{SERIF} text-[clamp(26px,2.6vw,38px)]">고민에 맞춘 관리 프로그램</h2>
    <div class="mt-10 grid gap-3 grid-cols-2 lg:grid-cols-3 max-w-[960px] mx-auto">
""" + ''.join(
    f"""      <a class="flex items-center justify-between gap-3 min-h-[56px] px-5 rounded-md border border-line bg-ivory text-[15px] text-left transition-colors duration-200 hover:border-ink hover:bg-white" href="{h}">{t}{ARROW}</a>
""" for t, h in FIND) + f"""    </div>
  </div>
</section>
{ctaband('대표원장이 직접, 처음부터 끝까지.', '상담부터 관리, 사후 홈케어 가이드까지 한 분이 책임집니다.')}
"""
page('brand.html', '브랜드 소개 | 아르쎄에스테틱', '얼굴을 더하지 않고 흩어진 균형을 바로잡는 김해 장유 윤곽 전문 에스테틱, 아르쎄. 대표원장 조외현 소개와 공간.', 'brand', brand)

STATS = [(esc(x['number']), esc(x['en']), esc(x['label'])) for x in DIRECTOR['stats']]
CV_BLOCKS = [('EDUCATION', '학력 · 직위', CV_EDU), ('CAREER', '경력', CV_CAREER), ('LICENSE', '자격 · 연수', CV_CERT)]


def cv_rows(items):
    out = ''
    for it in items:
        if isinstance(it, tuple):
            out += f'<li class="py-4 border-b border-line">{it[0]}<ul class="mt-2 grid gap-1 pl-4 text-[14px] text-sub">' + ''.join(f'<li>· {x}</li>' for x in it[1]) + '</ul></li>'
        else:
            out += f'<li class="py-4 border-b border-line">{it}</li>'
    return out


director = phero('interior-hero.webp', 'DIRECTOR', '원장 약력', '시술 없이 자연스럽게, 건강하고 아름답게 나이 드는 관리.', [('ARCÉ', 'brand.html'), ('원장 약력', None)], '50% 50%') + f"""
<section class="{SEC}">
  <div class="{WRAP}">
    <div class="text-center">
      <p class="font-mark text-[13px] tracking-[.3em] text-bronze">JO OE HYUN</p>
      <h2 class="mt-4 {SERIF} text-[clamp(30px,3vw,44px)]">조외현 <span class="text-[.5em] text-sub tracking-normal">대표원장</span></h2>
      <p class="mt-6 {SERIF} text-[clamp(18px,1.4vw,22px)] text-sub">“시술 없이 자연스럽게,<br>건강하고 아름답게 나이 드는 관리.”</p>
    </div>
    <div class="mt-[clamp(56px,7vw,96px)] grid gap-4 md:grid-cols-3 max-w-[1080px] mx-auto">
""" + ''.join(
    f"""      <div class="text-center py-10 rounded-2xl bg-mist" data-reveal><p class="font-display text-[clamp(44px,5vw,72px)] leading-none text-bronze tabular-nums"{' data-count' if n.isdigit() else ''}>{n}</p><p class="mt-3 font-mark text-[11px] tracking-[.3em] text-text">{en}</p><p class="mt-2 text-[14px] text-sub">{d}</p></div>
""" for n, en, d in STATS) + f"""    </div>
  </div>
</section>
<section class="{SEC} bg-mist">
  <div class="{WRAP} grid gap-[clamp(64px,7vw,104px)] max-w-[1080px]">
""" + ''.join(
    f"""    <div class="grid gap-6 lg:grid-cols-[280px_minmax(0,1fr)] lg:gap-16" data-reveal>
      <div><p class="font-mark text-[12px] tracking-[.3em] text-bronze">{en}</p><h3 class="mt-3 {SERIF} text-[clamp(22px,2vw,30px)]">{t}</h3></div>
      <ul class="border-t border-text text-[16px]">{cv_rows(items)}</ul>
    </div>
""" for en, t, items in CV_BLOCKS) + f"""  </div>
</section>
{ctaband('대표원장이 직접, 처음부터 끝까지.', '상담부터 관리, 사후 홈케어 가이드까지 한 분이 책임집니다.')}
"""
page('director.html', '원장 약력 | 아르쎄에스테틱', '아르쎄에스테틱 조외현 대표원장 약력. 에스테틱 업계 26년, 국제 시데스코(CIDESCO) 자격, 한방피부미용학 석사.', 'brand', director)

METHOD_WHY = [('진단', '대표원장의 1:1 얼굴 진단으로 시작합니다'), ('흐름', '저작근·광대 주변·목까지 이어지는 흐름을 함께 관리합니다'), ('설계', '필요한 경우 정품 장비를 더해 관리의 깊이를 설계합니다')]
method = f"""<section id="top" class="relative isolate flex items-center justify-center text-center min-h-[min(70svh,620px)] overflow-hidden bg-ink text-white before:content-[''] before:absolute before:inset-0 before:-z-[1] before:bg-[rgba(46,38,33,.5)]">
  <div class="absolute inset-0 -z-[2]" aria-hidden="true" data-par><img class="w-full h-full object-cover will-change-transform" src="assets/method-3.webp" alt="{ALT["method-3.webp"]}" style="object-position:50% 50%"></div>
  <div class="{WRAP} pt-hh">
    <p class="{DISP} text-[clamp(44px,6vw,88px)]">Signature Method</p>
    <h1 class="mt-3 text-[clamp(18px,1.4vw+10px,24px)] font-semibold tracking-[-.02em]">조막얼굴메소드<sup class="text-[.55em]">®</sup></h1>
    <p class="mt-3 text-[clamp(14px,.6vw+11px,17px)] text-white/80 max-w-[34em] mx-auto leading-[1.7]">해부학을 기반으로 대표원장이 직접 개발하고 상표로 등록한 아르쎄만의 윤곽관리 프로토콜입니다.</p>
  </div>
  <div class="absolute left-1/2 bottom-6 -translate-x-1/2 flex flex-col items-center gap-2 text-white/70" aria-hidden="true"><span class="font-display text-[14px] tracking-[.08em]">Scroll down</span><span class="block w-px h-8 bg-white/50"></span></div>
</section>
<section class="{SEC}">
  <div class="{WRAP} grid gap-10 items-center lg:grid-cols-2 lg:gap-20">
    <figure class="aspect-[4/5] max-h-[620px] w-full overflow-hidden rounded-2xl bg-beige" data-reveal data-par><img class="w-full h-full object-cover" src="assets/consult.webp" alt="대표원장이 상담실에서 고객과 마주 앉아 상담하는 모습" loading="lazy" style="object-position:60% 50%"></figure>
    <div data-reveal>
      <h2 class="text-[clamp(26px,2.6vw,38px)] font-semibold tracking-[-.03em] leading-[1.4]">얼굴 라인은<br><span class="{HL}">근육과 근막이 만듭니다</span></h2>
      <p class="mt-6 font-display text-[48px] leading-[.5] text-champagne" aria-hidden="true">“</p>
      <p class="mt-3 text-[16px] leading-[1.85] max-w-[32em]">같은 골격이라도 씹는 습관, 자세, 순환 상태에 따라 얼굴의 윤곽은 달라집니다. 조막얼굴메소드®는 윤곽을 흐트러뜨리는 원인을 해부학적으로 찾아 근육과 근막의 균형을 바로잡는 데 집중합니다.</p>
      <ol class="mt-10 border-t border-text">""" + ''.join(
    f'<li class="grid grid-cols-[56px_64px_minmax(0,1fr)] items-baseline gap-2 py-5 border-b border-line"><span class="font-display text-[22px] text-champagne">0{i + 1}</span><b class="text-[16px] font-semibold text-bronze">{k}</b><span class="text-[15px] leading-[1.7]">{v}</span></li>'
    for i, (k, v) in enumerate(METHOD_WHY)) + f"""</ol>
    </div>
  </div>
</section>
{method_sec().replace('<h2 id="methodT" class="' + SERIF + ' text-[clamp(28px,3vw,44px)] [&_sup]:text-[.4em] [&_sup]:font-normal [&_sup]:align-top [&_sup]:ml-0.5">조막얼굴메소드<sup>®</sup></h2>', '<h2 id="methodT" class="' + DISP + ' text-[clamp(44px,5vw,72px)] text-ivory">Program Order</h2>')}
<section class="{SEC} bg-mist" id="result">
  <div class="{WRAP}">
    <div class="text-center mb-[clamp(40px,5vw,64px)]">
      <h2 class="{DISP} text-[clamp(44px,5vw,72px)] text-ink">Before &amp; After</h2>
      <p class="mt-4 text-[clamp(16px,1vw+10px,19px)] text-sub">가운데 손잡이를 좌우로 움직여 관리 전후의 얼굴 라인을 비교해 보세요.</p>
    </div>
    {ba_solo()}
  </div>
</section>
<section class="{SEC} text-center">
  <div class="{WRAP}">
    <img class="mx-auto w-auto h-[72px]" src="assets/logo.webp" width="260" height="267" alt="{ALT["logo.webp"]}" loading="lazy">
    <h2 class="mt-8 text-[clamp(22px,2.2vw,32px)] font-semibold tracking-[-.03em]">내 얼굴의 균형, 진단부터 받아보세요.</h2>
    <p class="mt-3 text-sub">조막얼굴메소드® 상담은 대표원장이 직접 진행합니다.</p>
    <a class="{PILL} mt-8 bg-ink text-ivory border-ink hover:bg-bronze hover:border-bronze js-kakao" href="#">카카오톡 예약 {ARROW}</a>
  </div>
</section>
"""
page('method.html', '조막얼굴메소드® | 아르쎄에스테틱', '해부학 기반으로 대표원장이 직접 개발하고 상표 등록한 아르쎄의 윤곽관리 프로토콜, 조막얼굴메소드®.', 'method', method, 'assets/interior-hero.webp')


PROGRAM_TABS = [('program-face.html', '페이스 윤곽 케어'), ('program-aging.html', '안티에이징 케어'), ('program-body.html', '바디 밸런스 케어'), ('program-mom.html', '산전·산후 케어')]
PROGRAM_EXTRA = {
    'program-face.html': ('Face Contour', 'method-3.webp', '50% 55%'),
    'program-aging.html': ('Anti-Aging', 'consult.webp', '60% 50%'),
    'program-body.html': ('Body Balance', 'method-2.webp', '50% 45%'),
    'program-mom.html': ('Prenatal Care', 'interior-hero.webp', '50% 50%'),
}
DEVICES = {
    'lpg': ('eq-lpg.webp', 'LPG® · FRANCE', 'LPG® 알리안스', '롤러와 음압으로 피부와 피하 조직을 부드럽게 자극해, 뭉친 조직을 풀고 순환을 돕는 엔더몰로지 장비입니다.', ['롤러 + 음압(흡입)을 이용한 기계적 자극', '바디 라인, 셀룰라이트, 얼굴 탄력']),
    'thermawave': ('eq-thermawave.webp', 'LPHYSIO · WELLNESS DEVICE', '써마웨이브™', '따뜻한 열감을 이용해 얼굴과 바디의 라인, 탄력을 함께 관리하는 장비입니다.', ['열감을 이용한 관리', '얼굴 라인, 바디 라인']),
    'zionic': ('eq-zionic.webp', 'TERMOSALUD · SPAIN', '자이오닉', '깊게 회전하는 마사지와 고주파 열을 동시에 전달하는 바디 컨투어링 장비입니다.', ['회전 마사지(MARP) + 470kHz 모노폴라 고주파', '복부, 허벅지, 엉덩이 등 바디']),
}
CHECK = '<svg class="w-4 h-4 mt-1 flex-none text-bronze" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M3 8.5l3 3 7-7"/></svg>'


def program(fn, img, pos, en, title, desc, intro, recs, steps, devices, note, care):
    disp, oimg, opos = PROGRAM_EXTRA[fn]
    src = img.lstrip('/') if img.startswith('/') else 'assets/' + img
    alt = ALT.get(src.rsplit('/', 1)[-1]) or f'{title} 이미지'
    tabs = ''.join(
        f'<a class="inline-flex items-center h-10 px-5 rounded-full text-[14px] border transition-colors duration-200 {"bg-ink text-ivory border-ink" if h == fn else "bg-ivory border-line text-sub hover:border-ink hover:text-text"}" href="{h}"{" aria-current=page" if h == fn else ""}>{t}</a>'
        for h, t in PROGRAM_TABS)
    dev_names = ' · '.join(DEVICES[h][2] for _, h in devices) if devices else '손기술 중심'
    info = [('진행', '대표원장 1:1'), ('과정', f'{len(steps)} Steps'), ('장비', dev_names)]
    info_html = ''.join(
        f'<div class="px-3 text-center"><p class="font-display text-[15px] text-bronze">{k}</p><p class="mt-1 text-[14px] font-medium">{v}</p></div>'
        for k, v in info)
    rec = ''.join(f'<li class="flex gap-3 py-3.5 border-b border-line last:border-b-0">{CHECK}<span>{r}</span></li>' for r in recs)
    st = ''.join(
        f'<li class="flex gap-4 items-start" data-reveal><span class="flex-none inline-flex items-center h-7 px-3 rounded-full border border-champagne/60 font-display text-[13px] tracking-[.06em] text-champagne">STEP {i + 1}</span><div><p class="text-[17px] font-semibold">{t}</p><p class="mt-1 text-[14px] text-linen/70 leading-[1.7]">{d}</p></div></li>'
        for i, (t, d) in enumerate(steps))
    dev_cards = ''.join(
        f'''<article class="grid sm:grid-cols-[200px_minmax(0,1fr)] gap-6 items-center rounded-2xl bg-white p-6" data-reveal>
          <div class="aspect-[16/10] sm:aspect-square rounded-xl bg-mist grid place-items-center p-4 overflow-hidden"><img class="max-h-full max-w-full object-contain" src="assets/{DEVICES[h][0]}" alt="{DEVICES[h][2]}" loading="lazy"></div>
          <div><p class="font-mark text-[12px] tracking-[.14em] text-bronze">{DEVICES[h][1]}</p><h3 class="mt-1.5 text-[20px] font-semibold tracking-[-.02em]">{DEVICES[h][2]}</h3><p class="mt-2 text-[14px] text-sub leading-[1.7]">{DEVICES[h][3]}</p>
            <ul class="mt-3 grid gap-1 text-[14px]">{''.join(f'<li class="flex gap-2">{CHECK}<span>{x}</span></li>' for x in DEVICES[h][4])}</ul>
            <a class="{PILL} mt-4 h-9 px-4 text-[13px]" href="equipment.html#{h}">장비 자세히 {ARROW}</a></div>
        </article>''' for _, h in devices)
    devsec = f'''<section class="{SEC} bg-mist">
  <div class="{WRAP}">
    <div class="text-center mb-[clamp(40px,5vw,64px)]">
      <h2 class="{DISP} text-[clamp(44px,5vw,72px)] text-ink">Knowhow</h2>
      <p class="mt-4 text-[clamp(16px,1vw+10px,19px)] text-sub">상태에 따라 손기술에 정품 장비를 더해 관리합니다.</p>
    </div>
    <div class="grid gap-4 lg:grid-cols-2">{dev_cards}</div>
  </div>
</section>''' if devices else ''
    notep = f'<p class="mt-5 text-[13px] text-sub leading-[1.7] text-center">{note}</p>' if note else ''
    body = f'''<section id="top" class="relative isolate flex items-center justify-center text-center min-h-[min(70svh,620px)] overflow-hidden bg-ink text-white before:content-[''] before:absolute before:inset-0 before:-z-[1] before:bg-[rgba(46,38,33,.45)]">
  <div class="absolute inset-0 -z-[2]" aria-hidden="true" data-par><img class="w-full h-full object-cover will-change-transform" src="{src}" alt="{alt}" style="object-position:{pos}"></div>
  <div class="{WRAP} pt-hh">
    <p class="{DISP} text-[clamp(44px,6vw,88px)]">{disp}</p>
    <h1 class="mt-3 text-[clamp(18px,1.4vw+10px,24px)] font-semibold tracking-[-.02em]">{title}</h1>
    <p class="mt-3 text-[clamp(14px,.6vw+11px,17px)] text-white/80 max-w-[34em] mx-auto leading-[1.7]">{desc}</p>
  </div>
  <div class="absolute left-1/2 bottom-6 -translate-x-1/2 flex flex-col items-center gap-2 text-white/70" aria-hidden="true"><span class="font-display text-[14px] tracking-[.08em]">Scroll down</span><span class="block w-px h-8 bg-white/50"></span></div>
</section>
<nav class="flex flex-wrap justify-center gap-2 px-gutter pt-10" aria-label="관리 프로그램">{tabs}</nav>
<section class="{SEC}">
  <div class="{WRAP} grid gap-10 items-center lg:grid-cols-2 lg:gap-20">
    <figure class="aspect-[4/5] max-h-[620px] w-full overflow-hidden rounded-2xl bg-beige" data-reveal data-par><img class="w-full h-full object-cover" src="{src}" alt="{alt}" loading="lazy" style="object-position:{pos}"></figure>
    <div data-reveal>
      <h2 class="text-[clamp(26px,2.6vw,38px)] font-semibold tracking-[-.03em] text-bronze">{title}</h2>
      <p class="mt-6 font-display text-[48px] leading-[.5] text-champagne" aria-hidden="true">“</p>
      {''.join(f'<p class="mt-3 text-[16px] leading-[1.85] max-w-[32em]">{x}</p>' for x in intro)}
      <div class="mt-10 grid grid-cols-3 divide-x divide-line border-y border-line py-5">{info_html}</div>
    </div>
  </div>
</section>
<section class="pb-[clamp(96px,11vw,160px)]">
  <div class="{WRAP} max-w-[760px]">
    <h2 class="text-center text-[clamp(22px,2vw,30px)] font-semibold tracking-[-.03em]">이런 분께 추천해요</h2>
    <ul class="mt-8 rounded-2xl bg-white px-6 sm:px-10 py-3 text-[16px]" data-reveal>{rec}</ul>
    {notep}
  </div>
</section>
<section class="{SEC} bg-espresso text-linen overflow-hidden">
  <div class="{WRAP} grid gap-12 items-center lg:grid-cols-[5fr_6fr] lg:gap-20">
    <figure class="aspect-[4/3] lg:aspect-[4/5] overflow-hidden rounded-2xl bg-ink" data-reveal data-par><img class="w-full h-full object-cover" src="assets/{oimg}" alt="{ALT.get(oimg, "")}" loading="lazy" style="object-position:{opos}"></figure>
    <div>
      <h2 class="{DISP} text-[clamp(44px,5vw,72px)] text-ivory">Program Order</h2>
      <ol class="mt-10 grid gap-7">{st}</ol>
    </div>
  </div>
</section>
{devsec}
<section class="{SEC} text-center">
  <div class="{WRAP}">
    <img class="mx-auto w-auto h-[72px]" src="assets/logo.webp" width="260" height="267" alt="{ALT["logo.webp"]}" loading="lazy">
    <h2 class="mt-8 text-[clamp(22px,2.2vw,32px)] font-semibold tracking-[-.03em]">{title}, 상담으로 시작하세요.</h2>
    <p class="mt-3 text-sub">현재 상태를 진단한 뒤 필요한 관리와 회차를 안내해 드립니다.</p>
    <a class="{PILL} mt-8 bg-ink text-ivory border-ink hover:bg-bronze hover:border-bronze js-kakao" href="#">카카오톡 예약 {ARROW}</a>
  </div>
</section>
'''
    page(fn, f'{title} | 아르쎄에스테틱', desc, 'program', body, src)


PROGRAM_PAGES = [
    ('program-face.html', 'face', 'FACE CONTOUR CARE', '페이스 윤곽 케어'),
    ('program-aging.html', 'aging', 'NATURAL ANTI-AGING CARE', '안티에이징 케어'),
    ('program-body.html', 'body', 'BODY BALANCE CARE', '바디 밸런스 케어'),
    ('program-mom.html', 'mom', 'PRENATAL &amp; POSTPARTUM CARE', '산전·산후 케어'),
]
for fn, key, en, title in PROGRAM_PAGES:
    d = load(f'programs/{key}.json')
    img = d.get('image') or '/assets/corridor.webp'
    program(fn, img, '50% 50%' if '/uploads/' in img else d.get('image_pos') or '50% 50%', en, title,
            esc(d.get('summary')),
            [para(x) for x in d.get('intro') or []],
            [esc(x) for x in d.get('recommend') or []],
            [(esc(x.get('title')), esc(x.get('text'))) for x in d.get('steps') or []],
            [(DEVICES[k][2], k) for k in d.get('devices') or [] if k in DEVICES],
            esc(d.get('note')), title)

EQ_ORDER = [('lpg', '붓기와 뭉침이 잦고 바디 라인이 고민인 분'), ('thermawave', '탄력 저하와 처짐이 고민인 분'), ('zionic', '셀룰라이트, 붓기, 처진 바디 라인이 고민인 분')]


def eq_slide(i, key):
    img, brand_, name, one, facts = DEVICES[key]
    return f"""<li class="group/eq absolute top-0 left-1/2 w-[64%] sm:w-[44%] lg:w-[34%] h-full -translate-x-1/2 transition-[transform,opacity,filter] duration-700 ease-soft opacity-0 pointer-events-none data-[pos=c]:opacity-100 data-[pos=c]:pointer-events-auto data-[pos=l]:opacity-50 data-[pos=r]:opacity-50 data-[pos=l]:blur-[3px] data-[pos=r]:blur-[3px] data-[pos=l]:-translate-x-[150%] data-[pos=r]:translate-x-[50%] data-[pos=l]:scale-[.82] data-[pos=r]:scale-[.82] data-[pos=l]:pointer-events-auto data-[pos=r]:pointer-events-auto data-[pos=l]:cursor-pointer data-[pos=r]:cursor-pointer" data-eqs="{i}" data-pos="{'c' if i == 0 else 'r' if i == 1 else 'l'}" role="group" aria-roledescription="slide" aria-label="{name}">
        <div class="relative h-full rounded-3xl bg-white shadow-[0_20px_50px_rgba(52,41,32,.08)]"><img class="absolute inset-[9%] w-[82%] h-[82%] object-contain drop-shadow-[0_18px_24px_rgba(52,41,32,.14)]" src="assets/{img}" alt="{name}" loading="lazy"></div>
      </li>"""


def eq_detail(i, key, who):
    img, brand_, name, one, facts = DEVICES[key]
    tags = ''.join(f'<span class="inline-flex items-center h-8 px-3.5 rounded-full border border-bronze/40 text-[13px] text-bronze">#{x}</span>' for x in facts)
    return f"""<div class="{'' if i == 0 else 'hidden '}text-center animate-swap" data-eqd="{i}" id="{key}">
        <p class="font-mark text-[12px] tracking-[.18em] text-bronze">{brand_}</p>
        <h2 class="mt-3 text-[clamp(26px,2.6vw,38px)] font-semibold tracking-[-.03em]">{name}</h2>
        <p class="mt-4 text-[16px] text-sub leading-[1.8] max-w-[34em] mx-auto">{one}</p>
        <div class="mt-6 flex flex-wrap justify-center gap-2">{tags}</div>
        <p class="mt-6 inline-flex gap-2 text-[15px]">{CHECK}<span>이런 분께 · {who}</span></p>
      </div>"""


ARR_BTN = 'w-12 h-12 rounded-full bg-white grid place-items-center text-ink shadow-[0_4px_16px_rgba(52,41,32,.12)] transition-colors hover:bg-ink hover:text-ivory'
eq = f"""<section id="top" class="relative isolate flex items-center justify-center text-center min-h-[min(70svh,620px)] overflow-hidden bg-ink text-white before:content-[''] before:absolute before:inset-0 before:-z-[1] before:bg-[rgba(46,38,33,.45)]">
  <div class="absolute inset-0 -z-[2]" aria-hidden="true" data-par><img class="w-full h-full object-cover will-change-transform" src="assets/interior-hero.webp" alt="{ALT["interior-hero.webp"]}" style="object-position:50% 40%"></div>
  <div class="{WRAP} pt-hh">
    <p class="{DISP} text-[clamp(44px,6vw,88px)]">Technology We Use</p>
    <h1 class="mt-3 text-[clamp(18px,1.4vw+10px,24px)] font-semibold tracking-[-.02em]">손기술 위에, 정품 장비</h1>
    <p class="mt-3 text-[clamp(14px,.6vw+11px,17px)] text-white/80">엄선한 프리미엄 장비로 관리의 깊이를 더합니다.</p>
  </div>
  <div class="absolute left-1/2 bottom-6 -translate-x-1/2 flex flex-col items-center gap-2 text-white/70" aria-hidden="true"><span class="font-display text-[14px] tracking-[.08em]">Scroll down</span><span class="block w-px h-8 bg-white/50"></span></div>
</section>
<section id="eqCarousel" class="{SEC} bg-mist overflow-hidden" aria-roledescription="carousel" aria-label="장비 소개">
  <div class="{WRAP}">
    <div class="flex justify-center gap-2 mb-12" role="tablist" aria-label="장비 선택">""" + ''.join(
    f'<button class="inline-flex items-center h-10 px-5 rounded-full text-[14px] border border-line bg-ivory text-sub transition-colors duration-200 hover:text-text aria-selected:bg-ink aria-selected:text-ivory aria-selected:border-ink" type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-eqt="{i}">{DEVICES[k][2]}</button>'
    for i, (k, _) in enumerate(EQ_ORDER)) + f"""</div>
    <div class="relative">
      <ul class="relative h-[clamp(300px,42vw,520px)] touch-pan-y select-none" id="eqTrack">
      """ + ''.join(eq_slide(i, k) for i, (k, _) in enumerate(EQ_ORDER)) + f"""
      </ul>
      <button class="absolute left-0 lg:left-[8%] top-1/2 -translate-y-1/2 z-10 {ARR_BTN}" type="button" data-eqnav="-1" aria-label="이전 장비"><svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M11 3 L5 9 L11 15"/></svg></button>
      <button class="absolute right-0 lg:right-[8%] top-1/2 -translate-y-1/2 z-10 {ARR_BTN}" type="button" data-eqnav="1" aria-label="다음 장비"><svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M7 3 L13 9 L7 15"/></svg></button>
    </div>
    <div class="mt-12" aria-live="polite">
      """ + ''.join(eq_detail(i, k, w) for i, (k, w) in enumerate(EQ_ORDER)) + f"""
    </div>
  </div>
</section>
""" + ctaband('어떤 장비가 맞을지, 상담으로 정해 드립니다.', '피부와 체형 상태에 따라 손기술과 장비를 함께 설계합니다.')
page('equipment.html', '장비 소개 | 아르쎄에스테틱', '프랑스 LPG® 알리안스, 써마웨이브™, 스페인 Termosalud 자이오닉. 아르쎄에스테틱의 프리미엄 장비.', 'equipment', eq, 'assets/eq-lpg.webp')

review = phero('lounge-masks.webp', 'REVIEW', '고객후기', '네이버 플레이스에 고객님들이 직접 남겨주신 방문자 리뷰입니다.', [('고객후기', None)], '50% 60%') + f'''
<section id="reviews" class="{SEC}" aria-labelledby="rvT">
  <div class="{WRAP}">
    <div class="text-center mb-[clamp(40px,5vw,64px)]">
      <h2 id="rvT" class="text-[clamp(28px,2.8vw,40px)] font-semibold tracking-[-.03em]">방문자 리뷰</h2>
      <p class="mt-3 text-[clamp(15px,.6vw+12px,18px)] text-sub">네이버 플레이스에 고객님들이 직접 남겨주신 후기입니다.</p>
    </div>
    <div class="flex justify-between items-end gap-4 mb-5 text-[14px] text-sub"><p>Total <b class="text-bronze tabular-nums" data-count>{int(RV.get('total') or len(REVIEWS))}</b>건</p><a class="inline-flex items-center gap-1.5 hover:text-text" href="{NAVER}" target="_blank" rel="noopener">네이버에서 보기 {ARROW}</a></div>
    <div class="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
{chr(10).join(review_card(r) for r in REVIEWS)}
    </div>
  </div>
</section>
<section class="{SEC} bg-beige">
  <div class="{WRAP}">
    {sh('BEFORE &amp; AFTER', '관리 전후 비교')}
    {ba_solo()}
  </div>
</section>
{ctaband('다음 후기의 주인공이 되어 보세요.', '1:1 상담으로 지금 상태에 맞는 관리를 안내해 드립니다.')}
'''
page('review.html', '고객후기 | 아르쎄에스테틱', '네이버 플레이스 방문자 리뷰 133건. 아르쎄에스테틱 고객후기.', 'review', review, 'assets/lounge-masks.webp')

F_LABEL = 'block text-[14px] font-medium mb-2'
F_INPUT = f'w-full h-16 border-0 border-b-[1.5px] border-line p-0 text-[22px] bg-transparent rounded-none transition-colors duration-200 {EASE} placeholder:text-mute focus:outline-none focus:border-bronze group-[.err]:border-error'
F_MSG = 'hidden mt-2 text-[13px] text-error group-[.err]:block'

contact = phero('entrance.webp', 'CONTACT &amp; LOCATION', '상담·오시는 길', '상담은 대표원장이 직접 진행합니다. 편하신 방법으로 문의해 주세요.', [('상담·오시는 길', None)], '50% 45%') + notice_bar() + f'''
<section id="reserve" class="py-[clamp(120px,14vw,200px)]" aria-labelledby="resvT">
  <div class="group/resv {WRAP} grid gap-14 lg:grid-cols-[6fr_5fr] lg:gap-24" id="resvBox">
    <div>
      <h2 id="resvT" class="{SERIF} text-[clamp(26px,2.6vw,38px)]">상담 문의</h2>
      <p class="mt-4 text-[clamp(16px,1vw+11px,20px)] text-sub">상담 후 결정하셔도 괜찮습니다.</p>
      <figure class="hidden lg:block mt-10 max-w-[420px] aspect-[4/5] overflow-hidden rounded-[4px] bg-beige" data-ph data-par><img class="w-full h-full object-cover" src="assets/consult.webp" width="1080" height="1186" alt="대표원장이 상담실에서 고객과 마주 앉아 상담하는 모습" loading="lazy" style="object-position:60% 50%"></figure>
    </div>
    <div class="self-start lg:sticky lg:top-[calc(var(--hh)+40px)] rounded-2xl bg-white/70 border border-line p-[clamp(28px,4vw,48px)]">
      <h3 class="{SERIF} text-[clamp(22px,2vw,28px)] text-ink">카카오톡으로 예약하기</h3>
      <p class="mt-3 text-sub">아르쎄 카카오톡 채널에서 바로 예약하실 수 있습니다.</p>
      <ol class="mt-8 grid gap-5 [counter-reset:st] [&>li]:grid [&>li]:grid-cols-[32px_minmax(0,1fr)] [&>li]:gap-4 [&>li]:items-start [&>li]:text-[16px] [&>li]:leading-[1.65] [&>li]:before:[counter-increment:st] [&>li]:before:content-[counter(st)] [&>li]:before:w-8 [&>li]:before:h-8 [&>li]:before:rounded-full [&>li]:before:bg-beige [&>li]:before:text-bronze [&>li]:before:text-[14px] [&>li]:before:font-semibold [&>li]:before:grid [&>li]:before:place-items-center">
        <li>아래 버튼을 눌러 아르쎄 카카오톡 채널을 엽니다.</li>
        <li>원하시는 날짜와 시간, 관리받고 싶은 부위를 남겨 주세요.</li>
        <li>영업시간 내에 답변드리고 예약을 확정해 드립니다.</li>
      </ol>
      <div class="mt-10 grid gap-2.5">
        {kakao_btn(extra='w-full !text-ivory')}
        <a class="{btn_cls('line', extra='w-full')} js-tel" href="#">{PHONE}전화 <span class="js-tel-text"></span></a>
      </div>
      <p class="mt-6 text-[13px] leading-[1.6] text-sub">{HOURS} · {CLOSED}</p>
    </div>
    </div>
  </div>
</section>
{location_sec()}
'''
page('contact.html', '상담·오시는 길 | 아르쎄에스테틱', f'{esc(ADDR)}. {HOURS_SHORT}, {CLOSED}. 아르쎄에스테틱 상담 문의.', 'contact', contact, 'assets/entrance.webp')

P_H = f'{SERIF} text-[clamp(20px,1.6vw,24px)] text-ink mt-14 mb-4'
P_T = 'w-full text-[15px] border-t border-line [&_th]:text-left [&_th]:font-medium [&_th]:py-3 [&_th]:pr-4 [&_th]:align-top [&_th]:w-[34%] [&_td]:py-3 [&_td]:text-sub [&_tr]:border-b [&_tr]:border-line'
P_UL = 'grid gap-2 list-disc pl-5 text-sub'


def ptable(rows):
    return f'<table class="{P_T}"><tbody>' + ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in rows) + '</tbody></table>'


privacy = f'''
<section class="pt-[calc(var(--hh)+clamp(56px,7vw,104px))] pb-[clamp(96px,11vw,160px)]" aria-labelledby="privT">
  <div class="{WRAP}"><div class="max-w-[820px] text-[15px] leading-[1.8]">
    <h1 id="privT" class="{SERIF} text-[clamp(28px,3vw,40px)] text-ink">개인정보처리방침</h1>
    <p class="mt-5 text-sub">아르쎄에스테틱(이하 “아르쎄”)은 「개인정보 보호법」을 준수하며, 고객의 개인정보를 적법하고 공정하게 처리합니다. 본 방침은 아르쎄 홈페이지 이용과, 홈페이지에서 연결되는 카카오톡 채널·전화 상담에 적용됩니다.</p>

    <h2 class="{P_H}">1. 홈페이지에서 수집하는 개인정보</h2>
    <p class="text-sub mb-4">홈페이지에서 개인정보를 입력받는 곳은 공지·이벤트 게시글의 댓글뿐입니다. 상담 신청서 등 그 밖의 입력 기능은 없습니다.</p>
    {ptable([('처리 항목', '닉네임, 댓글 내용'), ('자동 생성 정보', '도배·광고 등 부정 이용 방지를 위해 IP 주소를 원래 값으로 되돌릴 수 없게 변환한 값'), ('처리 목적', '댓글 게시와 답글, 부정 이용 방지'), ('보유 기간', '공개된 댓글은 게시글이 삭제되거나 작성자가 삭제를 요청할 때까지 보관합니다. 공개되지 않은 댓글과 변환한 IP 값은 작성일로부터 30일이 지나면 자동으로 삭제합니다.')])}
    <ul class="{P_UL} mt-4">
      <li>댓글은 대표원장이 확인한 뒤 공개되며, 연락처 등 개인정보는 댓글에 적지 말아 주세요.</li>
      <li>홈페이지는 방문객에게 쿠키와 브라우저 저장 공간(localStorage, sessionStorage)을 사용하지 않습니다. 관리자 페이지는 관리자 로그인 유지에만 이를 사용합니다.</li>
      <li>접속 통계나 광고 추적 도구(Google Analytics, 메타 픽셀 등)를 사용하지 않습니다.</li>
      <li>홈페이지 접속 시 호스팅·보안 서비스(GitHub, Cloudflare)에 접속 일시, IP 주소 등 기본 접속 기록이 남을 수 있습니다. 아르쎄는 이 기록을 따로 수집하거나 이용하지 않습니다.</li>
    </ul>

    <h2 class="{P_H}">2. 상담·예약 시 처리하는 개인정보</h2>
    <p class="text-sub mb-4">상담과 예약은 카카오톡 채널 또는 전화로 받습니다.</p>
    {ptable([('처리 항목', '카카오톡 프로필 이름, 고객이 상담 중에 직접 남긴 내용(연락처, 희망 날짜·시간, 관리받고 싶은 부위 등)'), ('처리 목적', '상담 응대, 예약 확정과 변경 안내'), ('보관 위치', '카카오톡 채널 대화 기록 (카카오의 개인정보 처리방침이 함께 적용됩니다)'), ('보유 기간', '상담·예약 목적을 달성하면 지체 없이 파기하며, 고객이 요청하시면 즉시 삭제합니다.')])}
    <p class="mt-4 text-sub">아르쎄는 위 목적 외의 용도로 개인정보를 이용하지 않으며, 고객의 동의 없이 광고·마케팅 목적으로 이용하지 않습니다.</p>

    <h2 class="{P_H}">3. 제3자 제공</h2>
    <p class="text-sub">아르쎄는 고객의 동의 없이 개인정보를 제3자에게 제공하지 않습니다. 다만 법령에 따라 요구되는 경우는 예외로 합니다.</p>

    <h2 class="{P_H}">4. 고객의 권리</h2>
    <p class="text-sub">고객은 언제든지 본인의 개인정보 열람, 정정, 삭제, 처리 정지를 요청할 수 있습니다. 전화(<a class="js-tel js-tel-text underline underline-offset-4 whitespace-nowrap" href="#"></a>), <a class="js-kakao underline underline-offset-4" href="#">카카오톡 채널</a> 또는 매장 방문으로 요청하시면 지체 없이 조치합니다.</p>

    <h2 class="{P_H}">5. 안전성 확보 조치</h2>
    <ul class="{P_UL}">
      <li>홈페이지 전체에 암호화 통신(HTTPS) 적용</li>
      <li>상담 내용을 확인하는 인원을 대표원장 등 꼭 필요한 인원으로 제한</li>
      <li>홈페이지 관리자 페이지와 댓글 관리 화면은 지정된 관리자 계정으로만 접속 가능하며, 로그인 실패가 반복되면 접속 제한</li>
      <li>카카오톡 채널 관리 계정에 2단계 인증 적용</li>
    </ul>

    <h2 class="{P_H}">6. 외부 서비스 (투명 고지)</h2>
    <ul class="{P_UL}">
      <li>GitHub, Inc. (미국): 홈페이지 파일 호스팅</li>
      <li>Cloudflare, Inc. (미국): 도메인 연결, 보안 연결, 콘텐츠 전송, 댓글 저장</li>
      <li>Google Fonts, jsDelivr: 웹폰트 제공. 글꼴을 불러올 때 접속 기록이 해당 서비스에 남을 수 있습니다.</li>
      <li>카카오톡 채널, 카카오맵, 네이버 지도: 버튼을 누를 때만 해당 서비스로 이동하며, 이후에는 각 서비스의 개인정보 처리방침이 적용됩니다.</li>
    </ul>
    <p class="mt-6 mb-4 text-ink font-medium">개인정보의 국외 이전</p>
    {ptable([('이전받는 자', 'Cloudflare, Inc.'), ('이전 국가', '미국 등 Cloudflare 데이터센터 소재 국가 (아시아·태평양 지역 서버 우선 사용)'), ('이전 항목', '닉네임, 댓글 내용, 변환한 IP 값'), ('이전 일시·방법', '댓글을 작성할 때 암호화 통신으로 전송'), ('이용 목적', '댓글 저장과 관리'), ('보유 기간', '위 1번의 보유 기간과 같음')])}
    <p class="mt-3 text-sub">국외 이전을 원하지 않으시면 댓글을 작성하지 않으시면 되며, 이 경우에도 홈페이지 이용과 상담에는 제한이 없습니다.</p>

    <h2 class="{P_H}">7. 개인정보 보호책임자 및 문의처</h2>
    {ptable([('개인정보 보호책임자', '조외현 원장'), ('전화', '<span class="js-tel-text tabular-nums"></span>'), ('카카오톡', '<a class="js-kakao underline underline-offset-4" href="#">아르쎄에스테틱 채널</a>')])}

    <h2 class="{P_H}">8. 권익침해 구제 방법</h2>
    <p class="text-sub mb-3">개인정보 침해에 대한 상담이나 신고가 필요하시면 아래 기관에 문의하실 수 있습니다.</p>
    <ul class="{P_UL}">
      <li>개인정보분쟁조정위원회: 1833-6972 (www.kopico.go.kr)</li>
      <li>개인정보침해신고센터: 국번 없이 118 (privacy.kisa.or.kr)</li>
      <li>대검찰청: 국번 없이 1301 (www.spo.go.kr)</li>
      <li>경찰청: 국번 없이 182 (ecrm.police.go.kr)</li>
    </ul>

    <p class="mt-14 text-[14px] text-sub">시행일: 2026-12-09</p>
  </div></div>
</section>
'''
page('privacy.html', '개인정보처리방침 | 아르쎄에스테틱', '아르쎄에스테틱 개인정보처리방침. 댓글과 상담 시 처리하는 개인정보 항목, 이용 목적, 보유 기간과 파기 안내.', '', privacy)

news_pages()

STATIC_PAGES = ['', 'brand.html', 'method.html', 'program-face.html', 'program-aging.html', 'program-body.html', 'program-mom.html', 'equipment.html', 'review.html', 'news.html', 'contact.html', 'director.html', 'privacy.html']
BASE_DATE = '2026-12-09'
latest = max([BASE_DATE] + ['-'.join(ymd(d.get('date'))) for d in POSTS if ymd(d.get('date'))])
urls = [(f'{SITE}/{u}', latest if u in ('', 'news.html') else BASE_DATE) for u in STATIC_PAGES]
urls += [(f'{SITE}/{d["url"]}', max(BASE_DATE, '-'.join(ymd(d.get('date')) or ('2026', '12', '09')))) for d in POSTS]
(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc><lastmod>{m}</lastmod></url>\n' for u, m in urls) + '</urlset>\n', encoding='utf-8')
