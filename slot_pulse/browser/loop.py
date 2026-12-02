from __future__ import annotations

import time
from pathlib import Path

from playwright.sync_api import sync_playwright

from slot_pulse.browser.checker import fill_filters, inspect_availability
from slot_pulse.browser.selectors import DEMO
from slot_pulse.browser.session import launch_context, open_page, persist_storage
from slot_pulse.notify.telegram import TelegramNotifier
from slot_pulse.shared.logging_util import append_log


def run_browser_monitor(
    *,
    base_url: str,
    poll_seconds: float,
    headless: bool,
    storage_path: Path,
    log_path: Path,
    notifier: TelegramNotifier,
    city: str = "North Hub",
    category: str = "Short visit",
    purpose: str = "Tourism",
    max_cycles: int | None = None,
) -> None:
    cycles = 0
    with sync_playwright() as playwright:
        browser, context = launch_context(
            playwright,
            headless=headless,
            storage_state=storage_path,
        )
        try:
            page = open_page(context, base_url)
            while True:
                fill_filters(
                    page,
                    DEMO,
                    city=city,
                    category=category,
                    purpose=purpose,
                )
                result = inspect_availability(page, DEMO)
                if result.available:
                    message = f"Slot found: {result.detail}"
                    append_log(log_path, message)
                    notifier.send(message)
                else:
                    append_log(log_path, f"No slot ({result.detail})")

                persist_storage(context, storage_path)
                cycles += 1
                if max_cycles is not None and cycles >= max_cycles:
                    break
                time.sleep(poll_seconds)
        finally:
            context.close()
            browser.close()
