from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Any

import httpx


@dataclass(frozen=True)
class SlotHit:
    site_id: str
    site_label: str
    slot_date: str
    raw: dict[str, Any]


def fetch_next_slot(
    client: httpx.Client,
    endpoint: str,
    *,
    site_id: str,
    request_date: date,
) -> dict[str, Any] | None:
    payload = {
        "siteId": site_id,
        "requestDate": request_date.isoformat(),
        "slots": 1,
    }
    response = client.post(endpoint, json=payload, timeout=20.0)
    response.raise_for_status()
    data = response.json()
    if not data:
        return None
    if isinstance(data, dict) and data.get("available") is False:
        return None
    return data


def parse_hit(site_id: str, site_label: str, payload: dict[str, Any]) -> SlotHit | None:
    if "date" in payload:
        return SlotHit(
            site_id=site_id,
            site_label=site_label,
            slot_date=str(payload["date"]),
            raw=dict(payload),
        )

    # legacy millis timestamp support
    millis = payload.get("Date") or payload.get("dateMillis")
    if millis is None:
        return None
    slot = datetime.fromtimestamp(int(millis) / 1000, tz=timezone.utc)
    return SlotHit(
        site_id=site_id,
        site_label=site_label,
        slot_date=slot.date().isoformat(),
        raw=dict(payload),
    )
