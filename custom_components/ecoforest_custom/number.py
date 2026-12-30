"""Support for Ecoforest number entities."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import override

from homeassistant.components.number import NumberEntity, NumberEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import EcoforestConfigEntry
from .entity import EcoforestEntity
from .pyecoforest.models.device import Device, DeviceType


@dataclass(frozen=True, kw_only=True)
class EcoforestNumberEntityDescription(NumberEntityDescription):
    """Describes an Ecoforest number entity."""

    value_fn: Callable[[Device], float | None]


NUMBER_ENTITIES: tuple[EcoforestNumberEntityDescription, ...] = (
    EcoforestNumberEntityDescription(
        key="max_power_level_setpoint",
        translation_key="max_power_level_setpoint",
        native_min_value=1,
        native_max_value=9,
        native_step=1,
        value_fn=lambda data: data.target_power,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EcoforestConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Ecoforest number platform."""
    coordinator = entry.runtime_data
    if coordinator.data.device_type == DeviceType.UNKNOWN:
        return

    async_add_entities(
        EcoforestNumberEntity(coordinator, description)
        for description in NUMBER_ENTITIES
    )


class EcoforestNumberEntity(EcoforestEntity, NumberEntity):
    """Representation of an Ecoforest power ceiling number control."""

    entity_description: EcoforestNumberEntityDescription

    @property
    @override
    def native_value(self) -> float | None:
        """Return the current target power level."""
        return self.entity_description.value_fn(self.data)

    @override
    async def async_set_native_value(self, value: float) -> None:
        """Set the power level on the device."""
        if self.data.device_type == DeviceType.UNKNOWN:
            raise HomeAssistantError(
                "Cannot set power level for an unknown Ecoforest device model"
            )
        await self.coordinator.api.set_power(
            int(value), is_air=self.data.is_air
        )
        await self.coordinator.async_request_refresh()