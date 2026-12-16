"""Support for Ecoforest sensors across Air and Hydro/VAP models."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import override

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from .coordinator import EcoforestConfigEntry
from .entity import EcoforestEntity
from .pyecoforest.models.device import Alarm, Device, State

STATUS_OPTIONS = [s.value for s in State]
ALARM_OPTIONS = [a.value for a in Alarm] + ["none"]


@dataclass(frozen=True, kw_only=True)
class EcoforestSensorEntityDescription(SensorEntityDescription):
    """Describes an Ecoforest sensor entity."""

    value_fn: Callable[[Device], StateType]
    supported_fn: Callable[[Device], bool] = lambda _: True


SENSOR_TYPES: tuple[EcoforestSensorEntityDescription, ...] = (
    # Operating state & alarms
    EcoforestSensorEntityDescription(
        key="operating_state",
        translation_key="operating_state",
        device_class=SensorDeviceClass.ENUM,
        options=STATUS_OPTIONS,
        value_fn=lambda data: data.state.value,
    ),
    EcoforestSensorEntityDescription(
        key="active_alarm",
        translation_key="active_alarm",
        device_class=SensorDeviceClass.ENUM,
        options=ALARM_OPTIONS,
        value_fn=lambda data: data.alarm.value if data.alarm else "none",
    ),
    EcoforestSensorEntityDescription(
        key="raw_status_code",
        translation_key="raw_status_code",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.raw_status_code,
    ),
    EcoforestSensorEntityDescription(
        key="max_power_level",
        translation_key="max_power_level",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.max_power_level,
    ),
    # Temperatures
    EcoforestSensorEntityDescription(
        key="supply_temperature",
        translation_key="supply_temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        supported_fn=lambda data: not data.is_air,
        value_fn=lambda data: data.supply_temperature,
    ),
    EcoforestSensorEntityDescription(
        key="return_temperature",
        translation_key="return_temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        supported_fn=lambda data: not data.is_air,
        value_fn=lambda data: data.return_temperature,
    ),
    EcoforestSensorEntityDescription(
        key="flue_gas_temperature",
        translation_key="flue_gas_temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.flue_gas_temperature,
    ),
    EcoforestSensorEntityDescription(
        key="controller_temperature",
        translation_key="controller_temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.controller_temperature,
    ),
    EcoforestSensorEntityDescription(
        key="room_temperature",
        translation_key="room_temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.room_temperature,
    ),
    # Hydronics & airflow
    EcoforestSensorEntityDescription(
        key="system_water_pressure",
        translation_key="system_water_pressure",
        native_unit_of_measurement=UnitOfPressure.BAR,
        device_class=SensorDeviceClass.PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        supported_fn=lambda data: not data.is_air,
        value_fn=lambda data: data.system_water_pressure,
    ),
    EcoforestSensorEntityDescription(
        key="circulation_pump_speed",
        translation_key="circulation_pump_speed",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        supported_fn=lambda data: not data.is_air,
        value_fn=lambda data: data.circulation_pump_speed,
    ),
    EcoforestSensorEntityDescription(
        key="convection_fan_speed",
        translation_key="convection_fan_speed",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        supported_fn=lambda data: not data.is_hydro,
        value_fn=lambda data: data.convection_fan_speed,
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
        native_unit_of_measurement=UnitOfPressure.PA,
        device_class=SensorDeviceClass.ATMOSPHERIC_PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.intake_draft,
    ),
    EcoforestSensorEntityDescription(
        key="primary_air_depression",
        translation_key="primary_air_depression",
        native_unit_of_measurement=UnitOfPressure.PA,
        device_class=SensorDeviceClass.ATMOSPHERIC_PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.primary_air_depression,
    ),
    # Pellet auger & counters
    EcoforestSensorEntityDescription(
        key="auger_on_time",
        translation_key="auger_on_time",
        native_unit_of_measurement=UnitOfTime.SECONDS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.auger_on_time,
    ),
    EcoforestSensorEntityDescription(
        key="auger_off_time",
        translation_key="auger_off_time",
        native_unit_of_measurement=UnitOfTime.SECONDS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.auger_off_time,
    ),
    EcoforestSensorEntityDescription(
        key="ignition_count",
        translation_key="ignition_count",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda data: data.ignition_count,
    ),
    EcoforestSensorEntityDescription(
        key="total_runtime",
        translation_key="total_runtime",
        native_unit_of_measurement=UnitOfTime.HOURS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda data: data.total_runtime_hours,
    ),
    EcoforestSensorEntityDescription(
        key="igniter_state",
        translation_key="igniter_state",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.igniter_state,
    ),
    EcoforestSensorEntityDescription(
        key="control_mode",
        translation_key="control_mode",
        value_fn=lambda data: data.control_mode,
    ),
    EcoforestSensorEntityDescription(
        key="fuel_type",
        translation_key="fuel_type",
        value_fn=lambda data: data.fuel_type,
    ),
    EcoforestSensorEntityDescription(
        key="auxiliary_raw",
        translation_key="auxiliary_raw",
        state_class=SensorStateClass.MEASUREMENT,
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
    device = coordinator.data
    async_add_entities(
        EcoforestSensor(coordinator, description)
        for description in SENSOR_TYPES
        if description.supported_fn(device)
    )


class EcoforestSensor(EcoforestEntity, SensorEntity):
    """Representation of an Ecoforest sensor."""

    entity_description: EcoforestSensorEntityDescription

    @property
    @override
    def native_value(self) -> StateType:
        """Return the sensor value."""
        return self.entity_description.value_fn(self.data)