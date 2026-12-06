"""Domestic-hot-water entity for Weishaupt WCM-COM."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.water_heater import (
    WaterHeaterEntity,
    WaterHeaterEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_TEMPERATURE, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator

from .base_entity import WeishauptBaseEntity
from .const import DOMAIN
from .device_model import device_info
from .protocol import encode_value
from .temperature_compat import temperature_compatibility_mixin


@dataclass(frozen=True)
class HotWaterControl:
    """Wire location of one domestic-hot-water target."""

    target_name: str
    bus: int


HOT_WATER_CONTROLS = (
    HotWaterControl("WTC HK1 User Normal WW Soll", 0),
    HotWaterControl("HK1 User Normal WW Soll", 1),
    HotWaterControl("HK2 User Normal WW Soll", 2),
)


def _temperature(value: object) -> float | None:
    """Return a numeric temperature or None."""

    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def _detect_control(data: dict[str, Any]) -> HotWaterControl | None:
    """Choose the canonical controller that exposes a real DHW setpoint."""

    current = _temperature(data.get("Warmwassertemperatur"))
    if current is None or current <= 0:
        return None
    for control in HOT_WATER_CONTROLS:
        target = _temperature(data.get(control.target_name))
        if target is not None and 8 <= target <= 80:
            return control
    return None


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create exactly one water heater when a real storage tank is detected."""

    entry_data = hass.data[DOMAIN][entry.entry_id]
    coordinator: DataUpdateCoordinator = entry_data["coordinator"]
    control = _detect_control(coordinator.data or {})
    if control is None:
        async_add_entities([])
        return
    async_add_entities(
        [
            WeishauptWaterHeater(
                coordinator,
                entry_data["api"],
                control,
                allow_write=entry_data.get("allow_write", False),
            )
        ]
    )


WaterHeaterTemperatureMixin = temperature_compatibility_mixin(WaterHeaterEntity)


class WeishauptWaterHeater(
    CoordinatorEntity,
    WeishauptBaseEntity,
    WaterHeaterTemperatureMixin,
    WaterHeaterEntity,
):
    """Temperature-only control surface for the domestic-hot-water storage."""

    _attr_has_entity_name = True
    _attr_translation_key = "domestic_hot_water"
    _attr_unique_id = "weishaupt_domestic_hot_water"
    _attr_min_temp = 8.0
    _attr_max_temp = 80.0
    _attr_target_temperature_step = 1.0
    _attr_supported_features = WaterHeaterEntityFeature.TARGET_TEMPERATURE

    def __init__(
        self,
        coordinator: DataUpdateCoordinator,
        api: Any,
        control: HotWaterControl,
        *,
        allow_write: bool,
    ) -> None:
        CoordinatorEntity.__init__(self, coordinator)
        WeishauptBaseEntity.__init__(self, api)
        self._control = control
        self._allow_write = allow_write

    @property
    def device_info(self):
        """Attach domestic hot water to the boiler device."""

        return device_info("Warmwassertemperatur", hot_water=True)

    def _current_temperature_value(self) -> float | None:
        """Return the measured storage temperature."""

        return _temperature((self.coordinator.data or {}).get("Warmwassertemperatur"))

    def _target_temperature_value(self) -> float | None:
        """Return the normal domestic-hot-water target."""

        return _temperature((self.coordinator.data or {}).get(self._control.target_name))

    @property
    def current_operation(self) -> str | None:
        """Expose an enabled heater without offering unsafe on/off control."""

        return STATE_ON if self.available else None

    @property
    def available(self) -> bool:
        """Require both a measured storage temperature and target."""

        return (
            super().available
            and self._current_temperature_value() is not None
            and self._current_temperature_value() > 0
            and self._target_temperature_value() is not None
        )

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Write HomeKit's target to the normal hot-water setpoint."""

        if not self._allow_write:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="read_only",
            )
        temperature = kwargs.get(ATTR_TEMPERATURE)
        if temperature is None:
            return
        value = round(float(temperature))
        if not self.min_temp <= value <= self.max_temp:
            raise ServiceValidationError(
                f"Temperature {value} is outside {self.min_temp}..{self.max_temp} °C"
            )
        await self.hass.async_add_executor_job(
            self.api.write_parameter,
            19,
            self._control.bus,
            6,
            encode_value(value, 10.0),
        )
        await self.coordinator.async_request_refresh()
