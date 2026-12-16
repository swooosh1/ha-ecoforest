"""DataUpdateCoordinator for the Ecoforest integration."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    get_alarm_description,
    normalize_alarm_code,
    resolve_boiler_state,
)

_LOGGER = logging.getLogger(__name__)

type EcoforestConfigEntry = ConfigEntry[EcoforestCoordinator]


class EcoforestCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator managing polling and resilient caching for Ecoforest."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: EcoforestConfigEntry,
        api: Any,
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
        self.entry = entry
        self.api = api
        self._cache: dict[str, Any] = {}

    def _merge_missing_from_cache(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Fill missing/None fields from cache while respecting explicit clear values."""
        merged = dict(payload)

        # Carry forward non-None cached values when current poll field is None
        for key, cached_value in self._cache.items():
            if merged.get(key) is None and cached_value is not None:
                merged[key] = cached_value

        # Normalize alarm verbatim as AXXX (or None when controller sends 'N'/clear)
        raw_alarm = merged.get("alarm")
        alarm_code = normalize_alarm_code(raw_alarm)
        merged["raw_alarm"] = raw_alarm
        merged["alarm_code"] = alarm_code
        merged["alarm_description"] = get_alarm_description(alarm_code)

        # Preserve raw status code untouched, and compute resolved boiler state
        raw_status = merged.get("status_code")
        if raw_status is None and "estado" in merged:
            raw_status = merged["estado"]
            merged["status_code"] = raw_status

        merged["state"] = resolve_boiler_state(raw_status, alarm_code)

        self._cache = dict(merged)
        return merged

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch latest data from the Ecoforest controller."""
        try:
            if hasattr(self.api, "async_get_data"):
                raw_data = await self.api.async_get_data()
            else:
                raw_data = await self.api.get()
        except Exception as err:
            raise UpdateFailed(f"Error communicating with Ecoforest device: {err}") from err

        if isinstance(raw_data, dict):
            payload = raw_data
        elif hasattr(raw_data, "__dict__"):
            payload = dict(vars(raw_data))
        else:
            raise UpdateFailed("Invalid response payload from Ecoforest device")

        return self._merge_missing_from_cache(payload)