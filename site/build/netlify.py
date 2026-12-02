"""Архив сайта для Netlify: python3 site/build/netlify.py → site/deploy/aksera-netlify.zip

Берёт готовые страницы из site/aksera (сначала запустите build.py), убирает счётчики Тильды
и упаковывает всё в zip, который можно перетащить в Netlify (Deploys → Drag and drop).
"""
import os
import re
import shutil
import zipfile

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(SITE, 'aksera')
OUT = os.path.join(SITE, 'deploy')
DIR = os.path.join(OUT, 'aksera-netlify')

PAGES = {'index.html': 'page288667209.html', 'uslugi.html': 'uslugi.html',
         'proekty.html': 'proekty.html', 'o-kompanii.html': 'o-kompanii.html'}

NOT_FOUND = '''<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Страница не найдена — Аксера</title>
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@500&amp;family=Golos+Text:wght@400;500&amp;display=swap" rel="stylesheet">
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#000;color:#ccc;font-family:'Golos Text',sans-serif;text-align:center;padding:24px}
h1{margin:0 0 12px;font:500 clamp(64px,12vw,140px)/1 Oswald,sans-serif;color:#fff}a{color:#E8A020}</style></head>
<body><div><h1>404</h1><p>Такой страницы нет. <a href="/">Вернуться на главную</a></p></div></body></html>
'''

REDIRECTS = '''/uslugi      /uslugi.html      200
/proekty     /proekty.html     200
/o-kompanii  /o-kompanii.html  200
'''


# Для обычного хостинга на Apache (Beget, Timeweb, REG.RU): короткие адреса и страница 404
HTACCESS = '''ErrorDocument 404 /404.html
DirectoryIndex index.html
RewriteEngine On
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{DOCUMENT_ROOT}/$1.html -f
RewriteRule ^([a-z-]+)/?$ $1.html [L]
'''


def clean(s):
    s = re.sub(r'<script[^>]*tilda-stat[^>]*></script>', '', s)
    s = re.sub(r'<script[^>]*>(?:(?!</script>).)*tilda-stat-1\.0\.min\.js(?:(?!</script>).)*</script>', '', s, flags=re.S)
    s = re.sub(r'<script src="https://neo\.tildacdn\.com[^>]*></script>', '', s)
    # Страницы политики пока нет
    return s.replace('href="/privacy"', 'href="#"')


def main():
    shutil.rmtree(DIR, ignore_errors=True)
    os.makedirs(DIR)
    for d in ('css', 'js', 'images'):
        shutil.copytree(os.path.join(SRC, d), os.path.join(DIR, d))
    os.remove(os.path.join(DIR, 'js', 'tilda-stat-1.0.min.js'))
    for out, src in PAGES.items():
        with open(os.path.join(SRC, src), encoding='utf-8') as f:
            s = clean(f.read())
        with open(os.path.join(DIR, out), 'w', encoding='utf-8') as f:
            f.write(s)
    for name, text in (('404.html', NOT_FOUND), ('_redirects', REDIRECTS), ('.htaccess', HTACCESS)):
        with open(os.path.join(DIR, name), 'w', encoding='utf-8') as f:
            f.write(text)
    z = os.path.join(OUT, 'aksera-netlify.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(DIR):
            for n in sorted(files):
                p = os.path.join(root, n)
                zf.write(p, os.path.relpath(p, DIR))
    print(z, os.path.getsize(z))


if __name__ == '__main__':
    main()
