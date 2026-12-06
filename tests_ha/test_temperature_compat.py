"""Tests for Home Assistant temperature API compatibility."""

from homeassistant.const import UnitOfTemperature

from custom_components.weishaupt_wcm_com.temperature_compat import (
    temperature_compatibility_mixin,
)


class TemperatureValues:
    """Provide deterministic values to both compatibility mixins."""

    def _current_temperature_value(self) -> float:
        return 21.5

    def _target_temperature_value(self) -> float:
        return 22.0


def test_native_temperature_api_exposes_only_native_members() -> None:
    class NativeEntity:
        native_current_temperature = None

    mixin = temperature_compatibility_mixin(NativeEntity)
    entity = type("NativeTestEntity", (TemperatureValues, mixin), {})()

    assert entity.native_current_temperature == 21.5
    assert entity.native_target_temperature == 22.0
    assert entity._attr_native_temperature_unit == UnitOfTemperature.CELSIUS
    assert "current_temperature" not in mixin.__dict__
    assert "target_temperature" not in mixin.__dict__
    assert "_attr_temperature_unit" not in mixin.__dict__


def test_legacy_temperature_api_exposes_only_legacy_members() -> None:
    class LegacyEntity:
        current_temperature = None

    mixin = temperature_compatibility_mixin(LegacyEntity)
    entity = type("LegacyTestEntity", (TemperatureValues, mixin), {})()

    assert entity.current_temperature == 21.5
    assert entity.target_temperature == 22.0
    assert entity._attr_temperature_unit == UnitOfTemperature.CELSIUS
    assert "native_current_temperature" not in mixin.__dict__
    assert "native_target_temperature" not in mixin.__dict__
    assert "_attr_native_temperature_unit" not in mixin.__dict__
