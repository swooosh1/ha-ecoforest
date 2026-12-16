"""API for Ecoforest."""

import logging
from typing import Any

import httpx

from .exceptions import (
    EcoforestAuthenticationRequired,
    EcoforestConnectionError,
)
from .models.device import Device

_LOGGER = logging.getLogger(__name__)

API_STATUS_OP = "1002"
API_INFO_OP = "1020"


class EcoforestApi:
    """Ecoforest API client."""

    def __init__(self, host: str, auth: tuple[str, str]) -> None:
        """Initialize API."""
        self._host = host.rstrip("/")
        self._auth = auth

    async def _request(self, data: dict[str, Any]) -> dict[str, str]:
        """Make a request to the device."""
        url = f"http://{self._host}/recepcion_datos_4.cgi"
        try:
            async with httpx.AsyncClient(auth=self._auth, timeout=10.0) as client:
                response = await client.post(url, data=data)
                if response.status_code == 401:
                    raise EcoforestAuthenticationRequired("Authentication failed")
                response.raise_for_status()
        except httpx.HTTPStatusError as err:
            if err.response.status_code == 401:
                raise EcoforestAuthenticationRequired("Authentication failed") from err
            raise EcoforestConnectionError(f"Error communicating with device: {err}") from err
        except Exception as err:
            raise EcoforestConnectionError(f"Error communicating with device: {err}") from err

        result: dict[str, str] = {}
        text = response.text.strip()
        for line in text.splitlines():
            if "=" in line:
                key, value = line.split("=", 1)
                result[key.strip()] = value.strip()
            elif ":" in line:
                key, value = line.split(":", 1)
                result[key.strip()] = value.strip()
        return result

    async def get(self) -> Device:
        """Get device data."""
        status = await self._request(data={"idOperacion": API_STATUS_OP})
        information = await self._request(data={"idOperacion": API_INFO_OP})

        return Device.build({"status": status, "information": information})

    async def turn_on(self) -> Device:
        """Turn device on."""
        await self._request(data={"idOperacion": "1013", "on_off": "1"})
        return await self.get()

    async def turn_off(self) -> Device:
        """Turn device off."""
        await self._request(data={"idOperacion": "1013", "on_off": "0"})
        return await self.get()

    async def set_power(self, power: int) -> Device:
        """Set power level."""
        await self._request(data={"idOperacion": "1097", "nivelmax_onoff": str(power)})
        return await self.get()