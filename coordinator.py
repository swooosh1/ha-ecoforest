"""The ecoforest coordinator."""

import logging
from typing import override

from .pyecoforest.api import EcoforestApi
from .pyecoforest.exceptions import EcoforestError
from .pyecoforest.models.device import Device

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import POLLING_INTERVAL

_LOGGER = logging.getLogger(__name__)

type EcoforestConfigEntry = ConfigEntry[EcoforestCoordinator]


class EcoforestCoordinator(DataUpdateCoordinator[Device]):
    """DataUpdateCoordinator to gather data from ecoforest device."""

    def __init__(
        self, hass: HomeAssistant, entry: EcoforestConfigEntry, api: EcoforestApi
    ) -> None:
        """Initialize DataUpdateCoordinator."""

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
        """Fetch all device and sensor data from api."""
        try:
            data = await self.api.get()
        except EcoforestError as err:
            if self.data is not None:
                # We have old data, so just log a debug message and return it silently
                _LOGGER.debug("Missed a poll from Ecoforest, using cached data. Error: %s", err)
                return self.data
            # Only fail and show 'unknown' if it's the very first connection attempt
            raise UpdateFailed(f"Error communicating with API: {err}") from err

        _LOGGER.debug("Ecoforest data: %s", data)
        return data
