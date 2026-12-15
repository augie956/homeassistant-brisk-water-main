"""Sensor platform for the Brisk Water integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfTemperature, UnitOfVolume, UnitOfVolumeFlowRate
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import BriskWaterConfigEntry
from .coordinator import BriskWaterCoordinator
from .entity import BriskWaterEntity


def _to_float(value: Any) -> float | None:
    """Safely coerce an API string/number value to float."""
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _parse_kelvin_temperature(value: Any) -> float | None:
    """Parse data04 temperature in Kelvin (handles tenths-of-Kelvin payloads like 2856)."""
    parsed = _to_float(value)
    if parsed is None:
        return None
    # BriskWorld returns tenths of a Kelvin (e.g. "2856" -> 285.6 K = 12.45 C / 54.4 F).
    return round(parsed / 10.0, 2) if parsed > 1000 else parsed


@dataclass(frozen=True, kw_only=True)
class BriskWaterSensorDescription(SensorEntityDescription):
    """Describes a Brisk Water sensor entity."""

    value_fn: Callable[[dict[str, Any]], float | None]


SENSOR_DESCRIPTIONS: tuple[BriskWaterSensorDescription, ...] = (
    BriskWaterSensorDescription(
        key="temperature",
        name="Temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.KELVIN,
        value_fn=lambda data: _parse_kelvin_temperature(data.get("data04")),
    ),
    BriskWaterSensorDescription(
        key="water_usage",
        name="Water Usage",
        device_class=SensorDeviceClass.WATER,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfVolume.GALLONS,
        value_fn=lambda data: _to_float(data.get("data10")),
    ),
    BriskWaterSensorDescription(
        key="flow_rate",
        name="Flow Rate",
        device_class=SensorDeviceClass.VOLUME_FLOW_RATE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfVolumeFlowRate.LITERS_PER_HOUR,
        value_fn=lambda data: _to_float(data.get("data0B")),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BriskWaterConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Brisk Water sensors from a config entry."""
    coordinator = entry.runtime_data
    async_add_entities(
        BriskWaterSensor(coordinator, description)
        for description in SENSOR_DESCRIPTIONS
    )


class BriskWaterSensor(BriskWaterEntity, SensorEntity):
    """Representation of a Brisk Water telemetry sensor."""

    entity_description: BriskWaterSensorDescription

    def __init__(
        self,
        coordinator: BriskWaterCoordinator,
        description: BriskWaterSensorDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> float | None:
        """Return the current sensor reading from coordinator data."""
        if not self.coordinator.data:
            return None
        return self.entity_description.value_fn(self.coordinator.data)
