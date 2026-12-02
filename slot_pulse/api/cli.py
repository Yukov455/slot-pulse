from __future__ import annotations

from pathlib import Path

from slot_pulse.api.loop import run_api_monitor
from slot_pulse.notify.telegram import build_notifier
from slot_pulse.shared.settings import get_settings


def main() -> None:
    settings = get_settings()
    notifier = build_notifier(settings.telegram_bot_token, settings.telegram_chat_id)
    run_api_monitor(
        endpoint=settings.api_endpoint,
        site_ids=settings.site_id_list(),
        poll_seconds=settings.api_poll_seconds,
        log_path=Path("logs/api_monitor.log"),
        notifier=notifier,
    )


if __name__ == "__main__":
    main()
