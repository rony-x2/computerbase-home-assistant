"""Gemeinsame Hilfen für die Tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.computerbase.const import CONF_FEEDS, CONF_INTERVALL, DOMAIN, feed_url
from homeassistant.core import HomeAssistant

FIXTURES = Path(__file__).parent / "fixtures"
JETZT = "2026-12-14 07:00:00+00:00"


def fixture(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def feeds_bereitstellen(aioclient_mock: AiohttpClientMocker, **feeds: str) -> None:
    aioclient_mock.clear_requests()
    for slug, datei in feeds.items():
        aioclient_mock.get(feed_url(slug), text=fixture(datei))


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture
def eintrag(hass: HomeAssistant) -> MockConfigEntry:
    e = MockConfigEntry(
        domain=DOMAIN,
        title="ComputerBase",
        data={},
        options={CONF_FEEDS: ["news", "artikel", "grafikkarten"], CONF_INTERVALL: 10},
    )
    e.add_to_hass(hass)
    return e
