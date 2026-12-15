"""Brisk Water integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import BriskWaterApiClient
from .const import CONF_DEVICE_MODEL, CONF_MAC_ADDRESS, DEFAULT_DEVICE_MODEL
from .coordinator import BriskWaterCoordinator

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.SWITCH]

type BriskWaterConfigEntry = ConfigEntry[BriskWaterCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: BriskWaterConfigEntry) -> bool:
    """Set up Brisk Water from a config entry."""
    mac_address = entry.data[CONF_MAC_ADDRESS]
    device_model = entry.data.get(CONF_DEVICE_MODEL, DEFAULT_DEVICE_MODEL)

    client = BriskWaterApiClient(
        session=async_get_clientsession(hass),
        mac_address=mac_address,
        device_model=device_model,
    )
    coordinator = BriskWaterCoordinator(hass, client)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: BriskWaterConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
