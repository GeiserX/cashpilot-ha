"""Base entity for the CashPilot integration."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import TYPE_CHECKING

from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DATA_SERVICES, DOMAIN, MANUFACTURER
from .coordinator import CashPilotCoordinator

if TYPE_CHECKING:
    from homeassistant.helpers.entity import Entity


def async_add_service_entities(
    coordinator: CashPilotCoordinator,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
    create: Callable[[str, str], Iterable[Entity]],
    initial: Iterable[Entity] = (),
) -> None:
    """Add per-service entities now and for services that appear later.

    ``create(slug, name)`` builds the entities for one service. Each slug is
    added once; the listener that watches for new services is removed when
    the config entry unloads.
    """
    known_slugs: set[str] = set()

    def _new_service_entities() -> list[Entity]:
        entities: list[Entity] = []
        for svc in coordinator.data.get(DATA_SERVICES, []):
            slug = svc.get("slug", "")
            if not slug or slug in known_slugs:
                continue
            known_slugs.add(slug)
            entities.extend(create(slug, svc.get("name", slug)))
        return entities

    async_add_entities([*initial, *_new_service_entities()])

    def _handle_coordinator_update() -> None:
        if new_entities := _new_service_entities():
            async_add_entities(new_entities)

    entry.async_on_unload(coordinator.async_add_listener(_handle_coordinator_update))


class CashPilotEntity(CoordinatorEntity[CashPilotCoordinator]):
    """Base class for CashPilot entities."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: CashPilotCoordinator,
        entry_id: str,
    ) -> None:
        """Initialize the base entity."""
        super().__init__(coordinator)
        self._entry_id = entry_id

    @property
    def device_info(self) -> DeviceInfo:
        """Return device info for the main CashPilot device."""
        return DeviceInfo(
            identifiers={(DOMAIN, self._entry_id)},
            # Kept as "CashPilot" after the CashPilotClub rename on purpose: HA
            # builds entity ids from the device name (sensor.cashpilot_*), so a
            # new name would give new installs different ids than the docs.
            name="CashPilot",
            manufacturer=MANUFACTURER,
            entry_type=None,
        )


class CashPilotServiceEntity(CoordinatorEntity[CashPilotCoordinator]):
    """Base class for per-service CashPilot entities."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: CashPilotCoordinator,
        entry_id: str,
        slug: str,
        service_name: str,
    ) -> None:
        """Initialize the per-service entity."""
        super().__init__(coordinator)
        self._entry_id = entry_id
        self._slug = slug
        self._service_name = service_name

    @property
    def device_info(self) -> DeviceInfo:
        """Return device info for this service."""
        return DeviceInfo(
            identifiers={(DOMAIN, self._slug)},
            name=self._service_name,
            manufacturer=MANUFACTURER,
            model="Passive Income Service",
            via_device=(DOMAIN, self._entry_id),
        )
