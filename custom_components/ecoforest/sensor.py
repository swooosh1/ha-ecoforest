"""Sensor platform for the Ecoforest integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, override

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import EcoforestConfigEntry
from .entity import EcoforestEntity
from .pyecoforest.models.device import Device, State


@dataclass(frozen=True, kw_only=True)
class EcoforestSensorEntityDescription(SensorEntityDescription):
    """Describes an Ecoforest sensor entity."""

    value_fn: Callable[[Device], Any]
    attr_fn: Callable[[Device], dict[str, Any] | None] | None = None
    supported_fn: Callable[[Device], bool] = lambda _: True


SENSOR_ENTITIES: tuple[EcoforestSensorEntityDescription, ...] = (
    EcoforestSensorEntityDescription(
        key="operating_state",
        translation_key="operating_state",
        device_class=SensorDeviceClass.ENUM,
        options=[state.value for state in State],
        value_fn=lambda data: data.state.value,
        attr_fn=lambda data: {
            "raw_status_code": data.raw_status_code,
            "operating_state_code": data.operating_state_code,
        },
    ),
    EcoforestSensorEntityDescription(
        key="active_alarm",
        translation_key="active_alarm",
        value_fn=lambda data: data.alarm_code or "None",
        attr_fn=lambda data: {
            "raw_alarm": data.raw_alarm,
            "description": data.alarm_description,
            "category": data.alarm.value if data.alarm else None,
        },
    ),
    EcoforestSensorEntityDescription(
        key="raw_status_code",
        translation_key="raw_status_code",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.raw_status_code,
    ),
    EcoforestSensorEntityDescription(
        key="alarm_description",
        translation_key="alarm_description",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.alarm_description or "None",
    ),
    EcoforestSensorEntityDescription(
        key="max_power_level",
        translation_key="max_power_level",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.max_power_level,
    ),
    EcoforestSensorEntityDescription(
        key="supply_temperature",
        translation_key="supply_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.supply_temperature,
    ),
    EcoforestSensorEntityDescription(
        key="return_temperature",
        translation_key="return_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.return_temperature,
        supported_fn=lambda data: not data.is_air,
    ),
    EcoforestSensorEntityDescription(
        key="flue_gas_temperature",
        translation_key="flue_gas_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.flue_gas_temperature,
    ),
    EcoforestSensorEntityDescription(
        key="controller_temperature",
        translation_key="controller_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.controller_temperature,
    ),
    EcoforestSensorEntityDescription(
        key="room_temperature",
        translation_key="room_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.room_temperature,
    ),
    EcoforestSensorEntityDescription(
        key="system_water_pressure",
        translation_key="system_water_pressure",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.BAR,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.system_water_pressure,
        supported_fn=lambda data: not data.is_air,
    ),
    EcoforestSensorEntityDescription(
        key="circulation_pump_speed",
        translation_key="circulation_pump_speed",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.circulation_pump_speed,
        supported_fn=lambda data: not data.is_air,
    ),
    EcoforestSensorEntityDescription(
        key="convection_fan_speed",
        translation_key="convection_fan_speed",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.convection_fan_speed,
        supported_fn=lambda data: data.is_air,
    ),
    EcoforestSensorEntityDescription(
        key="exhaust_fan_speed",
        translation_key="exhaust_fan_speed",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.exhaust_fan_speed,
    ),
    EcoforestSensorEntityDescription(
        key="intake_draft",
        translation_key="intake_draft",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.PA,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.intake_draft,
    ),
    EcoforestSensorEntityDescription(
        key="primary_air_depression",
        translation_key="primary_air_depression",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.PA,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.primary_air_depression,
    ),
    EcoforestSensorEntityDescription(
        key="auger_on_time",
        translation_key="auger_on_time",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.auger_on_time,
    ),
    EcoforestSensorEntityDescription(
        key="auger_off_time",
        translation_key="auger_off_time",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.auger_off_time,
    ),
    EcoforestSensorEntityDescription(
        key="ignition_count",
        translation_key="ignition_count",
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.ignition_count,
    ),
    EcoforestSensorEntityDescription(
        key="total_runtime",
        translation_key="total_runtime",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.HOURS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.total_runtime_hours,
    ),
    EcoforestSensorEntityDescription(
        key="igniter_state",
        translation_key="igniter_state",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.igniter_state,
    ),
    EcoforestSensorEntityDescription(
        key="control_mode",
        translation_key="control_mode",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.control_mode,
    ),
    EcoforestSensorEntityDescription(
        key="fuel_type",
        translation_key="fuel_type",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.fuel_type,
    ),
    EcoforestSensorEntityDescription(
        key="auxiliary_raw",
        translation_key="auxiliary_raw",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda data: data.auxiliary_raw,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EcoforestConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Ecoforest sensor platform."""
    coordinator = entry.runtime_data
    async_add_entities(
        EcoforestSensorEntity(coordinator, description)
        for description in SENSOR_ENTITIES
        if description.supported_fn(coordinator.data)
    )


class EcoforestSensorEntity(EcoforestEntity, SensorEntity):
    """Representation of an Ecoforest sensor."""

    entity_description: EcoforestSensorEntityDescription

    @property
    @override
    def native_value(self) -> Any:
        """Return the sensor value."""
        return self.entity_description.value_fn(self.data)

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return optional extra state attributes."""
        if not self.entity_description.attr_fn:
            return None
        return self.entity_description.attr_fn(self.data)