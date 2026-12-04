"""Behavior tests for native Weishaupt heating-circuit climates."""

import logging
from unittest.mock import AsyncMock, Mock

import pytest

from homeassistant.components.climate import HVACAction, HVACMode
from homeassistant.const import ATTR_TEMPERATURE
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.weishaupt_wcm_com import _filter_disabled_entity_parameters
from custom_components.weishaupt_wcm_com.climate import (
    CIRCUITS,
    WeishauptHeatingCircuitClimate,
    async_setup_entry,
)
from custom_components.weishaupt_wcm_com.const import DOMAIN, PARAMETERS


def circuit_data(prefix: str, *, room_sensor: int = 2) -> dict:
    """Return one complete heating-circuit response."""

    return {
        f"{prefix} User Mode Kind": "hk",
        f"{prefix} Config Ext Room Sensor": room_sensor,
        f"{prefix} User Betriebsart": 11,
        f"{prefix} Raumtemperatur": 22.0,
        f"{prefix} User Normal Raumtemperatur": 23.5,
        f"{prefix} Config Voltage": 3,
        f"{prefix} Vorlauftemperatur": 40.0,
    }


def coordinator_with_data(hass, data: dict) -> DataUpdateCoordinator:
    """Build a coordinator with deterministic data and refresh behavior."""

    coordinator = DataUpdateCoordinator(
        hass,
        logging.getLogger(__name__),
        config_entry=None,
        name="test-climate",
    )
    coordinator.async_set_updated_data(data)
    coordinator.async_request_refresh = AsyncMock()
    return coordinator


async def test_setup_creates_only_room_controlled_heating_circuits(hass) -> None:
    data = {
        **circuit_data("WTC HK1", room_sensor=4),
        **circuit_data("HK1"),
        **circuit_data("HK2", room_sensor=0),
    }
    coordinator = coordinator_with_data(hass, data)
    entry = Mock(entry_id="entry-1")
    hass.data[DOMAIN] = {
        entry.entry_id: {
            "coordinator": coordinator,
            "api": Mock(),
            "allow_write": True,
            "active_heating_circuits": {0, 1, 2},
        }
    }
    added = []

    await async_setup_entry(hass, entry, lambda entities: added.extend(entities))

    assert [entity.unique_id for entity in added] == [
        "weishaupt_wtc_hk1_climate",
        "weishaupt_hk1_climate",
    ]
    assert added[0].device_info["identifiers"] == {
        (DOMAIN, "weishaupt_wtc_hk1")
    }
    assert added[1].device_info["identifiers"] == {
        (DOMAIN, "weishaupt_hk1")
    }


async def test_wtc_integrated_climate_writes_bus_zero_and_stays_idle_without_em(hass) -> None:
    data = circuit_data("WTC HK1", room_sensor=4)
    data.pop("WTC HK1 Config Voltage")
    data.pop("WTC HK1 Vorlauftemperatur")
    coordinator = coordinator_with_data(hass, data)
    api = Mock()
    entity = WeishauptHeatingCircuitClimate(
        coordinator,
        api,
        CIRCUITS[0],
        allow_write=True,
    )
    entity.hass = hass

    assert entity.current_temperature == 22.0
    assert entity.hvac_action == HVACAction.IDLE

    await entity.async_set_temperature(**{ATTR_TEMPERATURE: 22.5})
    api.write_parameter.assert_called_once_with(5, 0, 6, 225)


async def test_climate_reports_room_target_mode_and_actual_heat_transport(hass) -> None:
    data = circuit_data("HK1")
    coordinator = coordinator_with_data(hass, data)
    entity = WeishauptHeatingCircuitClimate(
        coordinator,
        Mock(),
        CIRCUITS[1],
        allow_write=True,
    )

    assert entity.current_temperature == 22.0
    assert entity.target_temperature == 23.5
    assert entity.hvac_mode == HVACMode.HEAT
    assert entity.hvac_action == HVACAction.HEATING
    assert entity.available

    coordinator.async_set_updated_data({**data, "HK1 Config Voltage": 2})
    assert entity.hvac_action == HVACAction.IDLE

    coordinator.async_set_updated_data({**data, "HK1 User Betriebsart": 5})
    assert entity.hvac_mode == HVACMode.OFF
    assert entity.hvac_action == HVACAction.OFF


async def test_climate_writes_normal_target_and_restores_previous_program(hass) -> None:
    coordinator = coordinator_with_data(hass, circuit_data("HK1"))
    api = Mock()
    entity = WeishauptHeatingCircuitClimate(
        coordinator,
        api,
        CIRCUITS[1],
        allow_write=True,
    )
    entity.hass = hass

    await entity.async_set_temperature(**{ATTR_TEMPERATURE: 23.5})
    api.write_parameter.assert_called_with(5, 1, 6, 235)

    api.write_parameter.reset_mock()
    await entity.async_set_hvac_mode(HVACMode.OFF)
    api.write_parameter.assert_called_once_with(274, 1, 6, 5)

    api.write_parameter.reset_mock()
    await entity.async_set_hvac_mode(HVACMode.HEAT)
    api.write_parameter.assert_called_once_with(274, 1, 6, 11)
    assert coordinator.async_request_refresh.await_count == 3


async def test_enabled_climate_keeps_disabled_source_parameters_polled(hass) -> None:
    entry = MockConfigEntry(domain=DOMAIN, title="WCM-COM")
    entry.add_to_hass(hass)
    registry = er.async_get(hass)
    parameter = next(
        item for item in PARAMETERS
        if item["name"] == "HK1 User Normal Raumtemperatur"
    )
    source_slug = "hk1_user_normal_raumtemperatur"
    registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"weishaupt_{source_slug}",
        config_entry=entry,
        disabled_by=er.RegistryEntryDisabler.USER,
    )
    registry.async_get_or_create(
        "number",
        DOMAIN,
        f"weishaupt_{source_slug}_number",
        config_entry=entry,
        disabled_by=er.RegistryEntryDisabler.USER,
    )
    registry.async_get_or_create(
        "climate",
        DOMAIN,
        "weishaupt_hk1_climate",
        config_entry=entry,
    )

    assert _filter_disabled_entity_parameters(hass, entry, [parameter]) == [parameter]


async def test_climate_rejects_unsafe_or_read_only_writes(hass) -> None:
    coordinator = coordinator_with_data(hass, circuit_data("HK2"))
    entity = WeishauptHeatingCircuitClimate(
        coordinator,
        Mock(),
        CIRCUITS[2],
        allow_write=True,
    )
    entity.hass = hass

    with pytest.raises(ServiceValidationError):
        await entity.async_set_temperature(**{ATTR_TEMPERATURE: 36.0})

    read_only = WeishauptHeatingCircuitClimate(
        coordinator,
        Mock(),
        CIRCUITS[2],
        allow_write=False,
    )
    read_only.hass = hass
    with pytest.raises(HomeAssistantError):
        await read_only.async_set_hvac_mode(HVACMode.OFF)
