"""DataUpdateCoordinator for the Brisk Water integration."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import BriskWaterApiClient, BriskWaterApiError
from .const import DEFAULT_SCAN_INTERVAL_SECONDS, DOMAIN

_LOGGER = logging.getLogger(__name__)


class BriskWaterCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator to poll the BriskWorld API once per interval for all entities."""

    def __init__(self, hass: HomeAssistant, client: BriskWaterApiClient) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{client.mac_address}",
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL_SECONDS),
        )
        self.client = client

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch latest state from BriskWorld."""
        try:
            return await self.client.get_state()
        except BriskWaterApiError as err:
            raise UpdateFailed(str(err)) from err
