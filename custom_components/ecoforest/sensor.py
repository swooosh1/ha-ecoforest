"""Sensor platform for the Ecoforest integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import EcoforestCoordinator


@dataclass(frozen=True, kw_only=True)
class EcoforestSensorEntityDescription(SensorEntityDescription):
    """Describes an Ecoforest sensor entity."""

    value_fn: Callable[[dict[str, Any]], Any]
    attr_fn: Callable[[dict[str, Any]], dict[str, Any] | None] | None = None


SENSOR_DESCRIPTIONS: tuple[EcoforestSensorEntityDescription, ...] = (
    EcoforestSensorEntityDescription(
        key="alarm",
        translation_key="alarm",
        icon="mdi:alert-circle",
        value_fn=lambda data: data.get("alarm_code"),
        attr_fn=lambda data: {
            "raw_alarm": data.get("raw_alarm"),
            "description": data.get("alarm_description"),
        },
    ),
    EcoforestSensorEntityDescription(
        key="state",
        translation_key="state",
        icon="mdi:fire",
        value_fn=lambda data: data.get("state"),
        attr_fn=lambda data: {
            "raw_status_code": data.get("status_code"),
        },
    ),
    EcoforestSensorEntityDescription(
        key="raw_status_code",
        translation_key="raw_status_code",
        icon="mdi:numeric",
        value_fn=lambda data: data.get("status_code"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Ecoforest sensor entities from a config entry."""
    coordinator: EcoforestCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        EcoforestSensor(coordinator, entry, description)
        for description in SENSOR_DESCRIPTIONS
    )


class EcoforestSensor(CoordinatorEntity[EcoforestCoordinator], SensorEntity):
    """Representation of an Ecoforest sensor."""

    entity_description: EcoforestSensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: EcoforestCoordinator,
        entry: ConfigEntry,
        description: EcoforestSensorEntityDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"

    @property
    def native_value(self) -> Any:
        """Return the sensor value."""
        if not self.coordinator.data:
            return None
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return optional extra state attributes."""
        if not self.coordinator.data or not self.entity_description.attr_fn:
            return None
        return self.entity_description.attr_fn(self.coordinator.data)