from __future__ import annotations

from dataclasses import dataclass

import httpx


@dataclass(frozen=True)
class TelegramNotifier:
    token: str
    chat_id: str

    @property
    def enabled(self) -> bool:
        return bool(self.token and self.chat_id)

    def send(self, text: str) -> bool:
        if not self.enabled:
            print(f"[notify:stdout] {text}")
            return True

        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "disable_web_page_preview": True,
        }
        try:
            response = httpx.post(url, json=payload, timeout=20.0)
            response.raise_for_status()
            return True
        except httpx.HTTPError as exc:
            print(f"[notify:error] {exc}")
            return False


def build_notifier(token: str, chat_id: str) -> TelegramNotifier:
    return TelegramNotifier(token=token, chat_id=chat_id)
