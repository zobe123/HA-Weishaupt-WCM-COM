# Changelog

Release notes are written for Home Assistant and HACS: short headings, concise
bullet points, and no raw commit list. Before creating a version tag, replace
`Unreleased` with the exact version number used by the tag.

## [1.5.10]

### Added

- Complete automatic thermostat creation for detected FS1/FS2/FS3 heating
  circuits with a real room sensor.
- Add one automatically detected hot-water entity with storage and target
  temperatures; on/off control stays disabled for safety.

### Fixed

- Use Home Assistant's native temperature API without warnings while retaining
  compatibility with Home Assistant 2024.7 and later.

## [1.5.10b2]

### Fixed

- Use Home Assistant's native temperature API on current releases without
  dropping compatibility with older supported versions. This removes the
  climate deprecation warnings scheduled for removal in Home Assistant 2027.11
  and keeps both heating-circuit and hot-water temperatures available on Home
  Assistant 2024.7 and later.

## [1.5.10b1]

### Added

- Create a native thermostat for the WTC-integrated FS1 heating circuit when a
  real room sensor is detected, matching the existing automatic FS2/FS3
  thermostats.
- Add one automatically detected domestic-hot-water entity with storage and
  target temperatures for Home Assistant and HomeKit. Temperature writes use
  the controller that actually exposes the hot-water setpoint; on/off control
  is deliberately omitted to prevent accidental hot-water shutdown.

## [1.5.9]

### Added

- Add native Home Assistant climate entities for detected FS2/FS3 heating
  circuits with a real room sensor. They expose measured room temperature, the
  writable normal room-temperature setpoint, heat/off mode and actual
  heat-transport activity derived from pump output and flow temperature.
- Make the climate entities suitable for a HomeKit Bridge. Turning a circuit
  off selects summer mode so domestic hot water remains active; turning it on
  restores the previous heating mode or falls back to heating program 1.

## [1.5.8]

### Fixed

- Rename the boiler "Boiler temperature" sensor to "Flue-gas temperature".
  Parameter 325 reports the flue-gas temperature (WebUI process value I31),
  not the boiler or flow temperature. Its internal name and unique ID change
  from `Kesseltemperatur` to `Abgastemperatur`; the existing entity is
  migrated on startup, so its entity ID, history and settings are kept.
- Show the WTC-integrated heating circuit's room thermostat function (P505)
  again on firmware that stores the switching differential in tenths of a
  kelvin, such as FS 327.26. A raw value of 10 is now shown as 1 K instead of
  being treated as "no value", 20 and 30 as 2 K and 3 K, and changes are
  written back in the same format. Only 32768 still means "not available".

### Added

- French translation of all entity names and states, the configuration and
  options dialogs, services and error messages. Entity help texts remain
  German and English.

### Thanks

- Thanks to @fdnhkj for the detailed WCM-FS device evidence, the safe entity
  migration and the complete French translation based on Weishaupt manuals.

## [1.5.7]

### Changed

- Publish the integration as a dedicated `weishaupt_wcm_com.zip` release asset
  so the Home Assistant Marketplace can install the packaged integration and
  display its per-release download count.

## [1.5.6]

### Fixed

- Restore the WTC-G burner cycle count and burner operating hours sensors,
  which stayed unavailable since 1.5.0b2 because the WTC-OB counter
  combination discarded the values reported directly by WTC-G devices.
- Stop the WTC-integrated heating circuit's room thermostat function sensor
  from failing to load with `code_10` when the function is not used. Both
  no-value markers reported by WTC FS1 firmware (10 and 32768) are now
  recognized.

### Thanks

- Thanks to @fdnhkj for the detailed device evidence, root-cause analysis and
  regression tests for both fixes.

## [1.5.5]

### Added

- Automatically follow the authentication method advertised by WCM-COM,
  supporting both HTTP Digest and Basic authentication across reads, writes,
  time programs and firmware requests.
- Re-detect the authentication method while Home Assistant is running so a
  device firmware change between Basic and Digest recovers without a reload.
- Generate the diagnostic curl command with the authentication method detected
  for the current WCM-COM.

### Thanks

- Thanks to @chneuber for documenting the Basic-only WCM-COM behavior and
  providing a working reproduction.

## [1.5.5b2]

### Changed

- Re-detect Digest authentication after Basic was previously selected, allowing
  the integration to recover automatically if a WCM-COM firmware update changes
  the advertised authentication method while Home Assistant remains running.

## [1.5.5b1]

### Added

- Support WCM-COM variants that advertise HTTP Basic authentication. The
  integration keeps Digest as the default, retries once with Basic only after
  an explicit Basic-only challenge, and reuses the detected method for all
  subsequent reads, writes, time programs and firmware requests.
- Generate the diagnostic curl command with the authentication method detected
  for the current WCM-COM.

### Thanks

- Thanks to @chneuber for documenting the Basic-only WCM-COM behavior and
  providing a working reproduction.

## [1.5.4]

### Changed

- Require Home Assistant 2024.7.0 or newer, matching the frontend static-path
  registration API used by the integration.
- Document installation directly from the default HACS store.

### Thanks

- Thanks to @frenck for spotting the stale compatibility metadata during the
  HACS review.

## [1.5.3]

### Added

- Add a compact default overview for all active heating programs and hot water,
  grouped into readable 24-hour timelines while the complete weekly editor
  remains available under "All programs".
- Show cached schedules immediately, refresh stale data in the background and
  deduplicate concurrent controller reads.
- Add manual refresh, last-update time and WCM-FS operating symbols to the
  overview badges.

### Changed

- Remove the repeated operating-mode summary and external gas-meter line from
  the page header in both overview and editor views.

### Fixed

- Escape every externally supplied value before rendering the time-program
  panel or dashboard card through `innerHTML`.
- Preserve replacement-like text such as `$&` in translated error messages.
- Render both views of both custom elements with distinct hostile values in the
  regression suite, protecting labels, subtitles, errors, badges, timelines,
  status text and selector values from future escaping regressions.

### Thanks

- Thanks to @frenck for the eagle-eyed security review — no stray angle bracket
  escaped his gaze. 🦅

## [1.5.3b5]

### Tests

- Render both the overview and editor in the panel and dashboard card with
  distinct hostile values for every dynamic field. This makes the XSS
  regression test fail if escaping is removed from labels, subtitles, badges,
  errors, timelines, status text, selector options or gas-meter values.

## [1.5.3b4]

### Changed

- Add the operating symbols from the WCM-FS manual to overview badges: sun for
  normal/heating operation, moon for reduced operation, power for standby and
  parasol for summer. Active heating programs derive sun or moon from the
  current time-program interval; modes without a documented symbol remain
  unchanged.

## [1.5.3b3]

### Changed

- Simplify the overview header by removing the repeated operating-mode summary,
  gas-meter value and status-chip row.
- Show an explicit "Summer ⛱️" badge directly on an inactive heating-circuit
  card when that circuit is in summer mode.

## [1.5.3b2]

### Added

- Add a compact default overview that displays every active heating program and
  the hot-water program together as grouped 24-hour timelines.
- Keep the complete selector and weekly editor available under "All programs".
- Add a manual refresh action and show when the oldest displayed schedule was
  last read.

### Changed

- Show the last successful schedule immediately, even after its five-minute
  freshness window, while a new controller read runs in the background.
- Load overview cards independently and skip schedule reads for heating circuits
  that currently have no active program.

### Validation

- Add cache and forced-refresh regression tests plus a runtime frontend test for
  active-program discovery, inactive-circuit suppression and weekday grouping.

## [1.5.3b1]

### Fixed

- Escape dashboard-configured titles, device-provided gas-meter values, program
  labels and status messages before rendering the bundled time-program panel
  and card.
- Preserve replacement-like text such as `$&` in translated error messages.

### Validation

- Add a runtime rendering test that feeds hostile values through both custom
  elements and verifies that they are emitted as text rather than markup.

## [1.5.2]

### Added

- Expose WTC-HK1/FS1 time programs on physical bus 0 in the editor, calendar
  platform and time-program services.
- Add bus-0 regression coverage using the WCM-COM response captured on a real
  WTC-OB installation.

### Changed

- Route hot-water and circulation programs to the detected owning FS bus
  instead of assuming bus 1.
- Show only detected heating circuits in the time-program editor and keep the
  existing FS2/FS3 entity IDs unchanged.

### Fixed

- Keep reads, writes, verification and rollback on the same physical FS bus so
  integrated WTC-HK1 schedules can be loaded and safely edited.

### Validation

- Confirmed correct time-program display and writing on a real WTC-OB system
  with an integrated WTC-HK1 on bus 0.

## [1.5.1]

### Added

- Add explicit WTC-G and WTC-OB heat-generator profiles and automatically
  discover the installed WCM-FS heating circuits.
- Add WTC-OB burner output, burner cycles, operating hours and oil-meter
  entities.
- Add concise German or English context help to every public sensor, number,
  select, calendar and firmware entity whose meaning is documented by the
  Weishaupt manuals or the original WCM-COM WebUI.
- Expose the original menu reference where available together with the exact
  WCM telegram ID, bus and module identity for physical parameters.
- Mark virtual and combined states as derived values and document scaled wire
  representations such as the 15-minute switch-on-optimisation blocks.
- Add a completeness test that rejects future public catalog entities without
  a documented description.

### Changed

- Require an explicit WTC-G or WTC-OB choice during setup and keep it editable
  in the integration options.
- Poll only parameters needed by enabled entities and rebuild the polling plan
  when entity-registry settings change.

### Fixed

- Split WCM-COM reads into requests of at most 20 telegrams so controller
  response limits no longer hide trailing values.
- Correct heating-circuit type, control variant and external-room-sensor
  assignments on every supported FS bus.
- Correct scaling for P18, P20, burner operating hours, maintenance time and
  switch-on optimisation, including unavailable and combined-value handling.
- Keep WTC-G and WTC-OB parameter sets separate and clean obsolete
  profile-specific registry entities after a profile change.

### Compatibility

- Keep entity IDs, states, units, polling and read/write telegrams unchanged.
- Do not publish model-dependent factory defaults as universal values.

## [1.5.0b5]

### Added

- Show concise German or English context help on verified expert numbers and
  heating-circuit selects, including the original WCM menu parameter, meaning
  and valid value range.
- Explain the 15-minute wire conversion on switch-on optimisation controls.

### Compatibility

- Keep entity IDs, states, polling and read/write telegrams unchanged.
- Leave undocumented entities without guessed help text.

## [1.5.0b4]

### Fixed

- Correct the cyclic heating-circuit configuration assignment so heating-circuit
  type, control variant and external room sensor use parameters 2419, 321 and
  16 respectively on every FS bus.
- Show WTC-HK1 switch-on optimisation maximum in real minutes, including the
  same 15-minute conversion already used by the writable control.
- Keep the existing entity IDs while aligning German and English labels,
  options, readbacks and write destinations with the original WCM-COM UI.

## [1.5.0b3]

### Added

- Discover the installed WCM-FS heating circuits and create entities only for
  circuits that answer the read-only version probe.

### Changed

- Require an explicit WTC-G or WTC-OB heat-generator choice during setup and
  keep it editable in the integration options.
- Stop polling parameters whose registered Home Assistant entities are all
  disabled; enabling or disabling an entity rebuilds the polling plan.

### Fixed

- Split every WCM-COM read group into requests of at most 20 telegrams, so
  WTC-OB values are no longer lost at the controller's response limit.

## [1.5.0b2]

### Fixed

- Correct P18 and P20 to use whole wire units for reading and writing. Existing
  P18 history will jump from the incorrectly scaled value (for example 6) to
  the controller value (for example 60).
- Keep WTC-G percentage limits separate from the WTC-OB P37 heating-output
  value; WTC-OB parameter 4148 is exposed read-only and remains hardware-untested.
- Treat missing telegrams and the buffer-sensor sentinel as unavailable instead
  of zero, and combine WTC-OB counters only from complete high/low pairs.
- Remove registry entities belonging exclusively to the inactive boiler profile
  after a profile change.
- Create a translated repair when automatic profile detection fails or is
  ambiguous, with guidance to select the profile manually.

## [1.5.0b1]

### Added

- Add WTC-G and WTC-OB boiler profiles with automatic, read-only detection and
  a manual profile override in the integration options.
- Add WTC-OB burner output, burner cycles, burner operating hours and oil-meter
  entities using the same high/low formulas as the original WCM-COM WebUI.

### Fixed

- Scale WTC-G burner operating hours by 100 and maintenance time by 10 hours,
  matching the original WebUI implementation.

### Compatibility

- Existing entries migrate to the historical WTC-G profile; automatic
  detection can be enabled explicitly afterward.

## [1.4.6]

### Fixed

- Add translated `single_instance_allowed` abort messages in German and English.
- Enforce the single-entry rule inside the config flow as a compatibility
  fallback for Home Assistant 2023.12 through 2024.2.

### Changed

- Document that one WCM-COM is supported per Home Assistant installation.

### Tests

- Verify the config-flow fallback independently of the newer manifest-level
  single-entry enforcement.

## [1.4.5]

### Fixed

- Keep online firmware discovery disabled until the user explicitly enables
  its dedicated option, so read-only mode sends no firmware-search command.
- Create the firmware update entity only while online checks are enabled and
  remove its registry entry when the option is disabled.
- Release the shared WCM-COM lock between firmware-status polls so regular
  sensor updates can run while the vendor check is waiting.
- Correct the documented Apache-2.0 license and manual installation path.

### Changed

- Declare the integration as single-config-entry because entity and device
  identifiers intentionally remain stable and unscoped.
- State explicitly in the firmware-check option that enabling it sends a write
  telegram.

### Tests

- Verify that disabled firmware checks remove the update entity, opted-in setup
  performs the online check, and polling sleeps without holding the API lock.

## [1.4.4]

### Fixed

- Show a translated message when setup is aborted because the WCM-COM is
  already configured.
- Move legacy connection settings out of config-entry options so updated
  credentials cannot be shadowed by stale values.
- Schedule exactly one reload after successful reauthentication or options
  changes.
- Close the options dialog immediately after saving instead of waiting for the
  slow WCM-COM config-entry reload to finish.
- Keep connection validation synchronous only when host or credentials were
  actually changed; the required integration reload then continues in the
  background.

### Improved

- Skip the WCM-COM connection check when only operational options change.
- Explain that changed connection settings are verified and that a new IP
  address can take a few minutes to respond.

### Tests

- Add behavioral Home Assistant config-flow coverage for duplicate setup,
  authentication failures, legacy migration and reload scheduling.
- Distinguish options-only updates from connection reconfiguration in the
  Home Assistant flow tests.
- Verify that an options update returns while its scheduled reload is still
  running.

## [1.4.3]

### Improved

- Trigger Home Assistant's reauthentication flow immediately when WCM-COM
  rejects stored credentials, and distinguish invalid credentials from an
  unreachable controller during setup and reconfiguration.
- Prevent duplicate config entries for the same normalized host and migrate
  existing entries to the same stable config-entry identity.
- Mask password inputs in setup, reauthentication and options forms.
- Declare the integration as a hub and align the documented Home Assistant and
  Python minimum versions with the APIs used by the integration.

## [1.4.2]

### New

- Added a read-only WCM-COM firmware update entity showing the installed and
  latest version reported by the official Weishaupt update service.
- Check for new device firmware once per day and on manual entity refresh,
  serialized with normal polling to protect the WCM-COM web server.

### Safety

- Firmware installation is intentionally not exposed because the controller
  update process can reset network settings.

## [1.4.1]

### Fixed

- Use the WCM-COM standard telegram type for all parameter writes so changes
  are persisted by controllers that reject generic write telegrams.
- Validate the saved time-program day before changing it and verify that an
  automatic rollback restored the exact original values after a failed write.
- Group domestic-hot-water controls, temperatures and schedules with the
  boiler instead of the room-heating circuits, while preserving stable IDs.
- Hide the duplicate FS2/FS3 hot-water setpoint controls from normal UI
  surfaces without deleting their history or automation access.
- Disable technical FS hot-water control/readback duplicates, omit unsupported
  zero/unknown temperature sensors and label calendars as time programs.

## [1.4.0]

### Fixed

- Corrected the physical bus mapping: bus 0 is WTC-HC1 / FS1, bus 1 is HC2
  radiators, and bus 2 is HC3 underfloor heating.
- Added a dedicated readable and writable WTC-HC1 operating-mode entity that
  sends parameter 274 exclusively to bus 0 / FS module 6.
- Separated WTC/boiler process values from the integrated WTC heating circuit
  in Home Assistant's device view.
- Gave FS1 the same supported configuration, setpoint, optimisation, frost,
  room and holiday entities as FS2/FS3, while keeping EM-only values on the
  two extension-module circuits.
- Decoded the WTC-integrated heating-circuit type with its bus-0 high-byte
  wire format and suppresses unsupported FS1 expert controls cleanly.
- Kept global burner, boiler, domestic-hot-water and plant values on the
  dedicated WTC / boiler device.
- Shortened the four Home Assistant device names so their distinguishing
  circuit or boiler label remains fully visible on narrow mobile screens.
- Removed repeated circuit names from entities shown inside a circuit device;
  the device supplies the context while entity rows stay short and readable.
- Hid redundant read-only sensor counterparts of writable controls from normal
  UI surfaces without deleting their stable IDs, history or automation access.

### Compatibility

- Preserved every existing bus-1/bus-2 unique ID and device identifier; only
  their displayed physical circuit names change.
- Added regression coverage for bus-0 readback, all operating-mode options,
  the bus-0 write target, FS-core symmetry, EM separation and legacy IDs.

## [1.3.0]

### New

- Added complete German and English translations for setup, options, entities,
  entity states, calendars, actions, errors and the weekly-program editor.
- Added language-neutral internal entity and select-option keys so more
  languages can be added without changing Python code.

### Improved

- Existing entity unique IDs remain unchanged, preserving entity registry,
  history, dashboards and automations during the language migration.
- Entity and enum labels now follow each Home Assistant user's selected
  language instead of being hard-coded in German.
- Direct action calls using the previous German select labels remain accepted
  for backward compatibility.

### Quality

- Added localization-contract tests for complete and structurally identical
  German and English catalogs.

## [1.2.16b2]

### New

- Added an integration-provided weekly time-program panel with program/day
  selection, copy helpers and staged apply/discard controls.
- Added the same editor as a Lovelace card so it can sit beside the heating
  program selectors.
- Added options for the sidebar panel, Home Assistant calendar entities and an
  optional existing gas-meter entity.

### Improved

- Replaced the ten raw program calendars with active HK1/HK2 heating calendars
  and one global hot-water calendar.
- Circulation remains editable as an optional program but is exposed as a
  calendar only when the controller reports a usable circulation signal.
- The panel loads only the selected program to avoid parallel request bursts
  against the WCM-COM web server.
- A narrowly scoped retry handles a time-program value omitted once by the
  controller during the initial request burst.

## [1.2.15]

### New

- Added ten Home Assistant calendars for the HK1/HK2 heating, hot-water and
  circulation weekly programs.
- Added actions to set, copy and clear complete program days.

### Improved

- Time programs are loaded only when needed and cached to protect the small
  WCM-COM web server.
- Every changed day is validated, written atomically, read back and restored
  automatically if verification fails.
- Pump-voltage codes `0` to `3` now have their correct WebUI labels, including
  `Automatik Ein` for code `3`.

### Quality

- Added protocol, transaction, calendar and validation regression tests.

## [1.2.14]

### Fixed

- Hide unsupported heating-circuit settings instead of exposing unusable entities.
- Remove obsolete entity-registry entries for unsupported settings automatically.

### Quality

- Added regression coverage for controller-specific no-value markers.
