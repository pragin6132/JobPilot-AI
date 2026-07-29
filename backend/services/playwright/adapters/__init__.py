from services.playwright.adapters.ashby import AshbyAdapter
from services.playwright.adapters.generic import GenericAdapter
from services.playwright.adapters.greenhouse import GreenhouseAdapter
from services.playwright.adapters.lever import LeverAdapter

ADAPTERS = (GreenhouseAdapter(), LeverAdapter(), AshbyAdapter(), GenericAdapter())


def adapter_for_url(url: str):
    return next(adapter for adapter in ADAPTERS if adapter.matches(url))
