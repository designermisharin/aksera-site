"""Пакет для переноса сайта в Тильду: python3 site/build/tilda.py → site/deploy/aksera-tilda.zip

Сначала запустите build.py. Каждый блок — отдельный файл для блока T123 «HTML-код».
Пути к картинкам заменяются на адреса CDN Тильды (фото изначально загружены в этот проект Тильды),
иконки встраиваются прямо в код. Папка images/ лежит в пакете на случай, если фото придётся перезалить.
"""
import os
import re
import shutil
import urllib.parse
import zipfile

import build as B

OUT = os.path.join(B.SITE, 'deploy')
DIR = os.path.join(OUT, 'aksera-tilda')
CDN = 'https://static.tildacdn.com/'

HOME_NAMES = {
    '4555717901': 'hero-pervyy-ekran', '4557058501': 's-kem-rabotaem-i-transport', '4560683301': 'nam-doveryayut',
    '4558726001': 'v-cifrah', '4562849301': 'etapy', '4565523901': 'pochemu-vybirayut', '4593964301': 'uslugi',
    '4600000101': 'kviz', '4600000201': 'proekty', '4600000301': 'podval',
}

PAGES = [
    ('glavnaya', '/', 'Главная', 'Перевозка спецтехники и негабаритных грузов — Аксера',
     'Перевозка спецтехники, оборудования и негабаритных грузов по России и СНГ. Подбор транспорта, разрешения и сопровождение. Расчёт за 30 минут.'),
    ('uslugi', '/uslugi', 'Услуги', None, None),
    ('proekty', '/proekty', 'Проекты', None, None),
    ('o-kompanii', '/o-kompanii', 'О компании', None, None),
]


def icon_uri(name):
    with open(os.path.join(B.AKSERA, 'images', name), encoding='utf-8') as f:
        svg = re.sub(r'<metadata>.*?</metadata>', '', f.read(), flags=re.S)
        svg = re.sub(r'\s*xmlns:c2pa="[^"]*"', '', svg)
        svg = re.sub(r'\s+', ' ', svg).strip()
    return 'data:image/svg+xml,' + urllib.parse.quote(svg, safe=':/=;,-.()')


def to_tilda(s):
    # images/tild3338-…__photo.jpg → https://static.tildacdn.com/tild3338-…/photo.jpg
    s = re.sub(r'images/(tild[0-9a-f]{4}-[0-9a-f-]+)__([^"\'\s)]+)', lambda m: CDN + m.group(1) + '/' + m.group(2), s)
    s = re.sub(r'images/(lib__icons__tilda__[a-z_]+\.svg)', lambda m: icon_uri(m.group(1)), s)
    left = re.findall(r'images/[^"\'\s)]+', s)
    assert not left, left
    return s


def home_blocks():
    with open(B.HOME_FILES[0], encoding='utf-8') as f:
        s = f.read()
    out = []
    for rec in re.findall(r'<div id="rec(\d+)"[^>]*data-record-type="1370"', s):
        a, b = B.rec_bounds(s, rec)
        out.append((HOME_NAMES[rec], s[a:b].strip()))
    return out


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def main():
    shutil.rmtree(DIR, ignore_errors=True)
    built = B.pages()
    sizes = {}
    for slug, url, name, title, desc in PAGES:
        blocks = home_blocks() if slug == 'glavnaya' else built[slug][2]
        for n, (key, html) in enumerate(blocks, 1):
            fn = '%02d-%s.html' % (n, key)
            write(os.path.join(DIR, slug, fn), to_tilda(html))
            sizes[(slug, fn)] = len(html.encode('utf-8'))
    write(os.path.join(DIR, '00-head-kod.html'), B.head_code())
    shutil.copytree(os.path.join(B.AKSERA, 'images'), os.path.join(DIR, 'images'),
                    ignore=shutil.ignore_patterns('tildacopy*', '*.ico'))
    z = os.path.join(OUT, 'aksera-tilda.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        extra = os.path.join(B.SITE, 'deploy', 'ИНСТРУКЦИЯ-Тильда.md')
        if os.path.exists(extra):
            zf.write(extra, 'ИНСТРУКЦИЯ-Тильда.md')
        for root, _, files in os.walk(DIR):
            for n in sorted(files):
                p = os.path.join(root, n)
                zf.write(p, os.path.relpath(p, DIR))
    for k, v in sorted(sizes.items()):
        print('%-12s %-36s %6.1f КБ' % (k[0], k[1], v / 1024))
    print(z, os.path.getsize(z))


if __name__ == '__main__':
    main()
