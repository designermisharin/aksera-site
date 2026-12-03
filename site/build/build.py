"""Сборка сайта «Аксера».

    python3 site/build/build.py [папка_превью]

1. Правит тексты главной (aksera/page288667209.html и files/page288667209body.html) по прототипу,
   вставляет первый экран и новые блоки (квиз, проекты, подвал). Повторный запуск ничего не ломает.
2. Собирает внутренние страницы: aksera/uslugi.html, aksera/proekty.html, aksera/o-kompanii.html.
3. Кладёт готовые к вставке в Тильду блоки в site/tilda/ (по одному файлу на блок T123).
4. Если передана папка превью — копирует туда страницы со ссылками на локальные .html.
"""
import datetime
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D  # noqa: E402
import seo_services as S  # noqa: E402
import json  # noqa: E402

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCKS = os.path.join(SITE, 'blocks')
AKSERA = os.path.join(SITE, 'aksera')
TILDA = os.path.join(SITE, 'tilda')
HOME_FILES = [os.path.join(AKSERA, 'page288667209.html'), os.path.join(AKSERA, 'files', 'page288667209body.html')]

ARROW = ('<svg class="ak-cta__arrow" width="14" height="10" viewBox="0 0 14 10" fill="none" aria-hidden="true">'
         '<path d="M0 5h12M8.5 1.5 12.5 5 8.5 8.5" stroke="currentColor" stroke-width="1.4"></path></svg>')
LINK_ARROW = ('<svg width="14" height="10" viewBox="0 0 14 10" fill="none" aria-hidden="true">'
              '<path d="M0 5h12M8.5 1.5 12.5 5 8.5 8.5" stroke="currentColor" stroke-width="1.4"></path></svg>')

IMG_SERVICES = 'images/tild3338-6137-4266-b063-646232353332__photo-1573057493754-.jpg'
IMG_PROJECTS = 'images/tild3738-6663-4739-b562-333639376436__photo-1581010105267-.jpg'
IMG_ABOUT = 'images/tild3764-6664-4565-a436-346664376664__photo-1761133381018-.jpg'

# Тип груза в квизе для кнопки «Рассчитать» в карточке услуги
QUIZ_TYPE = {'tech': 'Спецтехника', 'equip': 'Оборудование', 'metal': 'Негабаритный груз', 'auto': 'Другое'}
QUIZ_TYPE_BY_ID = {'emkosti': 'Ёмкости и резервуары', 'konteynery': 'Модули и контейнеры', 'moduli': 'Модули и контейнеры',
                   'metalloprokat': 'Другое', 'zhbi': 'Другое'}

PRINCIPLES = [
    ('Скорость реагирования на запрос', 'Перезваниваем в течение 15 минут после заявки и сразу берём срочные перевозки в работу.',
     '<path d="M14 3a11 11 0 1 0 11 11"/><path d="M14 8v6l4 3"/><path d="M22 3h4v4"/>'),
    ('Безопасность сотрудничества', 'Работаем по договору с фиксированной ценой, проверяем каждого перевозчика и каждую машину.',
     '<path d="M14 3 4 7v7c0 6 4.5 9.5 10 11 5.5-1.5 10-5 10-11V7z"/><path d="m9.5 14 3 3 6-6"/>'),
    ('Взаимовыгодное сотрудничество', 'Подбираем транспорт под груз, а не груз под транспорт: вы не переплачиваете за лишнюю машину и простой.',
     '<path d="M3 15l5-5 4 3 5-5"/><path d="M13 8h4v4"/><path d="M3 24h22"/>'),
    ('Внимание к деталям', 'Замеряем груз, продумываем схему крепления и маршрут с учётом мостов, ЛЭП и ограничений по массе.',
     '<circle cx="12" cy="12" r="8"/><path d="m18 18 7 7"/><path d="M9 12h6M12 9v6"/>'),
    ('Вовлечённость в процесс', 'Один менеджер ведёт перевозку от заявки до закрывающих документов и остаётся на связи 24/7.',
     '<circle cx="14" cy="9" r="5"/><path d="M4 25c1-5 5-8 10-8s9 3 10 8"/>'),
    ('Строгое соблюдение законов', 'Оформляем разрешения на негабарит и тяжеловес, работаем официально, документы передаём через ЭДО.',
     '<path d="M7 3h11l5 5v17H7z"/><path d="M18 3v5h5"/><path d="M11 14h8M11 18h8M11 22h5"/>'),
]

ICON_MANAGER = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36' fill='none' stroke='black' "
                "stroke-width='1.8' stroke-linecap='round'%3E%3Cpath d='M7 20v-3a11 11 0 0 1 22 0v3'/%3E%3Crect x='5' y='19' width='5' "
                "height='9' rx='2'/%3E%3Crect x='26' y='19' width='5' height='9' rx='2'/%3E%3Cpath d='M28.5 28c0 3-3 4.5-7 4.5h-2'/%3E%3C/svg%3E")


def read(name):
    with open(os.path.join(BLOCKS, name), encoding='utf-8') as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace('{{%s}}' % k, v)
    left = re.findall(r'\{\{[A-Z_]+\}\}', tpl)
    assert not left, left
    return tpl


def esc(s):
    return html.escape(s, quote=True)


def fmt_num(n):
    return '{:,}'.format(int(n)).replace(',', ' ')


# ── Общие блоки ────────────────────────────────────────────────────────────

def contacts():
    return dict(PHONE=D.PHONE, PHONE_RAW=D.PHONE_RAW, MSG=D.MSG, MSG_RAW=D.MSG_RAW)


def quiz(eyebrow, title, sub):
    return fill(read('10-quiz.html'), QUIZ_EYEBROW=eyebrow, QUIZ_TITLE=title, QUIZ_SUB=sub, **contacts())


def route(p):
    west, east = 20.0, 180.0
    a = (p['from'][1] - west) / (east - west) * 100
    b = (p['to'][1] - west) / (east - west) * 100
    return ('<div class="ak-pj__route" aria-label="Маршрут: %s — %s">'
            '<div class="ak-pj__cities"><span>%s</span><span>%s</span></div>'
            '<div class="ak-pj__strip" style="--from:%.1f%%;--to:%.1f%%" aria-hidden="true">'
            '<span class="ak-pj__seg"></span><span class="ak-pj__dot" style="left:%.1f%%"></span>'
            '<span class="ak-pj__dot ak-pj__dot--to" style="left:%.1f%%"></span></div>'
            '<div class="ak-pj__scale" aria-hidden="true"><span>Запад</span><span>Россия</span><span>Восток</span></div></div>'
            ) % (p['from'][0], p['to'][0], p['from'][0], p['to'][0], a, b, a, b)


def projects(full=False, title='Выполненные <em>перевозки</em>', more=True):
    cards = []
    for i, p in enumerate(D.PROJECTS, 1):
        tags = ''.join('<span>%s</span>' % t for t in p['tags'])
        text = '<p class="ak-pj__text">%s</p>' % p['short']
        if full:
            text += '<p class="ak-pj__text">%s</p>' % p['full']
            cards.append(
                '<article class="ak-pj__card" id="%s" data-ak-reveal>'
                '<div class="ak-pj__photo"><div class="ak-pj__photo-ph"><span>Фото проекта</span><span>%s → %s</span></div></div>'
                '<div class="ak-pj__body"><span class="ak-pj__num">%02d</span>%s<div class="ak-pj__tags">%s</div>'
                '<h3 class="ak-pj__title">%s</h3>%s</div></article>'
                % (p['id'], p['from'][0], p['to'][0], i, route(p), tags, p['title'], text))
        else:
            cards.append(
                '<article class="ak-pj__card" data-ak-reveal style="--ak-delay:%.2fs">'
                '<span class="ak-pj__num">%02d</span>%s<div class="ak-pj__tags">%s</div>'
                '<h3 class="ak-pj__title">%s</h3>%s</article>'
                % ((i - 1) * 0.08, i, route(p), tags, p['title'], text))
    more_html = ''
    if more:
        more_html = ('<div class="ak-pj__foot" data-ak-reveal><a href="/proekty" class="ak-cta ak-cta--ghost">'
                     '<span>Ещё проекты</span>%s</a></div>' % ARROW)
    return fill(read('11-projects.html'), PROJ_MOD='ak-pj--full' if full else '', PROJ_EYEBROW='Проекты',
                PROJ_TITLE=title, PROJ_SUB='Реальные проекты с маршрутами и характеристиками',
                PROJ_CARDS=''.join(cards), PROJ_MORE=more_html)


def footer():
    top = ['ekskavator', 'oborudovanie', 'emkosti', 'voennaya', 'burovaya', 'moduli']
    names = {s[0]: s[1] for s in D.SERVICES}
    items = ''.join('<li><a href="/uslugi#%s">%s</a></li>' % (i, names[i]) for i in top)
    items += '<li><a href="/uslugi">Все услуги</a></li>'
    return fill(read('12-footer.html'), FOOT_SERVICES=items, EMAIL=D.EMAIL, COMPANY=D.COMPANY, INN=D.INN, OGRN=D.OGRN,
                ADDRESS=D.ADDRESS, LEGAL_ADDRESS=D.LEGAL_ADDRESS, YEAR=str(datetime.date.today().year), **contacts())


def header(active):
    h = read('02-header.html')
    return h.replace('class="ak-hd__nav-link" data-nav="%s"' % active,
                     'class="ak-hd__nav-link ak-hd__nav-link--active" data-nav="%s" aria-current="page"' % active) \
            .replace('class="ak-hd__nav-link ak-hd__dd-toggle" data-nav="%s"' % active,
                     'class="ak-hd__nav-link ak-hd__nav-link--active ak-hd__dd-toggle" data-nav="%s"' % active)


def cta(href, text, ghost=False):
    return '<a href="%s" class="ak-cta%s"><span>%s</span>%s</a>' % (href, ' ak-cta--ghost' if ghost else '', text, ARROW)


def page_hero(img, crumb, eyebrow, h1, sub, actions, text='', stats=None, long=False):
    st = ''
    if stats:
        st = '<div class="ak-ph__stats">%s</div>' % ''.join(
            '<div class="ak-ph__stat"><b>%s</b><span>%s</span></div>' % s for s in stats)
    return fill(read('20-page-hero.html'), MOD='ak-ph--long' if long else '', IMG=img, CRUMB=crumb, EYEBROW=eyebrow,
                H1=h1, SUB=sub, TEXT='<p class="ak-ph__text">%s</p>' % text if text else '', ACTIONS=actions, STATS=st)


ICONS = ('<link rel="icon" href="images/favicon.ico" sizes="48x48">'
         # SVG-иконка встроена: файлы .svg в общей папке получают служебные метаданные и раздуваются
         '<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 64 64%27%3E%3Crect width=%2764%27 height=%2764%27 rx=%2714%27/%3E%3Cpath fill=%27%23E8A020%27 fill-rule=%27evenodd%27 d=%27M25 11h14l15 42H43.5l-3-9h-17l-3 9H10zm1.3 24h11.4L32 18.5z%27/%3E%3C/svg%3E">'
         '<link rel="apple-touch-icon" href="images/apple-touch-icon.png">')
HERO_STATS = [('500+', 'проверенных ТС'), ('2000+', 'перевозок'), ('15+', 'лет опыта')]


# ── Страница «Услуги» ──────────────────────────────────────────────────────

def services_list():
    cats = dict(D.CATEGORIES)
    counts = {c: sum(1 for s in D.SERVICES if s[2] == c) for c in cats}
    counts['all'] = len(D.SERVICES)
    chips = ''.join('<button type="button" class="ak-sv__chip" data-cat="%s" aria-pressed="%s">%s<sup>%d</sup></button>'
                    % (c, 'true' if c == 'all' else 'false', n, counts[c]) for c, n in D.CATEGORIES)
    cards = []
    for i, (sid, name, cat, desc, tr) in enumerate(D.SERVICES, 1):
        qtype = QUIZ_TYPE_BY_ID.get(sid, QUIZ_TYPE[cat])
        cards.append(
            '<article class="ak-sv__card" id="%s" data-cat="%s" data-ak-reveal style="--ak-delay:%.2fs">'
            '<div class="ak-sv__top"><span>%s</span><span class="ak-sv__num">%02d</span></div>'
            '<h3 class="ak-sv__title">%s</h3><p class="ak-sv__text">%s</p>'
            '<p class="ak-sv__tr"><b>Транспорт</b>%s</p>'
            '<div class="ak-sv__links"><a href="/uslugi#%s" class="ak-link">Подробнее %s</a>'
            '<a href="#quiz" class="ak-link ak-link--muted" data-ak-quiz-cargo="%s" data-ak-quiz-type="%s">Рассчитать</a></div></article>'
            % (sid, cat, ((i - 1) % 3) * 0.06, cats[cat], i, name, desc, tr, sid, LINK_ARROW, esc(D.SHORT[sid]), esc(qtype)))
    return fill(read('21-services-list.html'), SV_EYEBROW='Услуги · %d направлений' % len(D.SERVICES),
                SV_TITLE='Что мы <em>организуем</em>', SV_SUB='Берёмся за самые сложные задачи и успешно их решаем.',
                SV_CHIPS=chips, SV_CARDS=''.join(cards))


# ── Страница «О компании» ──────────────────────────────────────────────────

def principles():
    out = []
    for i, (t, d, icon) in enumerate(PRINCIPLES):
        out.append('<article class="ak-pr__item" data-ak-reveal style="--ak-delay:%.2fs">'
                   '<svg class="ak-pr__icon" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.5" '
                   'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
                   '<h3 class="ak-pr__title">%s</h3><p class="ak-pr__text">%s</p></article>' % ((i % 3) * 0.08, icon, t, d))
    return ''.join(out)


def blueprint(kind, length):
    wheel = lambda x: '<circle class="wh" cx="%d" cy="140" r="12"/><circle class="wh" cx="%d" cy="140" r="4"/>' % (x, x)
    cab = ('<path class="ln" d="M22 132 V84 L46 64 H90 V132"/><path class="ln" d="M32 88 L50 74 H78 V88 Z"/>'
           '<path class="ln" d="M22 132 H120"/>' + wheel(46) + wheel(98))
    rear = wheel(318) + wheel(344) + wheel(370)
    if kind == 'lowboy':
        body = ('<path class="ln" d="M90 104 H140 L156 126 H296 L306 114 H386 V128 H306"/>'
                '<path class="ac" d="M156 126 H296"/><path class="ln" d="M140 104 V112 M90 104 V112"/>') + rear
    elif kind == 'trough':
        body = ('<path class="ln" d="M90 104 H138 L146 136 H296 L304 112 H386 V126 H304"/>'
                '<path class="ac" d="M146 136 H296"/>') + rear
    elif kind == 'extendable':
        body = ('<path class="ln" d="M90 112 H386 V124 H90 Z"/><path class="ac" d="M196 118 H262"/>'
                '<path class="ac" d="M202 114 l-6 4 6 4 M256 114 l6 4 -6 4"/>') + rear
    elif kind == 'flat':
        body = ('<path class="ln" d="M90 112 H386 V124 H90 Z"/>'
                '<path class="ln" d="M130 112 V96 M190 112 V96 M250 112 V96 M310 112 V96 M370 112 V96"/>'
                '<path class="ac" d="M90 112 H386"/>') + rear
    elif kind == 'shalanda':
        body = ('<path class="ln" d="M90 92 H386 V124 H90 Z"/><path class="ln" d="M90 112 H386"/>'
                '<path class="ln" d="M164 92 V112 M238 92 V112 M312 92 V112"/><path class="ac" d="M90 92 H386"/>') + rear
    else:  # curtain
        body = ('<path class="ln" d="M96 40 H386 V124 H96 Z"/>'
                '<path class="ln" d="M154 40 V124 M212 40 V124 M270 40 V124 M328 40 V124" stroke-dasharray="3 4"/>'
                '<path class="ac" d="M96 40 H386"/>') + rear
    dim = ('<path class="ln" d="M96 22 H386 M96 17 v10 M386 17 v10" style="stroke:#3D3D3D"/>'
           '<text x="241" y="16" text-anchor="middle" fill="#6B6B6B" font-size="10" font-family="Golos Text, sans-serif">L %s</text>' % length)
    return '<svg viewBox="0 0 408 165" aria-hidden="true">%s%s%s</svg>' % (dim, cab, body)


def fleet_cards():
    kinds = ['lowboy', 'extendable', 'trough', 'flat', 'shalanda', 'curtain']
    out = []
    for i, ((name, cap, dims, note), kind) in enumerate(zip(D.FLEET, kinds)):
        L, W, H = [x.strip() for x in dims.split('×')]
        out.append('<article class="ak-fl__card" data-ak-reveal style="--ak-delay:%.2fs">'
                   '<div class="ak-fl__bp">%s</div><div class="ak-fl__body"><h3 class="ak-fl__name">%s</h3>'
                   '<p class="ak-fl__note">%s</p><dl class="ak-fl__spec"><dt>Грузоподъёмность</dt><dd>%s</dd>'
                   '<dt>Д × Ш × В, мм</dt><dd>%s × %s × %s</dd></dl></div></article>'
                   % ((i % 3) * 0.08, blueprint(kind, L + ' мм'), name, note, cap, L, W, H))
    return ''.join(out)


def numbers():
    out = []
    for v, suf, label in D.NUMBERS:
        out.append('<div class="ak-nm__item" data-ak-reveal><span class="ak-nm__val" data-to="%s"><b>%s</b><i>%s</i></span>'
                   '<span class="ak-nm__label">%s</span></div>' % (v, fmt_num(v), suf, label))
    return fill(read('32-numbers.html'), NUM_ITEMS=''.join(out))


# ── Страницы целиком ───────────────────────────────────────────────────────

def pages():
    uslugi = [
        ('header', header('services')),
        ('hero', page_hero(IMG_SERVICES, 'Услуги', 'Услуги · Россия и СНГ', 'Услуги по перевозке грузов <em>любой сложности</em>',
                           'Подберём оптимальный транспорт под ваш груз — быстро, надёжно, выгодно.',
                           cta('#quiz', 'Найти транспорт под ваш груз') + cta('#list', 'Смотреть услуги', ghost=True),
                           text='Спецтехника, оборудование, металлоконструкции и негабарит — 18 направлений перевозок. '
                                'Оформим разрешения, проложим маршрут и сопроводим груз до сдачи.',
                           stats=HERO_STATS)),
        ('services', services_list()),
        ('projects', projects()),
        ('quiz', quiz('Расчёт стоимости', 'Рассчитайте стоимость перевозки <em>за 30 минут</em>',
                      'Оставьте заявку — менеджер перезвонит и назовёт стоимость с учётом всех параметров.')),
        ('footer', footer()),
    ]
    proekty = [
        ('header', header('projects')),
        ('hero', page_hero(IMG_PROJECTS, 'Проекты', 'Проекты · Россия и СНГ', 'Реализованные <em>проекты</em>',
                           'Примеры грузов, которые мы уже перевезли.',
                           cta('#quiz', 'Найти транспорт под ваш груз') + cta('#projects', 'Смотреть проекты', ghost=True),
                           text='Негабарит, мультимодальные маршруты через всю страну и хрупкие грузы, '
                                'которым нужна максимальная точность.', stats=HERO_STATS)),
        ('projects', projects(full=True, more=False)),
        ('quiz', quiz('Оставить заявку', 'Есть похожая задача? <em>Расскажите нам о своём грузе</em>',
                      'Опишите груз и маршрут — менеджер перезвонит в течение 15 минут и предложит решение.')),
        ('footer', footer()),
    ]
    about = [
        ('header', header('about')),
        ('hero', page_hero(IMG_ABOUT, 'О компании', 'О компании · Работаем по всей России и СНГ',
                           'Аксера — транспортно-экспедиционная компания по перевозке <em>оборудования и спецтехники</em>',
                           'Предоставим подходящий транспорт, оформим все документы и разрешения, сопроводим груз от погрузки до сдачи.',
                           cta('#quiz', 'Найти транспорт для груза') + cta('#who', 'Узнать о нас', ghost=True),
                           stats=HERO_STATS, long=True)),
        ('about', fill(read('30-about.html'), PRINCIPLES=principles())),
        ('fleet', fill(read('31-fleet.html'), FLEET_CARDS=fleet_cards())),
        ('numbers', numbers()),
        ('trust', read('33-trust.html')),
        ('quiz', quiz('Расчёт стоимости', 'Рассчитайте стоимость перевозки <em>за 30 минут</em>',
                      'Оставьте заявку — менеджер перезвонит и назовёт стоимость с учётом всех параметров.')),
        ('footer', footer()),
    ]
    return {
        'uslugi': ('Услуги по перевозке грузов любой сложности — Аксера',
                   'Перевозка спецтехники, оборудования, металлоконструкций и негабаритных грузов по России и СНГ. 18 направлений, расчёт за 30 минут.',
                   uslugi),
        'proekty': ('Реализованные проекты — Аксера',
                    'Примеры перевозок негабаритных грузов и спецтехники, которые выполнила компания «Аксера».', proekty),
        'o-kompanii': ('О компании «Аксера» — перевозка оборудования и спецтехники',
                       'Транспортно-экспедиционная компания «Аксера»: перевозка оборудования, спецтехники и негабарита по всей России и СНГ.',
                       about),
    }


# ── Отдельные страницы услуг (/uslugi/<id>/) ───────────────────────────────

SVC_IMG = {
    'ekskavator': 'images/tild6431-3164-4464-b166-633363613033__photo-1756888218811-.jpg',
    'voennaya': 'images/tild3936-6335-4864-a533-366134396161__photo-1643941832710-.jpg',
    'burovaya': 'images/tild6464-3433-4334-a335-663038666461__photo-1591768793355-.jpg',
    'emkosti': 'images/tild6631-3830-4438-b531-313736663764__photo-1528458538087-.jpg',
}
SVC_IMG_CAT = {
    'tech': 'images/tild6265-3561-4731-a635-636130643236__photo-1698998882426-.jpg',
    'equip': IMG_SERVICES,
    'metal': 'images/tild6266-6134-4966-a634-646563346164__photo-1501700493788-.jpg',
    'auto': 'images/tild6639-6237-4539-b064-366164393039__photo-1742069029207-.jpg',
}
SVC_IMG.update({'selhoztehnika': 'images/tild3033-6132-4664-b463-333833356663__photo-1629238195855-.jpg',
                'kommunalnaya': 'images/tild3033-6132-4664-b463-333833356663__photo-1629238195855-.jpg',
                'zhd': 'images/tild6266-6134-4966-a634-646563346164__photo-1501700493788-.jpg'})


def url(path):
    return D.SITE_URL + path


def ld(obj):
    return '<script type="application/ld+json">%s</script>\n' % json.dumps(obj, ensure_ascii=False, separators=(',', ':'))


ORG_ID = D.SITE_URL + '/#org'


def org_ld():
    return {
        '@context': 'https://schema.org', '@type': 'MovingCompany', '@id': ORG_ID,
        'name': 'Аксера', 'legalName': D.COMPANY, 'url': D.SITE_URL + '/', 'telephone': D.PHONE, 'email': D.EMAIL,
        'description': 'Транспортно-экспедиционная компания: перевозка спецтехники, оборудования и негабаритных грузов по России и СНГ.',
        'address': {'@type': 'PostalAddress', 'streetAddress': 'ул. Торговая, 5, офис 424', 'addressLocality': 'Екатеринбург',
                    'postalCode': '620010', 'addressCountry': 'RU'},
        'areaServed': ['Россия', 'Казахстан', 'Беларусь', 'Узбекистан', 'Киргизия'],
        'taxID': D.INN, 'image': D.SITE_URL + '/images/og.jpg',
    }


def crumbs_ld(items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
            'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': url(p)}
                                for i, (n, p) in enumerate(items, 1)]}


def service_page(sid):
    _, name, cat, desc, tr = next(s for s in D.SERVICES if s[0] == sid)
    p = S.PAGES[sid]
    qtype = QUIZ_TYPE_BY_ID.get(sid, QUIZ_TYPE[cat])
    first, rest = p['h1'].split(' ', 1)
    h1 = '%s <em>%s</em>' % (first, rest)
    hero = page_hero(SVC_IMG.get(sid, SVC_IMG_CAT[cat]), name, 'Услуги · Россия и СНГ', h1, desc,
                     cta('#quiz', 'Рассчитать стоимость') + cta('#faq', 'Частые вопросы', ghost=True),
                     stats=HERO_STATS)
    hero = hero.replace('<li aria-current="page">%s</li>' % name,
                        '<li><a href="/uslugi">Услуги</a></li><li aria-current="page">%s</li>' % name, 1)
    same = [s for s in D.SERVICES if s[0] != sid and s[2] == cat]
    other = [s for s in D.SERVICES if s[0] != sid and s[2] != cat]
    rel = (same + other)[:3]
    body = fill(read('22-service.html'),
                NAME=esc(name), LEAD=esc(p['lead']),
                CARGO=''.join('<li>%s</li>' % esc(c) for c in p['cargo']),
                POINTS=''.join('<li><b>%s</b><span>%s</span></li>' % (esc(t), esc(d)) for t, d in p['points']),
                STEPS=''.join('<li><b>%s.</b> %s</li>' % (esc(t), esc(d)) for t, d in STEPS),
                PRICE=''.join('<li>%s</li>' % esc(x) for x in S.COMMON_PRICE),
                TRANSPORT=esc(tr), QUIZ_CARGO=esc(D.SHORT[sid]), QUIZ_TYPE=esc(qtype), ARROW=ARROW, ARROW_LINK=LINK_ARROW,
                FAQ=''.join('<details><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(a)) for q, a in p['faq']),
                RELATED=''.join('<a href="/uslugi#%s"><b>%s</b><span>Подробнее</span></a>' % (r[0], esc(r[1])) for r in rel),
                **contacts())
    blocks = [
        ('header', header('services')),
        ('hero', hero),
        ('service', body),
        ('projects', projects()),
        ('quiz', quiz('Расчёт стоимости', '%s: <em>рассчитаем за 30 минут</em>' % esc(name),
                      'Оставьте заявку — менеджер перезвонит в течение 15 минут и уточнит детали.')),
        ('footer', footer()),
    ]
    path = '/uslugi/%s/' % sid
    extra = ld({'@context': 'https://schema.org', '@type': 'Service', 'name': name, 'serviceType': name,
                'description': p['lead'], 'url': url(path), 'provider': {'@id': ORG_ID},
                'areaServed': ['Россия', 'СНГ']})
    extra += ld(crumbs_ld([('Главная', '/'), ('Услуги', '/uslugi/'), (name, path)]))
    extra += ld({'@context': 'https://schema.org', '@type': 'FAQPage',
                 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                                for q, a in p['faq']]})
    return p['title'], p['desc'], blocks, extra


def service_pages():
    return {'usluga-' + sid: service_page(sid) for sid, *_ in D.SERVICES}


def head_code():
    """Общий код для «HTML-код для вставки внутрь head» в Тильде."""
    return ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@300;400;500;600;700&amp;family=Golos+Text:wght@400;500;600&amp;display=swap" rel="stylesheet">\n'
            '<style id="ak-base-styles">\n%s</style>\n<style id="ak-cta-styles">\n%s</style>\n<script id="ak-base-js">\n%s</script>\n'
            % (read('00-base.css'), read('00-cta.css'), read('00-base.js')))


def standalone(title, desc, blocks, extra=''):
    body = '\n'.join(b for _, b in blocks)
    head = ('<!DOCTYPE html>\n<html lang="ru">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n' % (esc(title), esc(desc))) + ICONS + '\n'
    return (head + extra + head_code() +
            '<style>html{scroll-behavior:smooth}body{margin:0;background:#000;color:#fff;font-family:var(--ak-text);'
            '-webkit-font-smoothing:antialiased}</style>\n</head>\n<body>\n%s\n</body>\n</html>\n' % body)


# ── Главная ────────────────────────────────────────────────────────────────

NEW_RECS = [('4600000101', 'quiz'), ('4600000201', 'projects'), ('4600000301', 'footer')]


def rec_bounds(s, rec):
    i = s.find('<div id="rec%s"' % rec)
    assert i >= 0, rec
    a = s.find('<!-- nominify begin -->', i) + len('<!-- nominify begin -->')
    b = s.find('<!-- nominify end -->', i)
    return a, b


def splice(s, rec, block):
    a, b = rec_bounds(s, rec)
    return s[:a] + ' ' + block + ' ' + s[b:]


def edit_rec(s, rec, fn):
    a, b = rec_bounds(s, rec)
    return s[:a] + fn(s[a:b]) + s[b:]


def must(old, new, text, count=1):
    if old not in text:
        if new in text:
            return text
        raise AssertionError('не найдено: %r' % old[:80])
    return text.replace(old, new, count)


def edit_fleet(b):
    b = b.replace('реглируется', 'регулируется')
    # «С кем работаем»: два пункта про станки и производство объединены в один (правки партнёра)
    b = re.sub(r'<div class="vb-w3k__client-item" role="listitem"> <span class="vb-w3k__client-num">10</span>.*?Перевозка производства «под ключ»</span> <span class="vb-w3k__client-tag">Комплекс</span> </div> ', '', b, count=1, flags=re.S)
    b = b.replace('<span class="vb-w3k__client-num">11</span>', '<span class="vb-w3k__client-num">10</span>')
    b = b.replace('Перевозка станков и производственных линий</span> <span class="vb-w3k__client-tag">Станки</span>',
                  'Компании с собственными производственными линиями</span> <span class="vb-w3k__client-tag">Производство</span>')
    b = b.replace('Вы занимаетесь бизнесом — мы перевозим.', 'Вы занимаетесь бизнесом — мы перевозим ваш груз.')
    b = b.replace('Еврофура-тент 92&nbsp;м³</div>', 'Еврофура-тент 92&nbsp;м³, 13,6&nbsp;м</div>')
    b = b.replace('Еврофура-тент 110&nbsp;м³</div>', 'Еврофура-тент 110&nbsp;м³, удлинённая 16&nbsp;м</div>')
    b = b.replace("n: 'Еврофура-тент 92 м³',  ", "n: 'Еврофура-тент 92 м³, 13,6 м', ")
    b = b.replace("n: 'Еврофура-тент 110 м³', ", "n: 'Еврофура-тент 110 м³, удлинённая 16 м', ")
    b = b.replace("n: 'Открытая площадка',  ", "n: 'Открытая площадка без бортов', ")
    b = b.replace('<a href="#" class="vb-w3k__btn ak-cta">', '<a href="#quiz" class="vb-w3k__btn ak-cta">')
    return fleet_schemes(b)


FLEET_CSS = '''  /* ak-fl-start: карточки со схемами тралов */
  .ak-fl { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1px; background: #262626; border: 1px solid #262626; }
  .ak-fl__card { -webkit-appearance: none; appearance: none; border: 0; margin: 0; padding: 0; font: inherit; color: inherit; text-align: left;
    background: #0d0d0d; cursor: pointer; display: flex; flex-direction: column; min-width: 0; transition: background 0.3s ease; }
  .ak-fl__card:hover { background: #121212; }
  .ak-fl__card:focus-visible { outline: 1px solid #E8A020; outline-offset: -1px; }
  .ak-fl__pv { display: block; height: 128px; padding: 20px 18px 12px; background-color: #0a0a0a;
    background-image: linear-gradient(#151515 1px, transparent 1px), linear-gradient(90deg, #151515 1px, transparent 1px);
    background-size: 24px 24px; border-bottom: 1px solid #1f1f1f; color: #8f8f8f; transition: color 0.3s ease; }
  .ak-fl__card:hover .ak-fl__pv, .ak-fl__card:focus-visible .ak-fl__pv { color: #E8A020; }
  .ak-fl__pv svg { width: 100%; height: 100%; display: block; }
  .ak-fl__body { display: flex; flex-direction: column; gap: 7px; padding: 14px 16px 16px; flex: 1; }
  .ak-fl__tag { font-family: 'Golos Text', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; font-size: 9px;
    letter-spacing: 1px; text-transform: uppercase; color: #E8A020; line-height: 1.4; }
  .ak-fl__name { font-family: 'Oswald', sans-serif; font-size: 0.85rem; font-weight: 500; letter-spacing: -0.01em; text-transform: uppercase;
    color: #fff; line-height: 1.25; }
  .ak-fl__more { margin-top: auto; padding-top: 6px; font-family: 'Golos Text', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif;
    font-size: 9px; letter-spacing: 0.9px; text-transform: uppercase; color: #888; transition: color 0.25s ease; }
  .ak-fl__card:hover .ak-fl__more, .ak-fl__card:focus-visible .ak-fl__more { color: #E8A020; }
  .ak-fl__pv svg *, .vb-w3k__bp svg * { fill: none; stroke: currentColor; stroke-width: 1.1; vector-effect: non-scaling-stroke;
    stroke-linecap: round; stroke-linejoin: round; }
  .ak-fl__pv svg .ak-bp-thin, .vb-w3k__bp svg .ak-bp-thin { stroke: #5c5c5c; }
  .ak-fl__card:hover .ak-fl__pv svg .ak-bp-thin { stroke: #8a6418; }
  .ak-fl__pv svg .ak-bp-ground, .vb-w3k__bp svg .ak-bp-ground { stroke: #3a3a3a; }
  .vb-w3k__bp svg .ak-bp-axis { stroke: #3a3a3a; }
  .vb-w3k__bp svg .ak-bp-dim { stroke: #E8A020; stroke-width: 0.9; }
  .vb-w3k__bp svg .ak-bp-ext { stroke: #E8A020; stroke-width: 0.6; opacity: 0.55; }
  .vb-w3k__bp svg .ak-bp-ah { fill: #E8A020; stroke: none; }
  .ak-fl__pv svg .ak-bp-alt, .vb-w3k__bp svg .ak-bp-alt { stroke: #E8A020; opacity: 0.7; }
  .vb-w3k__bp svg text { fill: #E8A020; stroke: none; }
  .vb-w3k__bp[hidden] { display: none; }
  .vb-w3k__modal-panel.vb-w3k__modal-panel { width: min(1080px, 100%); }
  @media (max-width: 1100px) { .ak-fl { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
  @media (max-width: 800px) { .ak-fl { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  @media (max-width: 480px) {
    .ak-fl__pv { height: 82px; padding: 12px 10px 8px; }
    .ak-fl__body { padding: 12px 12px 14px; gap: 6px; }
    .ak-fl__name { font-size: 0.72rem; }
    .ak-fl__tag, .ak-fl__more { font-size: 8px; }
  }
  @media (max-width: 800px) {
    .vb-w3k__bp { overflow-x: auto; -webkit-overflow-scrolling: touch; }
    .vb-w3k__bp svg { min-width: 720px; }
    .vb-w3k__bp-label::after { content: ' · листайте →'; color: #E8A020; }
  }
  /* ak-fl-end */
'''


def fleet_schemes(b):
    """«Парк транспорта»: карточки и модалка со схемами тралов (размеры — со схем-образцов, рисунок свой)."""
    js = open(os.path.join(SITE, 'build', 'fleet_schemes.js'), encoding='utf-8').read()
    items = re.findall(r"\{ n: '([^']+)', meta: '([^']+)'", js)
    cards = []
    for i, (name, meta) in enumerate(items):
        cards.append('<button type="button" class="ak-fl__card" data-ak-fl="%d"> <span class="ak-fl__pv" aria-hidden="true"></span> '
                     '<span class="ak-fl__body"> <span class="ak-fl__tag">%02d · %s</span> <span class="ak-fl__name">%s</span> '
                     '<span class="ak-fl__more">Схема и размеры <span aria-hidden="true">→</span></span> </span> </button>'
                     % (i, i + 1, html.escape(meta), html.escape(name)))
    a = b.find('<div class="vb-w3k__transport-layout')
    e = b.find('</div><!-- /transport-layout -->', a)
    b = b[:a] + '<div class="vb-w3k__transport-layout ak-fl vb-w3k__reveal" style="transition-delay:0.1s"> %s ' % ' '.join(cards) + b[e:]
    b = re.sub(r'<span class="vb-w3k__transport-count">[^<]*</span>',
               '<span class="vb-w3k__transport-count">%d видов</span>' % len(items), b, count=1)
    a = b.find('/* ── Fleet blueprints')
    a = b.rfind('\n', 0, a) + 1
    e = b.find('\n}());\n</script>', a)
    b = b[:a] + js.rstrip('\n') + b[e:]
    b = re.sub(r'  /\* ak-fl-start.*?/\* ak-fl-end \*/\n', '', b, flags=re.S)
    i = b.find('</style>')
    return b[:i] + FLEET_CSS + b[i:]


def edit_numbers(b):
    b = re.sub(r'(\.vb-k3m__stats \{\s*display: grid;\s*grid-template-columns: )repeat\(4,', r'\1repeat(3,', b, count=1)
    b = re.sub(r'(<p class="vb-k3m__lead[^>]*>).*?(</p>)',
               r'\1\n      Пятнадцать лет мы перевозим спецтехнику и негабаритные грузы по всей России и СНГ — '
               r'подбираем транспорт под любые задачи и берём на себя всё документальное оформление.\n    \2', b, count=1, flags=re.S)
    labels = {'500': 'Проверенных ТС', '2000': 'Выполненных перевозок', '15': 'Лет опыта работы',
              '12': 'Лет — средний стаж водителей', '5': 'Лет — максимальный возраст Т/С', '600000': 'Тонн перевезённого груза'}
    stats = []
    for i, (v, suf, _) in enumerate(D.NUMBERS):
        stats.append('<div class="vb-k3m__stat vb-k3m__reveal" style="--vb-k3m-delay: %.1fs"> '
                     '<span class="vb-k3m__value" data-vb-k3m-count="%s" data-vb-k3m-suffix="%s">%s%s</span> '
                     '<span class="vb-k3m__label">%s</span> </div>' % (1 + i * 0.1, v, suf, v, suf, labels[v]))
    a = b.find('<div class="vb-k3m__stats">')
    e = b.find('</section>', a)
    return b[:a] + '<div class="vb-k3m__stats"> %s </div> </div> ' % ' '.join(stats) + b[e:]


STEPS = [
    ('Заявка', 'Оставляете заявку с параметрами груза и маршрутом. Менеджер перезванивает в течение 15 минут и уточняет детали.'),
    ('Расчёт стоимости', 'Рассчитываем стоимость перевозки с учётом всех особенностей груза и маршрута.'),
    ('Согласование условий', 'Согласовываем стоимость и сроки, заключаем договор с фиксированной ценой. Никаких доплат в процессе перевозки.'),
    ('Подбор транспорта', 'Подбираем Т/С, сами оформляем разрешения на негабаритный и тяжеловесный груз, разрабатываем маршрут и при необходимости согласуем его с ГИБДД.'),
    ('Контроль перевозки', 'Отслеживаем груз на каждом этапе и сообщаем статус в режиме реального времени. Решаем любые вопросы в пути.'),
    ('Документы', 'Груз доставлен в целости и сохранности. Подписываем бухгалтерские документы (возможен обмен по ЭДО) и передаём полный пакет документов по перевозке.'),
]


def edit_process(b):
    it = iter(STEPS)
    b = re.sub(r'<p class="vb-f7x-process__card-text">.*?</p>',
               lambda m: '<p class="vb-f7x-process__card-text">%s</p>' % next(it)[1], b, flags=re.S)
    return b.replace('<a href="#" class="vb-f7x-process__cta ak-cta">', '<a href="#quiz" class="vb-f7x-process__cta ak-cta">')


FEATURES = [
    ('01 / Транспорт', 'images/lib__icons__tilda__car_warehouse_cargo.svg', 'Транспорт',
     'Только проверенные и обслуженные машины не старше 5 лет по России и странам СНГ.'),
    ('02 / Экипаж', 'images/lib__icons__tilda__courier_person.svg', 'Опытный экипаж',
     'Водители со средним стажем 12+ лет специализируются на перевозке негабарита и спецтехники по сложным маршрутам.'),
    ('03 / Контроль', 'images/lib__icons__tilda__map_way_mark_where_adress.svg', 'GPS-контроль 24/7',
     'При наличии технической возможности выдаём персональную ссылку на онлайн-отслеживание Т/С с вашим грузом в любое время.'),
    ('04 / Менеджер', ICON_MANAGER, 'Персональный менеджер 24/7',
     'Все вопросы по перевозке решает один менеджер, который на связи 24/7: от заявки до закрывающих документов.'),
    ('05 / Документы', 'images/lib__icons__tilda__list_control.svg', 'Пакет документов',
     'Работаем строго по законодательству РФ: все процедуры прозрачны и фиксируются в ЭДО — без налоговых рисков для заказчика.'),
]


def edit_why(b):
    # У блока был тот же префикс vb-k3m, что и у «В цифрах»: стили и скрипты пересекались
    b = b.replace('vb-k3m', 'vb-k3w')
    b = re.sub(r'(\.vb-k3w__features \{\s*display: grid;\s*grid-template-columns: )repeat\(4,', r'\1repeat(5,', b, count=1)
    if 'ak-why-5' not in b:
        i = b.rfind('</style>')
        b = b[:i] + ('  /* ak-why-5 */\n  @media (min-width: 961px) and (max-width: 1180px) {\n'
                     '    .vb-k3w__features { grid-template-columns: repeat(3, minmax(0, 1fr)); }\n  }\n') + b[i:]
    feats = []
    for i, (idx, icon, title, text) in enumerate(FEATURES):
        feats.append('<article class="vb-k3w__feature vb-k3w__reveal" style="--vb-k3w-delay: %.2fs"> '
                     '<span class="vb-k3w__feature-index">%s</span> <img class="vb-k3w__feature-icon" src="%s" alt="" '
                     'aria-hidden="true" width="36" height="36"> <h3 class="vb-k3w__feature-title">%s</h3> '
                     '<p class="vb-k3w__feature-text">%s</p> </article>' % (1.05 + i * 0.1, idx, icon, title, text))
    a = b.find('<div class="vb-k3w__features">')
    e = b.find('</div> </div> </section>', a)
    return b[:a] + '<div class="vb-k3w__features"> %s ' % ' '.join(feats) + b[e:]


def edit_services(b):
    b = b.replace('из базы <b>500+ перевозчиков</b>', 'из базы <b>500+ машин</b>')
    b = b.replace('Тралы до 60 тонн для длинномерных', 'Тралы от 20 до 100 тонн для длинномерных')
    b = b.replace('Погрузка своим ходом на низкорамник, крепление стропами по ГОСТ, сопровождение по маршруту.',
                  'Погрузка своим ходом на низкорамник, крепление цепями и стропами для безопасности в процессе перевозки.')
    b = b.replace('Фиксация и обрешётка по габаритам.', 'Фиксация, обрешётка по требованию заказчика.')
    b = b.replace('Перезвоним и назовём стоимость в течение 15 минут после заявки.', 'Перезвоним в течение 15 минут и рассчитаем стоимость за 30 минут после заявки.')
    b = b.replace('под ключ, с документами и страхованием.', 'под ключ, с полным пакетом документов.')
    b = b.replace('Оформление допуска, разрешений и военизированное сопровождение.',
                  'Оформление допусков и разрешений, сопровождение по согласованному маршруту.')
    for old, new in [('#tral', '/uslugi'), ('#ekskavator', '/uslugi#ekskavator'), ('#oborudovanie', '/uslugi#oborudovanie'),
                     ('#emkost', '/uslugi#emkosti'), ('#voennaya', '/uslugi#voennaya'), ('#burovaya', '/uslugi#burovaya')]:
        b = b.replace('href="%s" class="vb-k3p__more"' % old, 'href="%s" class="vb-k3p__more"' % new)
    b = b.replace('Расчёт стоимости — в течение 30 минут после заявки.', 'Перезвоним в течение 15 минут и рассчитаем стоимость за 30 минут после заявки.')
    return b


def build_home():
    blocks = {
        'quiz': quiz('Расчёт стоимости', 'Рассчитайте стоимость перевозки <em>за 30 минут</em>',
                     'Оставьте заявку — менеджер перезвонит и назовёт стоимость с учётом всех параметров.'),
        'projects': projects(),
        'footer': footer(),
    }
    head = ('<style id="ak-base-styles">\n%s</style><script id="ak-base-js">\n%s</script>'
            % (read('00-base.css'), read('00-base.js')))
    for p in HOME_FILES:
        with open(p, encoding='utf-8') as f:
            s = f.read()
        s = re.sub(r'<style id="ak-base-styles">.*?</style><script id="ak-base-js">.*?</script>', '', s, flags=re.S)
        s = s.replace('<link rel="shortcut icon" href="images/tildafavicon.ico" type="image/x-icon"/>', ICONS)
        s = re.sub(r'<link rel="icon" href="images/favicon\.ico".*?<link rel="apple-touch-icon"[^>]*>', lambda m: ICONS, s, count=1, flags=re.S)
        i = s.find('<style id="ak-cta-styles">')
        s = s[:i] + head + s[i:]
        s = splice(s, '4555717901', read('01-hero.html'))
        s = edit_rec(s, '4557058501', edit_fleet)
        s = edit_rec(s, '4558726001', edit_numbers)
        s = edit_rec(s, '4562849301', edit_process)
        s = edit_rec(s, '4565523901', edit_why)
        s = edit_rec(s, '4593964301', edit_services)
        for old in ('#zakaz-perevozki', '#zayavka', '#order'):
            s = s.replace('href="%s"' % old, 'href="#quiz"')
        for rec, key in NEW_RECS:
            if '<div id="rec%s"' % rec in s:
                s = splice(s, rec, blocks[key])
            else:
                i = s.rfind('</div> <!--/allrecords-->')
                s = s[:i] + ('<div id="rec%s" class="r t-rec" style=" " data-record-type="1370"> <!-- T1370 --> '
                             '<div class="t1370"> <!-- nominify begin --> %s <!-- nominify end --> </div> </div> '
                             % (rec, blocks[key])) + s[i:]
        s = s.replace('<title>Blank page</title>', '<title>Перевозка спецтехники и негабаритных грузов — Аксера</title>')
        with open(p, 'w', encoding='utf-8') as f:
            f.write(s)
    return blocks


# ── Превью ─────────────────────────────────────────────────────────────────

def localize(s):
    """Адреса сайта → файлы превью (index.html, uslugi.html, usluga-ekskavator.html…)."""
    from hosting import normalize
    s = normalize(s)
    s = re.sub(r'href="/uslugi/([a-z]+)/(#[\w-]*)?"', lambda m: 'href="usluga-%s.html%s"' % (m.group(1), m.group(2) or ''), s)
    s = re.sub(r'href="/(uslugi|proekty|o-kompanii)/(#[\w-]*)?"', lambda m: 'href="%s.html%s"' % (m.group(1), m.group(2) or ''), s)
    s = re.sub(r'href="/(#[\w-]*)?"', lambda m: 'href="index.html%s"' % (m.group(1) or ''), s)
    return s.replace('href="/privacy"', 'href="#"')


def preview(out):
    with open(HOME_FILES[0], encoding='utf-8') as f:
        s = f.read()
    s = re.sub(r'<!DOCTYPE html>\s*', '', s, flags=re.I)
    s = re.sub(r'<script src="https://neo\.tildacdn\.com[^>]*></script>', '', s)
    s = re.sub(r'<script[^>]*tilda-stat[^>]*></script>', '', s)
    s = re.sub(r'</?html[^>]*>|</?head>|</?body[^>]*>', '', s)
    s = re.sub(r'<title>.*?</title>', '<title>Главная страница Аксеры</title>', s, count=1)
    write(os.path.join(out, 'index.html'), localize(s))
    names = ['uslugi', 'proekty', 'o-kompanii'] + ['usluga-' + sid for sid, *_ in D.SERVICES]
    for slug in names:
        with open(os.path.join(AKSERA, slug + '.html'), encoding='utf-8') as f:
            write(os.path.join(out, slug + '.html'), localize(f.read()))


def main():
    home = build_home()
    write(os.path.join(TILDA, 'head.html'), head_code())
    for n, (key) in enumerate(['quiz', 'projects', 'footer'], 1):
        write(os.path.join(TILDA, 'glavnaya', '%02d-%s.html' % (n, key)), home[key])
    write(os.path.join(TILDA, 'glavnaya', '00-hero.html'), read('01-hero.html'))
    for slug, (title, desc, blocks) in pages().items():
        write(os.path.join(AKSERA, slug + '.html'), standalone(title, desc, blocks))
        for n, (key, html_) in enumerate(blocks, 1):
            write(os.path.join(TILDA, slug, '%02d-%s.html' % (n, key)), html_)
    for slug, (title, desc, blocks, extra) in service_pages().items():
        write(os.path.join(AKSERA, slug + '.html'), standalone(title, desc, blocks, extra))
    if len(sys.argv) > 1:
        preview(sys.argv[1])
    print('ok')


if __name__ == '__main__':
    main()
