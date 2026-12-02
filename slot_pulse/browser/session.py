from __future__ import annotations

from pathlib import Path

from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright


def launch_context(
    playwright: Playwright,
    *,
    headless: bool,
    storage_state: Path | None,
) -> tuple[Browser, BrowserContext]:
    browser = playwright.chromium.launch(headless=headless)
    if storage_state and storage_state.exists():
        context = browser.new_context(storage_state=str(storage_state))
    else:
        context = browser.new_context()
    return browser, context


def persist_storage(context: BrowserContext, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    context.storage_state(path=str(path))


def open_page(context: BrowserContext, url: str) -> Page:
    page = context.new_page()
    page.goto(url, wait_until="domcontentloaded")
    return page
