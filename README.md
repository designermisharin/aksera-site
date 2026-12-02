# Сайт «Аксера»

Перевозка спецтехники и негабаритных грузов по России и СНГ.

- `site/blocks/` — блоки страниц (HTML + CSS)
- `site/build/` — сборка: `data.py` (контакты, услуги), `seo_services.py` (тексты страниц услуг), `build.py`, `hosting.py`
- `site/aksera/` — исходник главной из Тильды, картинки, стили
- `docs/` — готовый сайт для превью на GitHub Pages (закрыт от индексации)

## Пересобрать

```
cd site/build
python3 build.py
python3 hosting.py                                              # архив для хостинга: site/deploy/aksera-site.zip
AKSERA_BASE=/aksera-site AKSERA_OUT=../../docs python3 hosting.py  # превью для GitHub Pages
```

Домен задаётся в `site/build/data.py` (`SITE_URL`).
