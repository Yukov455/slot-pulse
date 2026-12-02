from __future__ import annotations

import random
import time
from datetime import date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx

from slot_pulse.api.client import fetch_next_slot, parse_hit
from slot_pulse.notify.telegram import TelegramNotifier
from slot_pulse.shared.logging_util import append_log

SITE_LABELS = {
    "alpha": "Alpha Center",
    "beta": "Beta Mall",
    "gamma": "Gamma Plaza",
}


def run_api_monitor(
    *,
    endpoint: str,
    site_ids: tuple[str, ...],
    poll_seconds: float,
    log_path: Path,
    notifier: TelegramNotifier,
    tz_name: str = "UTC",
    max_rounds: int | None = None,
) -> None:
    zone = ZoneInfo(tz_name)
    rounds = 0
    headers = {
        "User-Agent": "SlotPulse/0.1 (+local-monitor)",
        "Accept": "application/json",
    }

    with httpx.Client(headers=headers) as client:
        while True:
            request_day = date.today() + timedelta(days=1)
            # keep local calendar aligned if caller passes a zone later
            _ = zone
            for site_id in site_ids:
                label = SITE_LABELS.get(site_id, site_id)
                try:
                    payload = fetch_next_slot(
                        client,
                        endpoint,
                        site_id=site_id,
                        request_date=request_day,
                    )
                except httpx.HTTPError as exc:
                    append_log(log_path, f"{site_id}: request failed ({exc})")
                    time.sleep(random.uniform(0.2, 0.8))
                    continue

                if not payload:
                    append_log(log_path, f"{site_id}: no slot for {request_day}")
                else:
                    hit = parse_hit(site_id, label, payload)
                    if hit:
                        text = (
                            f"Slot open for {hit.site_label} on {hit.slot_date}\n"
                            f"site={hit.site_id}"
                        )
                        append_log(log_path, text.replace("\n", " | "))
                        notifier.send(text)
                    else:
                        append_log(log_path, f"{site_id}: payload ignored")

                time.sleep(random.uniform(0.15, 0.6))

            rounds += 1
            if max_rounds is not None and rounds >= max_rounds:
                break
            time.sleep(poll_seconds + random.uniform(0, 1.5))
