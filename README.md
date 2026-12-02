# Slot Pulse

Набор инструментов для **мониторинга свободных слотов** (запись / бронирование):

| Режим | Как работает | Когда использовать |
|--------|----------------|---------------------|
| **Browser monitor** | Playwright открывает портал, выбирает фильтры (город / категория / цель), жмёт проверку и ищет маркер вроде «Earliest / available» | Сайт отдаёт слоты только через UI (выпадающие списки, кнопки) |
| **API monitor** | Периодически дергает HTTP endpoint по списку `siteId`, парсит ответ | Есть JSON/API «следующий свободный слот» |

При нахождении слота — **алерт в Telegram** (или в stdout, если токен не задан).

В репозитории есть **локальные демо** (HTML-портал + mock API), чтобы прогнать весь цикл без чужих сайтов.

> Это учебный / каркасный проект. Перед работой с реальными площадками учитывайте их ToS и законы. Секреты только в `.env`.

---

## Возможности

- Два независимых пайплайна: UI и API  
- Конфиг через переменные окружения (`pydantic-settings`)  
- Сохранение browser `storage_state` (куки / сессия между запусками)  
- Логи в `logs/`  
- Telegram-уведомления через Bot API  
- Демо без внешних зависимостей (кроме Python / Playwright)

---

## Структура проекта

```
slot-pulse/
├── slot_pulse/
│   ├── browser/          # Playwright-монитор
│   │   ├── cli.py        # точка входа slot-pulse-browser
│   │   ├── loop.py       # цикл опроса
│   │   ├── session.py    # браузер, context, storage
│   │   ├── checker.py    # заполнение фильтров + проверка маркера
│   │   └── selectors.py  # CSS-селекторы (для демо / замена под цель)
│   ├── api/              # HTTP-монитор
│   │   ├── cli.py        # точка входа slot-pulse-api
│   │   ├── loop.py       # цикл по сайтам
│   │   └── client.py     # запрос + разбор ответа
│   ├── notify/
│   │   └── telegram.py   # отправка сообщений
│   └── shared/
│       ├── settings.py   # настройки из .env
│       └── logging_util.py
├── demos/
│   ├── browser_site/     # локальный HTML «портал записи»
│   └── api_mock/         # крошечный JSON API со случайными слотами
├── tests/
├── .env.example
└── pyproject.toml
```

---

## Требования

- Python **3.11+** (в `pyproject.toml`; на 3.9 часть синтаксиса может не подойти)  
- macOS / Linux / Windows  
- для browser-режима: Chromium через Playwright  

---

## Установка

```bash
git clone https://github.com/Yukov455/slot-pulse.git
cd slot-pulse

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -U pip setuptools wheel
pip install -e .
playwright install chromium

cp .env.example .env
# при желании заполните TELEGRAM_BOT_TOKEN и TELEGRAM_CHAT_ID
```

Консольные команды после установки:

- `slot-pulse-browser`
- `slot-pulse-api`

Либо:

```bash
python -m slot_pulse.browser.cli
python -m slot_pulse.api.cli
```

---

## Быстрый старт: browser demo

**Терминал 1 — демо-сайт:**

```bash
python -m http.server 8765 --directory demos/browser_site
```

Открой в браузере: http://127.0.0.1:8765  

**Терминал 2 — монитор:**

```bash
source .venv/bin/activate
slot-pulse-browser
```

Что происходит:

1. Открывается демо-портал  
2. Выбираются город / категория / цель  
3. Нажимается «Check slots»  
4. Если в DOM есть `#earliest-slot` с текстом про available / Earliest — шлётся алерт  
5. Сессия пишется в `storage_state.json`, лог — в `logs/browser_monitor.log`  
6. Пауза `BROWSER_POLL_SECONDS` и снова  

На демо слот чаще появляется для **North Hub** (случайность в JS).

---

## Быстрый старт: API demo

**Терминал 1 — mock API:**

```bash
python demos/api_mock/server.py
# слушает http://127.0.0.1:8766
```

**Терминал 2 — монитор:**

```bash
source .venv/bin/activate
slot-pulse-api
```

Что происходит:

1. Для каждого `siteId` из `API_SITE_IDS` уходит POST JSON  
2. Если в ответе есть свободная дата — алерт  
3. Лог: `logs/api_monitor.log`  
4. Пауза `API_POLL_SECONDS` (+ небольшой jitter)  

Mock с большей вероятностью отдаёт слоты для `alpha` и `beta`.

---

## Конфигурация (`.env`)

Скопируйте из `.env.example`:

| Переменная | Назначение | По умолчанию |
|------------|------------|--------------|
| `TELEGRAM_BOT_TOKEN` | токен бота | пусто → stdout |
| `TELEGRAM_CHAT_ID` | чат для алертов | пусто |
| `BROWSER_BASE_URL` | URL портала | `http://127.0.0.1:8765` |
| `BROWSER_POLL_SECONDS` | пауза между проверками UI | `15` |
| `BROWSER_HEADLESS` | headless Chromium | `true` |
| `BROWSER_STORAGE_STATE` | файл сессии | `storage_state.json` |
| `API_ENDPOINT` | URL опроса слотов | `http://127.0.0.1:8766/slots/next` |
| `API_POLL_SECONDS` | пауза между кругами API | `20` |
| `API_SITE_IDS` | список id через запятую | `alpha,beta,gamma` |

Пример алерта в Telegram:

```text
Slot open for Alpha Center on 2026-12-18
site=alpha
```

---

## Как устроен browser-монитор

1. `session.launch_context` — Chromium + опционально загрузка `storage_state`  
2. `open_page` — переход на `BROWSER_BASE_URL`  
3. `fill_filters` — `select_option` по `#city`, `#category`, `#purpose`, клик `#check-slots`  
4. `inspect_availability` — ищет `#earliest-slot` / текст статуса  
5. При успехе — `TelegramNotifier.send`  
6. `persist_storage` — сохраняет куки между циклами  

**Под свой сайт:** поменяйте селекторы в `slot_pulse/browser/selectors.py` и при необходимости логику в `checker.py` (другие поля, логин, капча — отдельным шагом).

---

## Как устроен API-монитор

1. Для каждого site id — `POST` с телом `{ siteId, requestDate, slots }`  
2. `parse_hit` понимает:
   - современный ответ: `{ "date": "YYYY-MM-DD", ... }`
   - legacy: поле `Date` в миллисекундах  
3. Пустой ответ / `available: false` — слота нет  

**Под свой API:** укажите `API_ENDPOINT` и при необходимости подправьте `client.py` под формат провайдера.

---

## Уведомления

`slot_pulse/notify/telegram.py`:

- если нет token/chat — печать `[notify:stdout] ...`  
- если есть — `sendMessage` в Bot API  
- ошибки сети логируются, цикл мониторинга не падает из‑за одного сбоя Telegram  

Создать бота: [@BotFather](https://t.me/BotFather) → токен; `chat_id` — себе в личку боту и через `getUpdates`, либо id группы.

---

## Тесты

```bash
source .venv/bin/activate
pip install pytest
PYTHONPATH=. pytest tests/ -q
```

Сейчас покрыт разбор ответа API (`parse_hit`).

---

## Типичный сценарий разработки

1. Поднять демо, убедиться что алерты и логи пишутся  
2. Подключить Telegram  
3. Для UI-цели: скопировать селекторы с реального портала в `selectors.py`, проверить один проход с `BROWSER_HEADLESS=false`  
4. Для API-цели: подставить endpoint и формат JSON  
5. Добавить прокси / антибот / капчу отдельно (в каркасе сознательно нет жёсткой привязки к чужим сайтам)

---

## Безопасность

- Не коммитьте `.env`, `storage_state.json`, логи с ПДн  
- Не храните пароли в коде  
- Не используйте инструмент для нарушения правил площадок  

---

## Лицензия / статус

Учебный каркас, без гарантий. PR и доработки приветствуются.
