# Slot Pulse

Toolkit for watching appointment / booking slots:

1. **Browser monitor** — Playwright fills filters on a portal and looks for an “earliest / available” marker, then alerts via Telegram (or stdout).
2. **API monitor** — polls an HTTP endpoint for the next free slot across several sites.

Includes **local demos** so you can run the full loop without third-party sites.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
playwright install chromium
cp .env.example .env
```

## Demo: browser

```bash
# terminal 1
python -m http.server 8765 --directory demos/browser_site

# terminal 2
slot-pulse-browser
# or: python -m slot_pulse.browser.cli
```

## Demo: API

```bash
# terminal 1
python demos/api_mock/server.py

# terminal 2
slot-pulse-api
```

## Config

See `.env.example`. Without Telegram token/chat id, alerts print to stdout.

## Notes

- Credentials and tokens stay in `.env` (never commit).
- Storage state for the browser session can be saved to `storage_state.json`.
- Replace demo selectors / endpoint when pointing at a real portal — keep ToS and local law in mind.
