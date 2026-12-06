"""Climate entities for room-controlled Weishaupt heating circuits."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.climate import ClimateEntity
from homeassistant.components.climate.const import (
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_TEMPERATURE
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator

from .base_entity import WeishauptBaseEntity
from .const import DOMAIN
from .device_model import device_info
from .protocol import encode_value
from .temperature_compat import temperature_compatibility_mixin


OFF_MODE_CODES = {1, 5}  # Standby, summer
HEATING_MODE_CODES = {3, 4, 11, 12, 13, 255}
PUMP_ON_CODES = {1, 3}  # Manual on, automatic on


@dataclass(frozen=True)
class HeatingCircuit:
    """Wire-level description of one FS heating circuit."""

    prefix: str
    bus: int
    unique_id: str

    @property
    def room_temperature(self) -> str:
        return f"{self.prefix} Raumtemperatur"

    @property
    def target_temperature(self) -> str:
        return f"{self.prefix} User Normal Raumtemperatur"

    @property
    def operating_mode(self) -> str:
        return f"{self.prefix} User Betriebsart"

    @property
    def pump_output(self) -> str:
        return f"{self.prefix} Config Voltage"

    @property
    def flow_temperature(self) -> str:
        return f"{self.prefix} Vorlauftemperatur"

    @property
    def room_sensor(self) -> str:
        return f"{self.prefix} Config Ext Room Sensor"


CIRCUITS = (
    HeatingCircuit("WTC HK1", 0, "weishaupt_wtc_hk1_climate"),
    HeatingCircuit("HK1", 1, "weishaupt_hk1_climate"),
    HeatingCircuit("HK2", 2, "weishaupt_hk2_climate"),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create climates only for circuits with a real room sensor."""

    entry_data = hass.data[DOMAIN][entry.entry_id]
    coordinator: DataUpdateCoordinator = entry_data["coordinator"]
    data = coordinator.data or {}
    active_buses = set(entry_data.get("active_heating_circuits", set()))

    climates = []
    for circuit in CIRCUITS:
        required = (
            circuit.room_temperature,
            circuit.target_temperature,
            circuit.operating_mode,
        )
        if circuit.bus not in active_buses:
            continue
        if data.get(f"{circuit.prefix} User Mode Kind") != "hk":
            continue
        if data.get(circuit.room_sensor) not in (1, 2, 4):
            continue
        if any(data.get(name) is None for name in required):
            continue
        climates.append(
            WeishauptHeatingCircuitClimate(
                coordinator,
                entry_data["api"],
                circuit,
                allow_write=entry_data.get("allow_write", False),
            )
        )

    async_add_entities(climates)


ClimateTemperatureMixin = temperature_compatibility_mixin(ClimateEntity)


class WeishauptHeatingCircuitClimate(
    CoordinatorEntity,
    WeishauptBaseEntity,
    ClimateTemperatureMixin,
    ClimateEntity,
):
    """Thermostat-style control surface for a Weishaupt heating circuit."""

    _attr_has_entity_name = True
    _attr_translation_key = "heating_circuit"
    _attr_hvac_modes = [HVACMode.OFF, HVACMode.HEAT]
    _attr_min_temp = 10.0
    _attr_max_temp = 35.0
    _attr_target_temperature_step = 0.5

    def __init__(
        self,
        coordinator: DataUpdateCoordinator,
        api: Any,
        circuit: HeatingCircuit,
        *,
        allow_write: bool,
    ) -> None:
        CoordinatorEntity.__init__(self, coordinator)
        WeishauptBaseEntity.__init__(self, api)
        self._circuit = circuit
        self._allow_write = allow_write
        self._last_heating_mode = 11
        self._attr_unique_id = circuit.unique_id
        self._attr_supported_features = ClimateEntityFeature.TARGET_TEMPERATURE

        mode = self._raw_mode
        if mode in HEATING_MODE_CODES:
            self._last_heating_mode = mode

    @property
    def device_info(self):
        """Attach the climate to the corresponding FS device."""

        return device_info(f"{self._circuit.prefix} Raumtemperatur")

    @property
    def _raw_mode(self) -> int | None:
        value = (self.coordinator.data or {}).get(self._circuit.operating_mode)
        try:
            return int(value) if value is not None else None
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _temperature(value: object) -> float | None:
        try:
            return float(value) if value is not None else None
        except (TypeError, ValueError):
            return None

    @property
    def available(self) -> bool:
        """Require mode plus real current and target room temperatures."""

        return (
            super().available
            and self._raw_mode is not None
            and self._current_temperature_value() is not None
            and self._target_temperature_value() is not None
        )

    def _current_temperature_value(self) -> float | None:
        """Return the measured room temperature."""

        return self._temperature(
            (self.coordinator.data or {}).get(self._circuit.room_temperature)
        )

    def _target_temperature_value(self) -> float | None:
        """Return the writable normal room-temperature setpoint."""

        return self._temperature(
            (self.coordinator.data or {}).get(self._circuit.target_temperature)
        )

    @property
    def hvac_mode(self) -> HVACMode | None:
        """Map summer and standby to off; all heating programs to heat."""

        mode = self._raw_mode
        if mode in OFF_MODE_CODES:
            return HVACMode.OFF
        if mode in HEATING_MODE_CODES:
            self._last_heating_mode = mode
            return HVACMode.HEAT
        return None

    @property
    def hvac_action(self) -> HVACAction | None:
        """Report actual heat transport, not burner activity."""

        if self.hvac_mode == HVACMode.OFF:
            return HVACAction.OFF
        if self.hvac_mode != HVACMode.HEAT:
            return None

        data = self.coordinator.data or {}
        try:
            pump_on = int(data.get(self._circuit.pump_output)) in PUMP_ON_CODES
        except (TypeError, ValueError):
            pump_on = False
        flow = self._temperature(data.get(self._circuit.flow_temperature))
        room = self._current_temperature_value()
        if pump_on and flow is not None and room is not None and flow >= room + 1.0:
            return HVACAction.HEATING
        return HVACAction.IDLE

    def _ensure_writable(self) -> None:
        if not self._allow_write:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="read_only",
            )

    async def _write(self, parameter_id: int, value: int) -> None:
        await self.hass.async_add_executor_job(
            self.api.write_parameter,
            parameter_id,
            self._circuit.bus,
            6,
            value,
        )
        await self.coordinator.async_request_refresh()

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Write HomeKit's target to the normal room-temperature setpoint."""

        self._ensure_writable()
        temperature = kwargs.get(ATTR_TEMPERATURE)
        if temperature is None:
            return
        value = round(float(temperature) * 2) / 2
        if not self.min_temp <= value <= self.max_temp:
            raise ServiceValidationError(
                f"Temperature {value} is outside {self.min_temp}..{self.max_temp} °C"
            )
        await self._write(5, encode_value(value, 10.0))

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Turn room heating off via summer mode and restore it safely."""

        self._ensure_writable()
        if hvac_mode == HVACMode.OFF:
            mode = self._raw_mode
            if mode in HEATING_MODE_CODES:
                self._last_heating_mode = mode
            await self._write(274, 5)
            return
        if hvac_mode == HVACMode.HEAT:
            await self._write(274, self._last_heating_mode)
            return
        raise ServiceValidationError(f"Unsupported HVAC mode: {hvac_mode}")
