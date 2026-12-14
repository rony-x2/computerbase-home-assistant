"""Sensoren je Feed: Zahl der Beiträge (mit allen Beiträgen im Attribut ``entries``) und neuester Beitrag."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import FEEDS
from .coordinator import ComputerBaseConfigEntry, ComputerBaseKoordinator
from .entity import ComputerBaseEntitaet
from .feed import Beitrag

PARALLEL_UPDATES = 0
MAX_ZUSTAND = 255


async def async_setup_entry(
    hass: HomeAssistant, entry: ComputerBaseConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    koordinator = entry.runtime_data
    entitaeten: list[SensorEntity] = []
    for slug in koordinator.feeds:
        entitaeten.append(Beitraege(koordinator, slug))
        entitaeten.append(NeuesterBeitrag(koordinator, slug))
    async_add_entities(entitaeten)


class Beitraege(ComputerBaseEntitaet, SensorEntity):
    """Zahl der Beiträge; die Beiträge selbst im Attribut ``entries`` (wie beim früheren feedparser-Sensor)."""

    _attr_translation_key = "beitraege"
    _attr_icon = "mdi:newspaper-variant-multiple-outline"
    # Die Liste ändert sich mit jedem Beitrag und würde die Datenbank nur füllen
    _unrecorded_attributes = frozenset({"entries"})

    def __init__(self, koordinator: ComputerBaseKoordinator, slug: str) -> None:
        super().__init__(koordinator, slug, "beitraege", "sensor", "")

    @property
    def native_value(self) -> int | None:
        stand = self.stand
        return len(stand.beitraege) if stand else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        stand = self.stand
        attribute: dict[str, Any] = {
            "feed": self.slug,
            "feed_name": FEEDS[self.slug][0],
            "entries": [b.als_eintrag() for b in stand.beitraege] if stand else [],
        }
        if stand and stand.fehler:
            attribute["letzter_fehler"] = stand.fehler
        return attribute


class NeuesterBeitrag(ComputerBaseEntitaet, SensorEntity):
    """Titel des neuesten Beitrags, etwa für Widgets und Uhren."""

    _attr_translation_key = "neuester_beitrag"
    _attr_icon = "mdi:newspaper-variant-outline"
    _unrecorded_attributes = frozenset({"zusammenfassung", "bild"})

    def __init__(self, koordinator: ComputerBaseKoordinator, slug: str) -> None:
        super().__init__(koordinator, slug, "neuester_beitrag", "sensor", "_neuester_beitrag")

    def _neuester(self) -> Beitrag | None:
        stand = self.stand
        return stand.beitraege[0] if stand and stand.beitraege else None

    @property
    def native_value(self) -> str | None:
        beitrag = self._neuester()
        if beitrag is None:
            return None
        return beitrag.titel if len(beitrag.titel) <= MAX_ZUSTAND else beitrag.titel[: MAX_ZUSTAND - 1] + "…"

    @property
    def entity_picture(self) -> str | None:
        beitrag = self._neuester()
        return beitrag.bild if beitrag else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        beitrag = self._neuester()
        attribute: dict[str, Any] = {"feed": self.slug, "feed_name": FEEDS[self.slug][0]}
        if beitrag:
            daten = beitrag.als_ereignis()
            daten.pop("titel")
            attribute.update(daten)
        return attribute
