"""DataUpdateCoordinator for the Ecoforest integration."""

from __future__ import annotations

from datetime import datetime
import logging
from typing import override

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import POLLING_INTERVAL, STALE_DATA_GRACE_PERIOD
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
        self._last_success: datetime | None = None

    @override
    async def _async_update_data(self) -> Device:
        """Fetch latest data from the Ecoforest controller, holding cached values during brief dropouts."""
        now = dt_util.utcnow()
        try:
            data = await self.api.get()
        except EcoforestError as err:
            if (
                self.data is not None
                and self._last_success is not None
                and (now - self._last_success) <= STALE_DATA_GRACE_PERIOD
            ):
                _LOGGER.debug(
                    "Transient poll error from Ecoforest (age %s <= %s), holding cached data: %s",
                    now - self._last_success,
                    STALE_DATA_GRACE_PERIOD,
                    err,
                )
                return self.data
            raise UpdateFailed(f"Error communicating with Ecoforest device: {err}") from err

        self._last_success = now
        _LOGGER.debug("Ecoforest state updated: %s", data)
        return data