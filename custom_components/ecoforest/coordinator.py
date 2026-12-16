"""DataUpdateCoordinator for the Ecoforest integration."""

from __future__ import annotations

from dataclasses import fields, replace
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

# Fields allowed to clear to None even during a transient grace window
_ALLOW_NONE_FIELDS: frozenset[str] = frozenset({"alarm", "alarm_code"})


def _merge_missing_from_cache(current: Device, previous: Device | None) -> Device:
    """Carry forward previous non-None field values if a poll returns None."""
    if previous is None:
        return current

    updates: dict[str, object] = {}
    for field_info in fields(Device):
        name = field_info.name
        if name in _ALLOW_NONE_FIELDS:
            continue
        new_val = getattr(current, name)
        old_val = getattr(previous, name)
        if new_val is None and old_val is not None:
            updates[name] = old_val

    return replace(current, **updates) if updates else current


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
        """Fetch latest data while preserving values on single failed or partial polls."""
        now = dt_util.utcnow()
        within_grace = (
            self.data is not None
            and self._last_success is not None
            and (now - self._last_success) <= STALE_DATA_GRACE_PERIOD
        )

        try:
            data = await self.api.get()
        except EcoforestError as err:
            if within_grace and self.data is not None:
                _LOGGER.debug(
                    "Transient poll error (age %s <= %s), holding cached data: %s",
                    now - self._last_success,
                    STALE_DATA_GRACE_PERIOD,
                    err,
                )
                return self.data
            raise UpdateFailed(f"Error communicating with Ecoforest device: {err}") from err

        if within_grace:
            data = _merge_missing_from_cache(data, self.data)

        self._last_success = now
        _LOGGER.debug("Ecoforest state updated: %s", data)
        return data