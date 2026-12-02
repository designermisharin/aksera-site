"""Готовый сайт для обычного хостинга (REG.RU, Beget, Timeweb) и Netlify.

    python3 site/build/build.py && python3 site/build/hosting.py

Результат: site/deploy/aksera-site/ и site/deploy/aksera-site.zip — распаковать в корень сайта (public_html / www).
Адреса страниц: /, /uslugi/, /uslugi/<услуга>/, /proekty/, /o-kompanii/ (каждая страница — папка с index.html).
Добавляет canonical, Open Graph, разметку Schema.org, sitemap.xml, robots.txt, llms.txt, 404 и .htaccess.
Домен берётся из data.SITE_URL.
"""
import datetime
import os
import re
import shutil
import zipfile

import build as B
import data as D
import seo_services as S
from netlify import NOT_FOUND, clean

OUT = os.path.join(B.SITE, 'deploy')
DIR = os.path.join(OUT, 'aksera-site')
# Превью на GitHub Pages живёт в подпапке (designermisharin.github.io/aksera-site/):
#   AKSERA_BASE=/aksera-site AKSERA_OUT=путь python3 hosting.py
# Тогда ко всем адресам добавляется префикс, а страницы закрываются от индексации (это копия, не основной сайт).
BASE = os.environ.get('AKSERA_BASE', '').rstrip('/')
if os.environ.get('AKSERA_OUT'):
    DIR = os.environ['AKSERA_OUT']


def rebase(s):
    if not BASE:
        return s
    s = re.sub(r'((?:href|src|srcset|data-original|data-src|action)=["\'])/(?!/)', r'\1%s/' % BASE, s)
    s = re.sub(r'(url\(["\']?)/(?!/)', r'\1%s/' % BASE, s)
    s = re.sub(r'(["\'])/(images|css|js)/', r'\1%s/\2/' % BASE, s)
    return s.replace('content="index, follow, max-image-preview:large"', 'content="noindex, nofollow"')
SLUGS = [s[0] for s in D.SERVICES]
TODAY = datetime.date.today().isoformat()

HOME_TITLE = 'Перевозка спецтехники и негабаритных грузов по России и СНГ — Аксера'
HOME_DESC = ('Перевозка спецтехники, оборудования и негабаритных грузов по России и СНГ. Тралы от 20 до 100 т, '
             'разрешения и сопровождение. Перезвоним за 15 минут, рассчитаем за 30.')


def normalize(s):
    """Ссылки исходников (/uslugi, /uslugi#ekskavator) → адреса сайта (/uslugi/, /uslugi/ekskavator/)."""
    slugs = '|'.join(SLUGS + ['emkost'])
    s = re.sub(r'href="/uslugi#(%s)"' % slugs, lambda m: 'href="/uslugi/%s/"' % ('emkosti' if m.group(1) == 'emkost' else m.group(1)), s)
    s = re.sub(r'href="/(uslugi|proekty|o-kompanii)(#[\w-]+)?"', lambda m: 'href="/%s/%s"' % (m.group(1), m.group(2) or ''), s)
    return s


def absolute_assets(s):
    s = re.sub(r'((?:src|href|srcset|data-original|data-src|content)=["\'])(images|css|js|files)/', r'\1/\2/', s)
    s = re.sub(r'(url\(["\']?)(images|css|js)/', r'\1/\2/', s)
    s = re.sub(r'(["\'])images/(tild|lib__)', r'\1/images/\2', s)
    return s


def head_tags(path, title, desc):
    full = D.SITE_URL + path
    tags = [
        '<link rel="canonical" href="%s">' % full,
        '<meta name="robots" content="index, follow, max-image-preview:large">',
        '<meta property="og:type" content="website">',
        '<meta property="og:locale" content="ru_RU">',
        '<meta property="og:site_name" content="Аксера">',
        '<meta property="og:url" content="%s">' % full,
        '<meta property="og:title" content="%s">' % B.esc(title),
        '<meta property="og:description" content="%s">' % B.esc(desc),
        '<meta property="og:image" content="%s/images/og.jpg">' % D.SITE_URL,
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="theme-color" content="#000000">',
    ]
    return '\n'.join(tags) + '\n' + B.ld(B.org_ld())


def page_meta(s):
    title = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    m = re.search(r'<meta name="description" content="([^"]*)"', s)
    return title, m.group(1) if m else ''


def home():
    with open(B.HOME_FILES[0], encoding='utf-8') as f:
        s = clean(f.read())
    s = re.sub(r'<meta property="og:[^>]*>\s*', '', s)
    s = re.sub(r'<link rel="canonical"[^>]*>\s*', '', s)
    s = re.sub(r'<meta name="description"[^>]*>\s*', '', s)
    s = s.replace('<title>Перевозка спецтехники и негабаритных грузов — Аксера</title>',
                  '<title>%s</title>\n<meta name="description" content="%s">\n%s%s' % (
                      HOME_TITLE, B.esc(HOME_DESC), head_tags('/', HOME_TITLE, HOME_DESC),
                      B.ld({'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'Аксера',
                            'url': D.SITE_URL + '/', 'inLanguage': 'ru'})), 1)
    assert HOME_TITLE in s
    return normalize(s)


def inner(src, path):
    with open(os.path.join(B.AKSERA, src), encoding='utf-8') as f:
        s = clean(f.read())
    title, desc = page_meta(s)
    s = s.replace('<link rel="apple-touch-icon" href="images/apple-touch-icon.png">',
                  '<link rel="apple-touch-icon" href="images/apple-touch-icon.png">\n' + head_tags(path, title, desc), 1)
    assert 'og:title' in s
    if path in ('/uslugi/', '/proekty/', '/o-kompanii/'):
        name = {'/uslugi/': 'Услуги', '/proekty/': 'Проекты', '/o-kompanii/': 'О компании'}[path]
        s = s.replace('</title>', '</title>\n' + B.ld(B.crumbs_ld([('Главная', '/'), (name, path)])).rstrip(), 1)
    return absolute_assets(normalize(s))


def write(rel, text):
    if rel.endswith('.html'):
        text = rebase(text)
    p = os.path.join(DIR, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)


def og_image():
    from PIL import Image, ImageDraw, ImageFont
    src = os.path.join(B.AKSERA, 'images', 'tild6431-3164-4464-b166-633363613033__photo-1756888218811-.jpg')
    im = Image.open(src).convert('RGB')
    w, h = im.size
    r = max(1200 / w, 630 / h)
    im = im.resize((int(w * r) + 1, int(h * r) + 1))
    x, y = (im.width - 1200) // 2, (im.height - 630) // 2
    im = im.crop((x, y, x + 1200, y + 630))
    shade = Image.new('RGB', im.size, (0, 0, 0))
    im = Image.blend(im, shade, 0.55)
    d = ImageDraw.Draw(im)
    try:
        big = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 64)
        small = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 30)
    except OSError:
        big = small = ImageFont.load_default()
    d.text((72, 72), 'АКСЕРА', font=small, fill=(232, 160, 32))
    d.text((72, 380), 'ПЕРЕВОЗКА СПЕЦТЕХНИКИ', font=big, fill=(255, 255, 255))
    d.text((72, 456), 'И НЕГАБАРИТНЫХ ГРУЗОВ', font=big, fill=(232, 160, 32))
    d.text((72, 548), 'Россия и СНГ · ' + D.PHONE, font=small, fill=(204, 204, 204))
    im.save(os.path.join(DIR, 'images', 'og.jpg'), quality=85)


def sitemap(paths):
    rows = []
    for p in paths:
        pr = '1.0' if p == '/' else ('0.9' if p.count('/') == 3 or p == '/uslugi/' else '0.6')
        rows.append('  <url><loc>%s%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>' % (D.SITE_URL, p, TODAY, pr))
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join(rows)


ROBOTS = '''User-agent: *
Allow: /
Disallow: /404.html

# Поисковые и ИИ-боты не закрыты: Яндекс, Google, Bing, ChatGPT, Perplexity, Claude
User-agent: Yandex
Allow: /

Sitemap: {url}/sitemap.xml
'''


def llms():
    out = ['# Аксера', '',
           '> Транспортно-экспедиционная компания из Екатеринбурга. Перевозка спецтехники, промышленного оборудования '
           'и негабаритных грузов по России и странам СНГ: подбор трала или другого транспорта, оформление разрешений '
           'на негабарит и тяжеловес, сопровождение груза до сдачи.', '',
           '- Телефон: %s' % D.PHONE, '- Почта: %s' % D.EMAIL, '- Адрес: %s' % D.ADDRESS,
           '- Юрлицо: %s, ИНН %s, ОГРН %s' % (D.COMPANY, D.INN, D.OGRN),
           '- Транспорт: тралы от 20 до 100 т (низкорамные, раздвижные, корыто), площадки, шаланды, еврофуры',
           '- Расчёт стоимости: перезваниваем в течение 15 минут, рассчитываем за 30 минут', '',
           '## Страницы', '',
           '- [Главная](%s/): обзор услуг и транспорта' % D.SITE_URL,
           '- [Все услуги](%s/uslugi/): 18 направлений перевозок' % D.SITE_URL,
           '- [Проекты](%s/proekty/): примеры выполненных перевозок' % D.SITE_URL,
           '- [О компании](%s/o-kompanii/): парк, принципы работы, цифры' % D.SITE_URL, '',
           '## Услуги', '']
    for sid, name, *_ in D.SERVICES:
        out.append('- [%s](%s/uslugi/%s/): %s' % (name, D.SITE_URL, sid, S.PAGES[sid]['desc']))
    return '\n'.join(out) + '\n'


def htaccess():
    host = re.sub(r'^https?://', '', D.SITE_URL).rstrip('/')
    old = '\n'.join('Redirect 301 /%s.html /%s/' % (p, p) for p in ('uslugi', 'proekty', 'o-kompanii'))
    return '''AddDefaultCharset UTF-8
DirectoryIndex index.html
ErrorDocument 404 /404.html
Options -Indexes

RewriteEngine On
# https и адрес без www
RewriteCond %{{HTTPS}} off [OR]
RewriteCond %{{HTTP_HOST}} ^www\\. [NC]
RewriteRule ^(.*)$ https://{host}/$1 [R=301,L]
# Адреса без слэша в конце → со слэшем (/uslugi → /uslugi/)
RewriteCond %{{REQUEST_FILENAME}} -d
RewriteCond %{{REQUEST_URI}} !/$
RewriteRule ^(.*)$ /$1/ [R=301,L]
# Старый адрес главной из Тильды
RewriteRule ^page288667209\\.html$ / [R=301,L]
{old}

<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css application/javascript text/plain application/xml image/svg+xml
</IfModule>
<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresByType image/jpeg "access plus 1 year"
  ExpiresByType image/png "access plus 1 year"
  ExpiresByType image/webp "access plus 1 year"
  ExpiresByType image/svg+xml "access plus 1 year"
  ExpiresByType text/css "access plus 1 month"
  ExpiresByType application/javascript "access plus 1 month"
  ExpiresByType text/html "access plus 0 seconds"
</IfModule>
'''.format(host=host, old=old)


def main():
    shutil.rmtree(DIR, ignore_errors=True)
    os.makedirs(DIR)
    for d in ('css', 'js', 'images'):
        shutil.copytree(os.path.join(B.AKSERA, d), os.path.join(DIR, d))
    stat = os.path.join(DIR, 'js', 'tilda-stat-1.0.min.js')
    if os.path.exists(stat):
        os.remove(stat)
    paths = ['/']
    write('index.html', home())
    for src, path in (('uslugi.html', '/uslugi/'), ('proekty.html', '/proekty/'), ('o-kompanii.html', '/o-kompanii/')):
        write(path.strip('/') + '/index.html', inner(src, path))
        paths.append(path)
        if path == '/uslugi/':
            for sid in SLUGS:
                p = '/uslugi/%s/' % sid
                write(p.strip('/') + '/index.html', inner('usluga-%s.html' % sid, p))
                paths.append(p)
    shutil.copy(os.path.join(B.AKSERA, 'images', 'favicon.ico'), os.path.join(DIR, 'favicon.ico'))
    write('404.html', NOT_FOUND.replace('<title>', B.ICONS.replace('images/', '/images/') + '\n<title>', 1))
    write('sitemap.xml', sitemap(paths))
    write('robots.txt', ROBOTS.format(url=D.SITE_URL))
    write('llms.txt', llms())
    write('.htaccess', htaccess())
    write('_redirects', '/uslugi.html /uslugi/ 301\n/proekty.html /proekty/ 301\n/o-kompanii.html /o-kompanii/ 301\n')
    og_image()
    if BASE:
        write('.nojekyll', '')
        print(len(paths), 'страниц ->', DIR)
        return
    z = os.path.join(OUT, 'aksera-site.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(DIR):
            for n in sorted(files):
                p = os.path.join(root, n)
                zf.write(p, os.path.relpath(p, DIR))
    for alias in ('aksera-netlify.zip', 'aksera-beget.zip', 'aksera-regru.zip'):
        shutil.copy(z, os.path.join(OUT, alias))
    print(len(paths), 'страниц;', z, os.path.getsize(z))


if __name__ == '__main__':
    main()
