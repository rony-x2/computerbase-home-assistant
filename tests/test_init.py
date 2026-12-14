"""Einrichtung, Entitäten, Ereignisse."""

from __future__ import annotations

from datetime import timedelta

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_capture_events, async_fire_time_changed
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.computerbase.const import EREIGNIS, feed_url
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from .conftest import JETZT, feeds_bereitstellen, fixture

ALT = {"news": "news.xml", "artikel": "artikel.xml", "grafikkarten": "grafikkarten.xml"}
NEU = {"news": "news_neu.xml", "artikel": "artikel.xml", "grafikkarten": "grafikkarten_neu.xml"}


async def _weiter(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    freezer.tick(timedelta(minutes=11))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)


@pytest.mark.freeze_time(JETZT)
async def test_einrichtung_und_neue_beitraege(
    hass: HomeAssistant, eintrag: MockConfigEntry, aioclient_mock: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    feeds_bereitstellen(aioclient_mock, **ALT)
    ereignisse = async_capture_events(hass, EREIGNIS)
    assert await hass.config_entries.async_setup(eintrag.entry_id)
    await hass.async_block_till_done()
    assert eintrag.state is ConfigEntryState.LOADED

    # News und Artikel behalten die IDs des YAML-Pakets
    news = hass.states.get("sensor.computerbase_news")
    assert news.state == "2"
    assert [e["title"] for e in news.attributes["entries"]] == ["Erste Test-News zu Grafikkarten", "Zweite Test-News"]
    assert hass.states.get("sensor.computerbase_artikel").attributes["entries"][0]["art"] == "test"
    neuester = hass.states.get("sensor.computerbase_news_neuester_beitrag")
    assert neuester.state == "Erste Test-News zu Grafikkarten"
    assert neuester.attributes["entity_picture"] == "https://pics.computerbase.de/1/2/3/1001/bild.jpg"
    assert hass.states.get("sensor.computerbase_grafikkarten").state == "1"
    assert hass.states.get("number.computerbase_count").state == "10"
    assert hass.states.get("event.computerbase_news_neuer_beitrag").state == "unknown"
    assert ereignisse == []

    # Ein neuer Beitrag in News und Themen-Feed löst auf dem Bus nur einmal aus
    feeds_bereitstellen(aioclient_mock, **NEU)
    await _weiter(hass, freezer)
    assert len(ereignisse) == 1
    daten = ereignisse[0].data
    assert daten["titel"] == "Neue Test-News zu Grafikkarten"
    assert daten["feeds"] == ["news", "grafikkarten"]
    assert daten["art"] == "news"
    ereignis = hass.states.get("event.computerbase_grafikkarten_neuer_beitrag")
    assert ereignis.attributes["event_type"] == "news"
    assert ereignis.attributes["kategorie"] == "Grafikkarten"
    assert hass.states.get("sensor.computerbase_news").state == "3"

    await _weiter(hass, freezer)
    assert len(ereignisse) == 1


@pytest.mark.freeze_time(JETZT)
async def test_regler_bleibt(
    hass: HomeAssistant, eintrag: MockConfigEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    feeds_bereitstellen(aioclient_mock, **ALT)
    assert await hass.config_entries.async_setup(eintrag.entry_id)
    await hass.async_block_till_done()
    await hass.services.async_call(
        "number", "set_value", {"entity_id": "number.computerbase_count", "value": 25}, blocking=True
    )
    assert hass.states.get("number.computerbase_count").state == "25"
    await hass.config_entries.async_reload(eintrag.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("number.computerbase_count").state == "25"


async def test_erster_abruf_scheitert(
    hass: HomeAssistant, eintrag: MockConfigEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    for slug in ALT:
        aioclient_mock.get(feed_url(slug), status=500)
    await hass.config_entries.async_setup(eintrag.entry_id)
    assert eintrag.state is ConfigEntryState.SETUP_RETRY


@pytest.mark.freeze_time(JETZT)
async def test_ein_feed_faellt_aus(
    hass: HomeAssistant, eintrag: MockConfigEntry, aioclient_mock: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    feeds_bereitstellen(aioclient_mock, **ALT)
    assert await hass.config_entries.async_setup(eintrag.entry_id)
    await hass.async_block_till_done()
    aioclient_mock.clear_requests()
    aioclient_mock.get(feed_url("news"), status=503)
    aioclient_mock.get(feed_url("artikel"), text=fixture("artikel.xml"))
    aioclient_mock.get(feed_url("grafikkarten"), text=fixture("grafikkarten.xml"))
    await _weiter(hass, freezer)
    news = hass.states.get("sensor.computerbase_news")
    assert news.state == "2"  # letzter Stand bleibt stehen
    assert "letzter_fehler" in news.attributes


@pytest.mark.freeze_time(JETZT)
async def test_abgewaehlter_feed_verschwindet(
    hass: HomeAssistant, eintrag: MockConfigEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    feeds_bereitstellen(aioclient_mock, **ALT)
    assert await hass.config_entries.async_setup(eintrag.entry_id)
    await hass.async_block_till_done()
    hass.config_entries.async_update_entry(eintrag, options={**eintrag.options, "feeds": ["news", "artikel"]})
    await hass.config_entries.async_reload(eintrag.entry_id)
    await hass.async_block_till_done()
    namen = sorted(g.name for g in dr.async_entries_for_config_entry(dr.async_get(hass), eintrag.entry_id))
    assert namen == ["ComputerBase News", "ComputerBase Tests & Berichte"]
    assert hass.states.get("sensor.computerbase_grafikkarten") is None
