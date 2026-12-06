"""Temperature entity API compatibility across supported Home Assistant versions."""

from __future__ import annotations

from typing import Any

from homeassistant.const import UnitOfTemperature


def temperature_compatibility_mixin(entity_base: type[Any]) -> type[Any]:
    """Return a mixin for the temperature API provided by Home Assistant.

    Home Assistant 2026.11 renamed climate and water-heater temperature
    properties to their native-unit variants.  Older supported releases do not
    know those properties, so choosing the mixin at import time avoids both
    deprecation warnings on new versions and missing temperatures on old ones.
    """

    if hasattr(entity_base, "native_current_temperature"):

        class NativeTemperatureMixin:
            _attr_native_temperature_unit = UnitOfTemperature.CELSIUS

            @property
            def native_current_temperature(self) -> float | None:
                return self._current_temperature_value()

            @property
            def native_target_temperature(self) -> float | None:
                return self._target_temperature_value()

        return NativeTemperatureMixin

    class LegacyTemperatureMixin:
        _attr_temperature_unit = UnitOfTemperature.CELSIUS

        @property
        def current_temperature(self) -> float | None:
            return self._current_temperature_value()

        @property
        def target_temperature(self) -> float | None:
            return self._target_temperature_value()

    return LegacyTemperatureMixin
