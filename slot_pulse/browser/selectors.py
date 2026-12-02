"""CSS/selectors for the demo booking portal (replace for a real target)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PortalSelectors:
    city: str = "#city"
    category: str = "#category"
    purpose: str = "#purpose"
    submit: str = "#check-slots"
    earliest_flag: str = "#earliest-slot"
    status_box: str = "#status"


DEMO = PortalSelectors()
