"""Async API client for Ecoforest local CGI endpoints."""

from __future__ import annotations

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
API_STATS_OP = "1020"
API_ALARMS_OP = "1079"
API_SET_STATE_OP = "1013"
API_SET_TEMP_OP = "1019"
API_SET_POWER_HYDRO_OP = "1097"
API_SET_POWER_AIR_OP = "1004"

REQUIRED_STATS_KEYS = ("Tn", "Th", "Ex")


def _normalize_base_url(host: str) -> str:
    """Normalize host/URL into a base URL without trailing slash."""
    cleaned = host.strip().rstrip("/")
    if not cleaned.startswith(("http://", "https://")):
        cleaned = f"http://{cleaned}"
    return cleaned


class EcoforestApi:
    """Ecoforest local CGI API client."""

    def __init__(
        self,
        host: str,
        auth: tuple[str, str] | httpx.BasicAuth | None = None,
        timeout: float = 10.0,
    ) -> None:
        """Initialize the Ecoforest API client."""
        self._base_url = _normalize_base_url(host)
        if isinstance(auth, tuple):
            self._auth: httpx.BasicAuth | None = httpx.BasicAuth(auth[0], auth[1])
        else:
            self._auth = auth
        self._timeout = timeout

    @staticmethod
    def _parse_response(text: str) -> dict[str, str]:
        """Parse key=value or key:value lines returned by Ecoforest CGI."""
        result: dict[str, str] = {}
        for line in text.strip().splitlines():
            line = line.strip()
            if not line or line in ("0", "0%"):
                continue
            if "=" in line:
                key, value = line.split("=", 1)
                result[key.replace(" ", "")] = value.strip()
            elif ":" in line:
                key, value = line.split(":", 1)
                result[key.replace(" ", "")] = value.strip()
        return result

    async def _request(self, data: dict[str, Any]) -> dict[str, str]:
        """Send a POST request to recepcion_datos_4.cgi and parse the response."""
        url = f"{self._base_url}/recepcion_datos_4.cgi"
        try:
            async with httpx.AsyncClient(
                auth=self._auth,
                timeout=self._timeout,
                verify=False,  # nosec B501
            ) as client:
                response = await client.post(url, data=data)
                if response.status_code in (401, 403):
                    raise EcoforestAuthenticationRequired(
                        f"Authentication failed ({response.status_code})"
                    )
                response.raise_for_status()
        except EcoforestAuthenticationRequired:
            raise
        except httpx.HTTPStatusError as err:
            if err.response.status_code in (401, 403):
                raise EcoforestAuthenticationRequired(
                    f"Authentication failed ({err.response.status_code})"
                ) from err
            raise EcoforestConnectionError(
                f"HTTP error communicating with device: {err}"
            ) from err
        except Exception as err:
            raise EcoforestConnectionError(
                f"Error communicating with device: {err}"
            ) from err

        return self._parse_response(response.text)

    async def get(self) -> Device:
        """Fetch status (1002), menu-2 stats (1020), and alarms (1079)."""
        status = await self._request({"idOperacion": API_STATUS_OP})
        stats = await self._request({"idOperacion": API_STATS_OP})
        if (
            not status
            or not stats
            or "estado" not in status
            or any(key not in stats for key in REQUIRED_STATS_KEYS)
        ):
            raise EcoforestConnectionError(
                "Incomplete or truncated telemetry payload received from Ecoforest controller"
            )
        alarms = await self._request({"idOperacion": API_ALARMS_OP})
        return Device.build({"status": status, "stats": stats, "alarms": alarms})

    async def turn_on(self) -> Device:
        """Turn the device on."""
        await self._request({"idOperacion": API_SET_STATE_OP, "on_off": "1"})
        return await self.get()

    async def turn_off(self) -> Device:
        """Turn the device off."""
        await self._request({"idOperacion": API_SET_STATE_OP, "on_off": "0"})
        return await self.get()

    async def set_power(self, power: int, *, is_air: bool = False) -> Device:
        """Set maximum/target power level."""
        if is_air:
            await self._request(
                {"idOperacion": API_SET_POWER_AIR_OP, "potencia": str(power)}
            )
        else:
            await self._request(
                {"idOperacion": API_SET_POWER_HYDRO_OP, "nivelmax_onoff": str(power)}
            )
        return await self.get()

    async def set_temperature(self, temperature: float) -> Device:
        """Set target temperature."""
        await self._request(
            {"idOperacion": API_SET_TEMP_OP, "temperatura": str(temperature)}
        )
        return await self.get()