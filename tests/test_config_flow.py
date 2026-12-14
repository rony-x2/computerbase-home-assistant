"""Einrichtung über die Oberfläche."""

from __future__ import annotations

from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.computerbase.const import DOMAIN, feed_url
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from .conftest import fixture


async def test_einrichten(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    for slug in ("news", "artikel", "smart-home"):
        aioclient_mock.get(feed_url(slug), text=fixture("news.xml"))
    ergebnis = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert ergebnis["type"] is FlowResultType.FORM
    ergebnis = await hass.config_entries.flow.async_configure(ergebnis["flow_id"], {"feeds": [], "intervall": 10})
    assert ergebnis["errors"] == {"feeds": "kein_feed"}
    ergebnis = await hass.config_entries.flow.async_configure(
        ergebnis["flow_id"], {"feeds": ["smart-home", "news"], "intervall": 15.0}
    )
    assert ergebnis["type"] is FlowResultType.CREATE_ENTRY
    assert ergebnis["options"] == {"feeds": ["news", "smart-home"], "intervall": 15}
    await hass.async_block_till_done()


async def test_nicht_erreichbar(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.get(feed_url("news"), status=502)
    ergebnis = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    ergebnis = await hass.config_entries.flow.async_configure(ergebnis["flow_id"], {"feeds": ["news"], "intervall": 10})
    assert ergebnis["errors"] == {"base": "nicht_erreichbar"}


async def test_nur_einmal(hass: HomeAssistant) -> None:
    MockConfigEntry(domain=DOMAIN, options={"feeds": ["news"]}).add_to_hass(hass)
    ergebnis = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert ergebnis["type"] is FlowResultType.ABORT
