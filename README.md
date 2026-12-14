# ЦИКЛ СИСТЕМА

Лендинг персонального сопровождения в циклических видах спорта: лыжные гонки, триатлон,
велоспорт, активное долголетие. Структура повторяет референс `pro-trener.ru/system`,
тексты — от первого лица (один тренер), тема — тёмная редакционная.

## Запуск

```bash
python3 -m http.server 8787
# открыть http://localhost:8787/index.html
```

Сборка не нужна: статический HTML + CSS + JS, без зависимостей.

## Публикация

Сайт живёт на GitHub Pages: **https://arsenbrsoyan987-eng.github.io/cycl-system/**

```bash
python3 tools/publish_pages.py --dry-run   # что изменится
python3 tools/publish_pages.py             # выложить
```

Скрипт клонирует user-site репозиторий `arsenbrsoyan987-eng.github.io`, копирует туда
`index.html`, `privacy.html`, `offer.html`, `css/`, `js/`, `assets/` в подпапку `cycl-system/`
и пушит. Токен берётся из Keychain (`security find-internet-password -s github.com -w`),
в файлы не пишется. Пересборка Pages занимает 30–90 секунд, адрес постоянный и по HTTPS.

Пути в разметке относительные, поэтому подпапка работает без правок. `canonical` и `og:url`
на всех страницах указывают на этот адрес — при переезде на свой домен их нужно поменять.

## Структура

```
index.html              лендинг (секции: top, who, system, goals, process,
                        diagnostics, price, form, faq)
privacy.html            политика обработки персональных данных
offer.html              договор-оферта
css/style.css           тема, сетки, стили документов (.doc-*),
                        адаптив 1240 / 1120 / 1080 / 900 / 620 px
                        (1080 — переключение на бургер-меню)
js/main.js              sticky-хедер, бургер-меню, reveal при скролле,
                        валидация формы, маска телефона
assets/*.svg            постеры-заглушки (процедурные пейзажи) + favicon.svg
photos/PROMPTS.md       промпты для AI-фотографий под каждое направление
tools/gen_assets.py     генератор SVG-постеров
tools/opt_images.py     проставляет loading="lazy" декоративным постерам
tools/swap_photos.sh    подмена SVG на готовые assets/*.jpg
tools/publish_pages.py  публикация на GitHub Pages
tools/preview.html      превью всех постеров
```

## Страницы документов

`privacy.html` и `offer.html` используют тот же `css/style.css`: общий хедер без меню
(лого + «← На главную»), хлебные крошки, крупный заголовок Oswald, блок оглавления
`.doc__toc` с якорями и текст `.doc__content`. Обе страницы помечены `robots: noindex`
и не входят в основное меню — ссылки на них стоят в форме и в футере.

Чтобы добавить третий документ, скопируйте разметку `privacy.html` и замените
заголовок, `title`/`description`, пункты оглавления и `id` секций (`d1…` / `o1…`).
Стили менять не нужно: `.doc__content` рассчитан на `h2`, `h3`, `p`, `ul`, `b` и ссылки.

## Замена постеров на фотографии

1. Сгенерировать кадры по промптам из `photos/PROMPTS.md`
   (имена: `hero.jpg`, `ski.jpg`, `tri.jpg`, `bike.jpg`, `longevity.jpg`, `me.jpg`).
2. Положить их в `assets/`.
3. `bash tools/swap_photos.sh` — скрипт переключит ссылки в `index.html`.

## Правки контента

- Контакты, имя тренера, цены — заглушки, скопированные со структуры референса.
- Все тексты от первого лица; формулировки «мы / команда / специалисты» не использовать.
- Направления: ровно четыре, порядок — лыжные гонки, триатлон, велоспорт, активное долголетие.
- Даты редакций в документах и `© 2026` в футере обновляются вручную.

## Проверки

```bash
python3 tools/check_links.py       # якоря и ссылки на всех страницах
python3 tools/check_voice.py       # нет форм «мы / наш / команда»
python3 tools/check_contrast.py    # контраст пар цветов по WCAG AA
node tools/check_form.mjs "http://localhost:8787/index.html"
                                   # валидация, маска телефона, ошибки консоли
node tools/probe.mjs "http://localhost:8787/privacy.html" "return document.title" 390 1
                                   # произвольное JS-выражение в headless Chrome
```

`check_links.py` проходит по всем `*.html` в корне: считает битые якоря, пустые `href="#"`
и ссылки на несуществующие страницы (внешние адреса пропускает).

## Скриншоты

```bash
node tools/shoot.mjs "http://localhost:8787/index.html" .shots/e 1440
node tools/shoot.mjs "http://localhost:8787/index.html" .shots/m 390 1
node tools/shoot.mjs "http://localhost:8787/privacy.html" .shots/doc-p 1440
node tools/shot_viewport.mjs "http://localhost:8787/index.html" .shots/nav-view.png 390 800 1 "document.getElementById('burger').click()"
```

`shoot.mjs` снимает страницу целиком и режет на куски по 1600 px; аргументы — URL, префикс,
ширина, мобильный режим, JS перед съёмкой. `shot_viewport.mjs` снимает только первый экран
(нужен для fixed-меню).
