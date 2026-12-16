"""DataUpdateCoordinator for the Ecoforest integration."""

from __future__ import annotations

import logging
from typing import override

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import POLLING_INTERVAL
from .pyecoforest import EcoforestApi, EcoforestError
from .pyecoforest.models.device import Device

_LOGGER = logging.getLogger(__name__)

type EcoforestConfigEntry = ConfigEntry[EcoforestCoordinator]


class EcoforestCoordinator(DataUpdateCoordinator[Device]):
    """Coordinator to poll status, menu-2 telemetry, and alarms from Ecoforest."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: EcoforestConfigEntry,
        api: EcoforestApi,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name="ecoforest",
            update_interval=POLLING_INTERVAL,
        )
        self.api = api

    @override
    async def _async_update_data(self) -> Device:
        """Fetch latest data from the Ecoforest controller."""
        try:
            data = await self.api.get()
        except EcoforestError as err:
            if self.data is not None:
                _LOGGER.debug(
                    "Transient poll error from Ecoforest, keeping cached data: %s",
                    err,
                )
                return self.data
            raise UpdateFailed(f"Error communicating with Ecoforest device: {err}") from err

        _LOGGER.debug("Ecoforest state updated: %s", data)
        return data
