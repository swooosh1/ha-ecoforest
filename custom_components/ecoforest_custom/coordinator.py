"""DataUpdateCoordinator for the Ecoforest integration."""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN
from .pyecoforest import (
    EcoforestApi,
    EcoforestAuthenticationRequired,
    EcoforestConnectionError,
)
from .pyecoforest.models.device import Device

_LOGGER = logging.getLogger(__name__)

# Fields that may be preserved from the previous Device if a partial poll returns None.
# Alarm fields are intentionally excluded so an explicit "N" clear always clears the alarm.
_CACHEABLE_FIELDS: tuple[str, ...] = (
    "target_power",
    "target_temperature",
    "supply_temperature",
    "return_temperature",
    "controller_temperature",
    "flue_gas_temperature",
    "room_temperature",
    "system_water_pressure",
    "circulation_pump_speed",
    "convection_fan_speed",
    "exhaust_fan_speed",
    "intake_draft",
    "primary_air_depression",
    "auger_on_time",
    "auger_off_time",
    "max_power_level",
    "operating_state_code",
    "raw_status_code",
    "ignition_count",
    "total_runtime_hours",
    "igniter_state",
    "auxiliary_raw",
    "control_mode",
    "fuel_type",
)

type EcoforestConfigEntry = ConfigEntry[EcoforestCoordinator]


class EcoforestCoordinator(DataUpdateCoordinator[Device]):
    """Coordinator managing polling and resilient caching for Ecoforest."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: EcoforestConfigEntry,
        api: EcoforestApi,
        scan_interval: int = DEFAULT_SCAN_INTERVAL,
    ) -> None:
        """Initialize the Ecoforest coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )
        self.api = api

    def _merge_missing_from_cache(self, new_device: Device) -> Device:
        """Carry forward cached sensor readings if a partial response drops fields."""
        if self.data is None:
            return new_device

        updates = {}
        for field_name in _CACHEABLE_FIELDS:
            if getattr(new_device, field_name) is None:
                cached_val = getattr(self.data, field_name)
                if cached_val is not None:
                    updates[field_name] = cached_val

        if not updates:
            return new_device
        return replace(new_device, **updates)

    async def _async_update_data(self) -> Device:
        """Fetch latest data from the Ecoforest controller."""
        try:
            device = await self.api.get()
        except EcoforestAuthenticationRequired as err:
            raise ConfigEntryAuthFailed(
                f"Authentication failed for Ecoforest device: {err}"
            ) from err
        except EcoforestConnectionError as err:
            raise UpdateFailed(
                f"Error communicating with Ecoforest device: {err}"
            ) from err
        except Exception as err:
            raise UpdateFailed(
                f"Unexpected error fetching Ecoforest data: {err}"
            ) from err

        return self._merge_missing_from_cache(device)