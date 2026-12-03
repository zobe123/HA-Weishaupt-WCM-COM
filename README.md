# HA-Weishaupt-WCM-COM Home Integration

[![GitHub release](https://img.shields.io/github/v/release/zobe123/HA-Weishaupt-WCM-COM?include_prereleases)](https://github.com/zobe123/HA-Weishaupt-WCM-COM/releases)
[![License](https://img.shields.io/github/license/zobe123/HA-Weishaupt-WCM-COM)](LICENSE)
[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2024.7%2B-41BDF5.svg)](https://www.home-assistant.io)
[![Python tests](https://github.com/zobe123/HA-Weishaupt-WCM-COM/actions/workflows/tests.yml/badge.svg)](https://github.com/zobe123/HA-Weishaupt-WCM-COM/actions/workflows/tests.yml)
[![hassfest](https://github.com/zobe123/HA-Weishaupt-WCM-COM/actions/workflows/hassfest.yml/badge.svg)](https://github.com/zobe123/HA-Weishaupt-WCM-COM/actions/workflows/hassfest.yml)
[![HACS validation](https://github.com/zobe123/HA-Weishaupt-WCM-COM/actions/workflows/hacs.yml/badge.svg)](https://github.com/zobe123/HA-Weishaupt-WCM-COM/actions/workflows/hacs.yml)
[![Issues](https://img.shields.io/github/issues/zobe123/HA-Weishaupt-WCM-COM)](https://github.com/zobe123/HA-Weishaupt-WCM-COM/issues)


## Overview

This Home Assistant integration allows communication with the Weishaupt WCM-COM heating control system.  
It reads important parameters from your boiler and heating circuits and exposes them as sensors in Home Assistant so you can monitor and optimize your heating system.

## Features

- Query important operational parameters such as:
  - Outside temperature
  - Flow temperature (boiler and zones)
  - Hot water temperature
  - Pump and valve status
  - Burner runtime, cycle count and error / warning codes
- Display values in Home Assistant dashboards (history graphs, status indicators, diagnostics).
- Map error and warning codes to human readable text for easier diagnosis.
- Expose **expert parameters** from the WTC expert menu (P10/P12/P18/…/P52) as diagnostic sensors (depending on your installation).
- Provide native Home Assistant climate entities for room-controlled FS2/FS3
  heating circuits, including HomeKit Bridge support.

## Requirements

- Home Assistant Core 2024.7.0 or newer
- Weishaupt WCM-COM control unit reachable in your local network
- Network connection to the Weishaupt WCM-COM (via LAN)
- Python 3.11 or higher

## Installation

### 1. Marketplace / HACS (recommended)

Install this integration from Home Assistant's community store:

1. Open **Marketplace** on Home Assistant 2026.11 or newer. On older Home
   Assistant releases, open **HACS → Integrations**.
2. Search for **Weishaupt WCM-COM** and install it.
3. Restart Home Assistant.

### 2. Manual installation

1. Clone this repository and copy only the integration directory into Home
   Assistant's `custom_components` folder:

   ```bash
   git clone https://github.com/zobe123/HA-Weishaupt-WCM-COM
   mkdir -p ~/.homeassistant/custom_components
   cp -r HA-Weishaupt-WCM-COM/custom_components/weishaupt_wcm_com \
     ~/.homeassistant/custom_components/
   ```

2. Restart Home Assistant.

## Configuration

1. Open Home Assistant and go to **Settings → Devices & Services**.
2. Click **Add Integration** and search for **Weishaupt WCM-COM**.
3. Enter:
   - the IP address of your WCM-COM,
   - optional username and password (if configured on the device),
   - the heat-generator profile: **WTC-G** or **WTC-OB**. Heating circuits are
     detected independently and only installed circuits create entities.
4. Confirm to create the integration.

One WCM-COM can be configured per Home Assistant installation.

You can later change IP, username, password, the heat-generator profile and the
scan interval via the integration’s **Reconfigure** (wrench) options flow.

## Parameters and Entities

The integration queries various parameters from the WCM-COM interface and exposes them as sensors, for example:

- `Außentemperatur` – outside temperature
- `Vorlauftemperatur` – boiler flow temperature
- `Warmwassertemperatur` – hot water temperature
- `Pumpe`, `Flamme`, `Heizung`, `Warmwasser` – on/off status
- `Status` – error/warning code with mapped description
- `HK1 · WTC / FS1` – the heating circuit integrated in the WTC (physical bus 0)
- `HK2 · Radiatoren / FS2` – extension-module circuit on physical bus 1 (legacy entity IDs keep `hk1`)
- `HK3 · FBH / FS3` – extension-module circuit on physical bus 2 (legacy entity IDs keep `hk2`)
- `Therme / Kessel` – global burner, boiler, domestic-hot-water and plant values
  that do not belong to one heating circuit; technical FS2/FS3 hot-water
  setpoint duplicates stay compatible but hidden
- **Expert …** – diagnostic values from the WTC expert menu (P10/P12/P18/P20/P23/P30/P31/P32/P34/P37/P38/P52)
- Active-program calendars expose the effective schedules for every detected
  WTC-HC1/FS1, HC2/FS2 and HC3/FS3 circuit plus one global hot-water schedule.
  Circulation is added only when the controller reports a usable circulation
  signal.
- The integration adds a **Weishaupt Time Programs** panel for editing all three
  stored heating programs, hot water and optional circulation. Its default
  overview shows all active programs together as compact 24-hour timelines;
  the complete weekly editor remains available under **All programs**. Cached
  schedules appear immediately, stale data refreshes in the background and
  simultaneous reads are deduplicated so the panel does not increase the
  normal polling load unnecessarily.
- Integration options control whether that editor is shown in the sidebar and
  whether active programs appear as Home Assistant calendar entities. The same
  editor is available as `custom:weishaupt-time-program-card` for dashboards.

Expert sensors are marked as diagnostic entities in Home Assistant and may be `unavailable` if your installation does not expose the corresponding value.

### Climate entities and HomeKit

A native climate entity is created for every detected FS2/FS3 heating circuit
that reports a real internal or external room sensor. The integrated WTC/FS1
circuit is omitted when its room-temperature value comes from the boiler rather
than a room sensor.

- Current temperature is the measured heating-circuit room temperature.
- Target temperature is the writable **normal room temperature** (10–35 °C,
  0.5 K steps).
- `Off` selects **summer mode**, disabling room heating without disabling
  domestic hot water.
- `Heat` restores the previous heating mode, or heating program 1 after a
  restart.
- The current action is `heating` only when the heating-circuit pump runs and
  the flow temperature is at least 1 K above the room temperature; otherwise it
  is `idle`.

Temperature and mode changes require **Allow writes to WCM-COM (expert mode)**.
To expose one circuit to Apple Home, create a dedicated **HomeKit Bridge** in
Home Assistant and include only the desired climate entity. HomeKit then shows
it as a thermostat.

### Context help for configuration entities

All public sensors, numbers, selects, calendars and firmware entities with a
documented meaning expose concise context as state attributes. Depending on the
entity this includes the original WCM menu reference, exact telegram ID, bus,
module, meaning, valid range, conversion notes and whether a value is derived.
Home Assistant shows these details in the entity dialog where supported and
always under **Developer tools → States**. The text follows Home Assistant's
configured core language (German or English).

Descriptions and menu references are derived from the original WCM-COM WebUI
and the official Weishaupt manuals for the
[WCM-FS/EM](https://www.weishaupt.de/uploads/tx_weishaupt_documents/documents/de/83277501.pdf),
[WCM-FS user controls](https://www.weishaupt.de/uploads/tx_weishaupt_documents/documents/83277701.pdf),
[WTC-G](https://www.weishaupt.de/uploads/tx_weishaupt_documents/documents/83053001_07_05.pdf)
and [WCM-COM](https://www.weishaupt.de/uploads/tx_weishaupt_documents/documents/83279301.pdf).
Model-dependent factory defaults are deliberately omitted unless they can be
proven for every supported appliance.

FS1, FS2 and FS3 use the same device-relative entity names and expose the same
supported heating-circuit core. Pump, voltage, dedicated flow/circulation and
EM firmware entities remain exclusive to circuits that physically have an EM
module. A writable `select` or `number` is the visible canonical entity for a
setting; its legacy read-only sensor counterpart remains available by entity ID
for compatibility but is hidden from normal UI surfaces.

## Usage notes

- Ensure that your Weishaupt WCM-COM device is reachable on the network.
- The WCM-COM server can handle only a limited number of simultaneous requests. Avoid very short polling intervals to prevent overloading the device.
- If you see a "server busy" HTML response, increase the scan interval.
- Some values (especially expert or circulation temperatures) may be temporarily `unavailable` if the controller reports invalid values (e.g. −100 °C) or does not support the parameter in your configuration.

### Read-only vs. write mode

By default the integration runs in a **read-only** mode:

- All process and expert values are read from the WCM-COM and exposed as entities.
- Configuration entities (expert sliders and heating-circuit selects) are visible but writes are blocked.
- The installed WCM-COM firmware version remains visible in the device information.

Checking Weishaupt's server for a newer firmware version requires one dedicated
search command (`20116 = 1`) on the WCM-COM. This command does not install
firmware or change heating settings, but it is technically a write telegram and
is therefore disabled by default. To allow the automatic daily online check,
enable **"Allow automatic firmware checks"** in the integration options. This
permission is independent of expert write mode. The firmware update entity is
only created while this option is enabled.

If you really want to change configuration parameters from Home Assistant, you must explicitly enable writes in the integration options:

1. Go to **Settings → Devices & Services → Weishaupt WCM-COM → Configure**.
2. Enable **"Allow writes to WCM-COM (expert mode)"**.

When this flag is disabled again, all further write attempts from HA are rejected and logged, while reading continues as usual.

The integration provides these time-program actions when write mode is enabled:

- `weishaupt_wcm_com.set_time_program_day` replaces the complete day (up to
  three non-overlapping windows in 15-minute steps).
- `weishaupt_wcm_com.copy_time_program_day` copies one day to one or more days,
  heating circuits or programs.
- `weishaupt_wcm_com.clear_time_program_days` disables all windows on the
  selected days.

The heating-circuit field is the physical WCM-FS bus: `0` for integrated
WTC-HC1/FS1, `1` for HC2/FS2 and `2` for HC3/FS3. Hot-water and circulation
actions are automatically routed to the owning detected bus.

Every changed day is written under the shared device lock, read back and
verified. If verification fails, the integration restores the previous day.

## Debugging

To enable detailed logging for debugging, add the following to your `configuration.yaml`:

```yaml
logger:
  default: warning
  logs:
    custom_components.weishaupt_wcm_com: debug
```

## Contributing

Bug reports and pull requests are welcome.  
Please use the [issue tracker](https://github.com/zobe123/HA-Weishaupt-WCM-COM/issues) for problems and feature requests.

## License

This project is licensed under the Apache License 2.0.
See the [LICENSE](LICENSE) file for details.

## Acknowledgments

This project was originally based on the work of [schmiegelt/HA-Weishaupt-WCM-COM](https://github.com/schmiegelt/HA-Weishaupt-WCM-COM).  
Thanks for the inspiration and groundwork.
