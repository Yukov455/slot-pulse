from __future__ import annotations

from pathlib import Path

from slot_pulse.browser.loop import run_browser_monitor
from slot_pulse.notify.telegram import build_notifier
from slot_pulse.shared.settings import get_settings


def main() -> None:
    settings = get_settings()
    notifier = build_notifier(settings.telegram_bot_token, settings.telegram_chat_id)
    run_browser_monitor(
        base_url=settings.browser_base_url,
        poll_seconds=settings.browser_poll_seconds,
        headless=settings.browser_headless,
        storage_path=Path(settings.browser_storage_state),
        log_path=Path("logs/browser_monitor.log"),
        notifier=notifier,
    )


if __name__ == "__main__":
    main()
