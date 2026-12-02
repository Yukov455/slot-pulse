from __future__ import annotations

from dataclasses import dataclass

from playwright.sync_api import Page

from slot_pulse.browser.selectors import PortalSelectors


@dataclass(frozen=True)
class CheckResult:
    available: bool
    detail: str


def fill_filters(
    page: Page,
    selectors: PortalSelectors,
    *,
    city: str,
    category: str,
    purpose: str,
) -> None:
    page.select_option(selectors.city, label=city)
    page.select_option(selectors.category, label=category)
    page.select_option(selectors.purpose, label=purpose)
    page.click(selectors.submit)
    page.wait_for_timeout(400)


def inspect_availability(page: Page, selectors: PortalSelectors) -> CheckResult:
    flag = page.locator(selectors.earliest_flag)
    if flag.count() == 0:
        status = page.locator(selectors.status_box).inner_text().strip()
        return CheckResult(available=False, detail=status or "no slot marker")

    text = flag.inner_text().strip()
    if "Earliest" in text or "available" in text.lower():
        return CheckResult(available=True, detail=text)
    return CheckResult(available=False, detail=text or "marker present but empty")
