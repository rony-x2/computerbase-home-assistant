"""Event-Entitäten: lösen bei jedem neuen Beitrag eines Feeds aus (Grundlage für Automationen)."""

from __future__ import annotations

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import EREIGNISTYPEN, FEEDS
from .coordinator import ComputerBaseConfigEntry, ComputerBaseKoordinator
from .entity import ComputerBaseEntitaet

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: ComputerBaseConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    koordinator = entry.runtime_data
    async_add_entities(NeuerBeitrag(koordinator, slug) for slug in koordinator.feeds)


class NeuerBeitrag(ComputerBaseEntitaet, EventEntity):
    """Löst je neuem Beitrag einmal aus; Art (news, test, bericht, download) und Beitrag stehen in den Attributen."""

    _attr_translation_key = "neuer_beitrag"
    _attr_event_types = EREIGNISTYPEN

    def __init__(self, koordinator: ComputerBaseKoordinator, slug: str) -> None:
        super().__init__(koordinator, slug, "neuer_beitrag", "event", "_neuer_beitrag")

    @property
    def available(self) -> bool:
        # Ein Event soll nicht „nicht verfügbar“ werden, nur weil ein Abruf ausfiel
        return self.stand is not None

    @callback
    def _handle_coordinator_update(self) -> None:
        stand = self.stand
        if stand is None or not stand.neu:
            self.async_write_ha_state()
            return
        for beitrag in stand.neu:
            daten = {"feed": self.slug, "feed_name": FEEDS[self.slug][0], **beitrag.als_ereignis()}
            self._trigger_event(beitrag.art, daten)
            self.async_write_ha_state()
