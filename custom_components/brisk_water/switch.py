"""Switch platform for the Brisk Water integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import BriskWaterConfigEntry
from .api import BriskWaterApiError
from .coordinator import BriskWaterCoordinator
from .entity import BriskWaterEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BriskWaterConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Brisk Water valve switch from a config entry."""
    async_add_entities([BriskWaterValveSwitch(entry.runtime_data)])


class BriskWaterValveSwitch(BriskWaterEntity, SwitchEntity):
    """Representation of the Brisk Water shutoff valve switch."""

    _attr_name = "Water Valve"
    _attr_device_class = SwitchDeviceClass.SWITCH
    _attr_icon = "mdi:pipe-valve"

    def __init__(self, coordinator: BriskWaterCoordinator) -> None:
        """Initialize the valve switch."""
        super().__init__(coordinator, "water_valve")

    @property
    def is_on(self) -> bool | None:
        """Return True if the water valve is open (data01 == '1')."""
        if not self.coordinator.data:
            return None
        valve_state = self.coordinator.data.get("data01")
        if valve_state is None:
            return None
        return str(valve_state) == "1"

    async def _async_set_valve(self, is_open: bool) -> None:
        """Command the valve open or closed and refresh state."""
        try:
            await self.coordinator.client.set_valve(is_open)
        except BriskWaterApiError as err:
            raise HomeAssistantError(
                f"Failed to set Brisk Water valve state: {err}"
            ) from err
        await self.coordinator.async_request_refresh()

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Open the water valve."""
        await self._async_set_valve(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Close the water valve."""
        await self._async_set_valve(False)
