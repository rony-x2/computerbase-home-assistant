"""Gemeinsame Grundlage der Entitäten: ein Gerät je Feed."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import BASIS_URL, DOMAIN, FEEDS, NAME, THEMEN, objekt_id
from .coordinator import ComputerBaseKoordinator, FeedStand


def geraet(eintrag_id: str, slug: str) -> DeviceInfo:
    return DeviceInfo(
        identifiers={(DOMAIN, f"{eintrag_id}_{slug}")},
        name=f"{NAME} {FEEDS[slug][0]}",
        manufacturer="ComputerBase GmbH",
        model="Themen-Feed" if slug in THEMEN else "Feed",
        entry_type=DeviceEntryType.SERVICE,
        configuration_url=BASIS_URL + (f"/news/{slug}/" if slug in THEMEN else "/feeds/"),
    )


class ComputerBaseEntitaet(CoordinatorEntity[ComputerBaseKoordinator]):
    """Entität eines Feeds."""

    _attr_has_entity_name = True
    _attr_attribution = "Daten von computerbase.de"

    def __init__(
        self, koordinator: ComputerBaseKoordinator, slug: str, schluessel: str, plattform: str, endung: str
    ) -> None:
        super().__init__(koordinator)
        self.slug = slug
        eintrag = koordinator.config_entry.entry_id
        self._attr_unique_id = f"{eintrag}_{slug}_{schluessel}"
        # Feste Entitäts-IDs; News und Artikel behalten die IDs des früheren YAML-Pakets
        self.entity_id = f"{plattform}.{objekt_id(slug)}{endung}"
        self._attr_device_info = geraet(eintrag, slug)

    @property
    def stand(self) -> FeedStand | None:
        return (self.coordinator.data or {}).get(self.slug)

    @property
    def available(self) -> bool:
        stand = self.stand
        return super().available and stand is not None and bool(stand.beitraege or stand.abgerufen)
