"""Behavior tests for the native Weishaupt water-heater entity."""

import logging
from unittest.mock import AsyncMock, Mock

import pytest

from homeassistant.components.water_heater import WaterHeaterEntityFeature
from homeassistant.const import ATTR_TEMPERATURE, STATE_ON
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.weishaupt_wcm_com import _filter_disabled_entity_parameters
from custom_components.weishaupt_wcm_com.const import DOMAIN, PARAMETERS
from custom_components.weishaupt_wcm_com.water_heater import (
    HOT_WATER_CONTROLS,
    WeishauptWaterHeater,
    async_setup_entry,
)


def coordinator_with_data(hass, data: dict) -> DataUpdateCoordinator:
    """Build a coordinator with deterministic data and refresh behavior."""

    coordinator = DataUpdateCoordinator(
        hass,
        logging.getLogger(__name__),
        config_entry=None,
        name="test-water-heater",
    )
    coordinator.async_set_updated_data(data)
    coordinator.async_request_refresh = AsyncMock()
    return coordinator


async def test_setup_creates_one_canonical_water_heater(hass) -> None:
    coordinator = coordinator_with_data(
        hass,
        {
            "Warmwassertemperatur": 48.5,
            "WTC HK1 User Normal WW Soll": 50.0,
            "HK1 User Normal WW Soll": 55.0,
            "HK2 User Normal WW Soll": 60.0,
        },
    )
    entry = Mock(entry_id="entry-1")
    hass.data[DOMAIN] = {
        entry.entry_id: {
            "coordinator": coordinator,
            "api": Mock(),
            "allow_write": True,
        }
    }
    added = []

    await async_setup_entry(hass, entry, lambda entities: added.extend(entities))

    assert len(added) == 1
    assert added[0].unique_id == "weishaupt_domestic_hot_water"
    assert added[0]._control == HOT_WATER_CONTROLS[0]
    assert added[0].device_info["identifiers"] == {(DOMAIN, "weishaupt_kessel")}


@pytest.mark.parametrize(
    "data",
    [
        {"WTC HK1 User Normal WW Soll": 50.0},
        {"Warmwassertemperatur": 48.0},
        {"Warmwassertemperatur": 0.0, "WTC HK1 User Normal WW Soll": 50.0},
    ],
)
async def test_setup_skips_missing_or_phantom_storage(hass, data) -> None:
    coordinator = coordinator_with_data(hass, data)
    entry = Mock(entry_id="entry-1")
    hass.data[DOMAIN] = {
        entry.entry_id: {
            "coordinator": coordinator,
            "api": Mock(),
            "allow_write": True,
        }
    }
    added = []

    await async_setup_entry(hass, entry, lambda entities: added.extend(entities))

    assert added == []


async def test_water_heater_reports_and_writes_canonical_temperatures(hass) -> None:
    coordinator = coordinator_with_data(
        hass,
        {"Warmwassertemperatur": 47.5, "HK1 User Normal WW Soll": 52.0},
    )
    api = Mock()
    entity = WeishauptWaterHeater(
        coordinator,
        api,
        HOT_WATER_CONTROLS[1],
        allow_write=True,
    )
    entity.hass = hass

    assert entity._current_temperature_value() == 47.5
    assert entity._target_temperature_value() == 52.0
    assert entity.current_operation == STATE_ON
    assert entity.supported_features == WaterHeaterEntityFeature.TARGET_TEMPERATURE
    assert entity.operation_list is None
    assert entity.available

    await entity.async_set_temperature(**{ATTR_TEMPERATURE: 53.4})

    api.write_parameter.assert_called_once_with(19, 1, 6, 530)
    coordinator.async_request_refresh.assert_awaited_once()


async def test_water_heater_rejects_unsafe_or_read_only_writes(hass) -> None:
    coordinator = coordinator_with_data(
        hass,
        {"Warmwassertemperatur": 47.5, "WTC HK1 User Normal WW Soll": 50.0},
    )
    writable = WeishauptWaterHeater(
        coordinator,
        Mock(),
        HOT_WATER_CONTROLS[0],
        allow_write=True,
    )
    writable.hass = hass
    with pytest.raises(ServiceValidationError):
        await writable.async_set_temperature(**{ATTR_TEMPERATURE: 81.0})

    read_only = WeishauptWaterHeater(
        coordinator,
        Mock(),
        HOT_WATER_CONTROLS[0],
        allow_write=False,
    )
    read_only.hass = hass
    with pytest.raises(HomeAssistantError):
        await read_only.async_set_temperature(**{ATTR_TEMPERATURE: 50.0})


async def test_enabled_water_heater_keeps_disabled_sources_polled(hass) -> None:
    entry = MockConfigEntry(domain=DOMAIN, title="WCM-COM")
    entry.add_to_hass(hass)
    registry = er.async_get(hass)
    parameter = next(
        item for item in PARAMETERS
        if item["name"] == "WTC HK1 User Normal WW Soll"
    )
    slug = "wtc_hk1_user_normal_ww_soll"
    registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"weishaupt_{slug}",
        config_entry=entry,
        disabled_by=er.RegistryEntryDisabler.USER,
    )
    registry.async_get_or_create(
        "number",
        DOMAIN,
        f"weishaupt_{slug}_number",
        config_entry=entry,
        disabled_by=er.RegistryEntryDisabler.USER,
    )
    registry.async_get_or_create(
        "water_heater",
        DOMAIN,
        "weishaupt_domestic_hot_water",
        config_entry=entry,
    )

    assert _filter_disabled_entity_parameters(hass, entry, [parameter]) == [parameter]
