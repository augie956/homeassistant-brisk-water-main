"""Async API client for the BriskWorld / BriskWater cloud service."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

from .const import (
    API_BASE_URL,
    API_GET_STATE_PATH,
    API_SET_VALVE_PATH,
    API_TIMEOUT_SECONDS,
    DEFAULT_DEVICE_MODEL,
    USER_AGENT,
)


class BriskWaterApiError(Exception):
    """Base exception for Brisk Water API errors."""


class BriskWaterConnectionError(BriskWaterApiError):
    """Raised when the BriskWorld API cannot be reached."""


class BriskWaterResponseError(BriskWaterApiError):
    """Raised when the BriskWorld API returns an unexpected or error response."""


class BriskWaterApiClient:
    """Client for communicating with the BriskWorld API."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        mac_address: str,
        device_model: str = DEFAULT_DEVICE_MODEL,
        base_url: str = API_BASE_URL,
    ) -> None:
        """Initialize the API client."""
        self._session = session
        self.mac_address = mac_address.strip()
        self.device_model = device_model.strip() or DEFAULT_DEVICE_MODEL
        self._base_url = base_url.rstrip("/")

    @property
    def _headers(self) -> dict[str, str]:
        """Return headers matching the BriskWater mobile app."""
        return {
            "Accept-Language": "en-US;q=1",
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": USER_AGENT,
        }

    async def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Execute a POST request against the BriskWorld API."""
        url = f"{self._base_url}{path}"
        timeout = aiohttp.ClientTimeout(total=API_TIMEOUT_SECONDS)

        try:
            async with self._session.post(
                url,
                headers=self._headers,
                data=payload,
                timeout=timeout,
            ) as response:
                if response.status >= 400:
                    text = await response.text()
                    raise BriskWaterResponseError(
                        f"HTTP {response.status} from {path}: {text[:200]}"
                    )
                result = await response.json(content_type=None)
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise BriskWaterConnectionError(
                f"Error communicating with BriskWorld API ({path}): {err}"
            ) from err
        except ValueError as err:
            raise BriskWaterResponseError(
                f"Invalid JSON returned by BriskWorld API ({path}): {err}"
            ) from err

        if not isinstance(result, dict):
            raise BriskWaterResponseError(
                f"Unexpected response type from {path}: {type(result).__name__}"
            )

        if str(result.get("resCode")) != "0":
            raise BriskWaterResponseError(
                f"BriskWorld API error ({result.get('resCode')}): "
                f"{result.get('resMsg', 'unknown error')}"
            )

        return result

    async def get_state(self) -> dict[str, Any]:
        """Fetch current device telemetry and valve state."""
        result = await self._post(
            API_GET_STATE_PATH,
            {
                "device": self.mac_address,
                "deviceModel": self.device_model,
            },
        )
        data = result.get("data")
        if not isinstance(data, dict):
            raise BriskWaterResponseError("Missing 'data' object in getState response")
        return data

    async def set_valve(self, is_open: bool) -> dict[str, Any]:
        """Send an open/close command to the water valve."""
        # Note: Only /devSta/getState/app has been verified against live traffic;
        # if your firmware uses a different control path/key, update API_SET_VALVE_PATH
        # or this payload after capturing the BriskWater app request.
        return await self._post(
            API_SET_VALVE_PATH,
            {
                "device": self.mac_address,
                "deviceModel": self.device_model,
                "valve_state": 1 if is_open else 0,
            },
        )
