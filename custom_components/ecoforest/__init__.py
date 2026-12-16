"""The Ecoforest integration."""

from __future__ import annotations

import logging

from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryError, ConfigEntryNotReady

from .const import DOMAIN
from .coordinator import EcoforestConfigEntry, EcoforestCoordinator
from .pyecoforest import (
    EcoforestApi,
    EcoforestAuthenticationRequired,
    EcoforestConnectionError,
)

PLATFORMS: list[Platform] = [Platform.NUMBER, Platform.SENSOR, Platform.SWITCH]

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: EcoforestConfigEntry) -> bool:
    """Set up Ecoforest from a config entry."""
    host = entry.data[CONF_HOST]
    auth = (entry.data.get(CONF_USERNAME, ""), entry.data.get(CONF_PASSWORD, ""))
    api = EcoforestApi(host, auth)

    try:
        device = await api.get()
        _LOGGER.debug("Connected to Ecoforest device: %s", device)
    except EcoforestAuthenticationRequired as err:
        raise ConfigEntryError(
            translation_domain=DOMAIN,
            translation_key="authentication_failed",
            translation_placeholders={"host": host},
        ) from err
    except EcoforestConnectionError as err:
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN,
            translation_key="cannot_connect",
            translation_placeholders={"host": host},
        ) from err

    coordinator = EcoforestCoordinator(hass, entry, api)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: EcoforestConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
