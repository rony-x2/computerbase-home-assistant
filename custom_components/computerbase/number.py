"""Regler für die Zahl der Beiträge in der Karte (ersetzt input_number.computerbase_count des YAML-Pakets)."""

from __future__ import annotations

from homeassistant.components.number import NumberMode, RestoreNumber
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import ANZAHL_MAX, ANZAHL_MIN, ANZAHL_STANDARD, DOMAIN
from .coordinator import ComputerBaseConfigEntry
from .entity import geraet

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: ComputerBaseConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    koordinator = entry.runtime_data
    async_add_entities([Anzahl(entry.entry_id, geraet(entry.entry_id, koordinator.feeds[0]))])


class Anzahl(RestoreNumber):
    """Wie viele Beiträge die Karte zeigt; der Wert bleibt über Neustarts erhalten."""

    _attr_has_entity_name = True
    _attr_translation_key = "anzahl"
    _attr_icon = "mdi:counter"
    _attr_mode = NumberMode.SLIDER
    _attr_native_min_value = ANZAHL_MIN
    _attr_native_max_value = ANZAHL_MAX
    _attr_native_step = 1

    def __init__(self, eintrag_id: str, geraet_info: DeviceInfo) -> None:
        self._attr_unique_id = f"{eintrag_id}_anzahl"
        self.entity_id = f"number.{DOMAIN}_count"
        self._attr_device_info = geraet_info
        self._attr_native_value = ANZAHL_STANDARD

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (letzter := await self.async_get_last_number_data()) and letzter.native_value is not None:
            self._attr_native_value = letzter.native_value

    async def async_set_native_value(self, value: float) -> None:
        self._attr_native_value = int(value)
        self.async_write_ha_state()
