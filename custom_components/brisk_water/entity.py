"""Shared base entity for the Brisk Water integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import BriskWaterCoordinator


class BriskWaterEntity(CoordinatorEntity[BriskWaterCoordinator]):
    """Base entity sharing coordinator state and device metadata."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: BriskWaterCoordinator, key: str) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        mac_address = coordinator.client.mac_address
        self._attr_unique_id = f"{mac_address}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, mac_address)},
            name=f"Brisk Water Valve ({mac_address})",
            manufacturer="VEVOR / BriskWater",
            model=coordinator.client.device_model,
        )
