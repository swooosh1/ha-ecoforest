"""Base entity for Ecoforest."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER
from .pyecoforest.models.device import Device

if TYPE_CHECKING:
    from .coordinator import EcoforestCoordinator


class EcoforestEntity(CoordinatorEntity["EcoforestCoordinator"]):
    """Base CoordinatorEntity for Ecoforest."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: EcoforestCoordinator,
        description: EntityDescription,
    ) -> None:
        """Initialize base entity."""
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.data.serial_number}_{description.key}"

        super().__init__(coordinator)

        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.data.serial_number)},
            name=f"{MANUFACTURER} ({coordinator.data.model})",
            model=coordinator.data.model,
            sw_version=coordinator.data.firmware,
            manufacturer=MANUFACTURER,
        )

    @property
    def data(self) -> Device:
        """Return the latest Device model."""
        assert self.coordinator.data is not None
        return self.coordinator.data