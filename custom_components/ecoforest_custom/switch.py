"""Support for Ecoforest switches."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any, override

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import EcoforestConfigEntry
from .entity import EcoforestEntity
from .pyecoforest import EcoforestApi
from .pyecoforest.models.device import Device


@dataclass(frozen=True, kw_only=True)
class EcoforestSwitchEntityDescription(SwitchEntityDescription):
    """Describes an Ecoforest switch entity."""

    value_fn: Callable[[Device], bool]
    turn_on_fn: Callable[[EcoforestApi], Awaitable[Device]]
    turn_off_fn: Callable[[EcoforestApi], Awaitable[Device]]


SWITCH_ENTITIES: tuple[EcoforestSwitchEntityDescription, ...] = (
    EcoforestSwitchEntityDescription(
        key="power_switch",
        translation_key="power_switch",
        value_fn=lambda data: data.on,
        turn_on_fn=lambda api: api.turn_on(),
        turn_off_fn=lambda api: api.turn_off(),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EcoforestConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Ecoforest switch platform."""
    coordinator = entry.runtime_data
    async_add_entities(
        EcoforestSwitchEntity(coordinator, description)
        for description in SWITCH_ENTITIES
    )


class EcoforestSwitchEntity(EcoforestEntity, SwitchEntity):
    """Representation of an Ecoforest power switch."""

    entity_description: EcoforestSwitchEntityDescription

    @property
    @override
    def is_on(self) -> bool:
        """Return True if the device is on."""
        return self.entity_description.value_fn(self.data)

    @override
    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the device on."""
        await self.entity_description.turn_on_fn(self.coordinator.api)
        await self.coordinator.async_request_refresh()

    @override
    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the device off."""
        await self.entity_description.turn_off_fn(self.coordinator.api)
        await self.coordinator.async_request_refresh()
