# Changelog

All notable changes to this maintained fork are documented here.

This project is a maintained fork of [frlequ/homeassistant-mojelektro](https://github.com/frlequ/homeassistant-mojelektro). Upstream authorship and the original MIT license are preserved.

## [0.4.0] - unreleased

(0.4.0-dev1 had a single `Network fee estimate` that also summed the energy part; dev2 replaces it with the two charges below)

- network charges for the running month, worked out from the 15-minute readings (up to yesterday; refreshed every three hours and at 06:32): `Monthly peak block N` (kW, with when it happened), `Peak headroom block N` (agreed power minus peak, negative once over), `Excess power block N` (root of the summed squared overruns, with the number of intervals over), an `Over agreed power` problem binary sensor with per-block attributes, and `Last interval power import` / `export`
- `Agreed power charge` (EUR, no VAT): the agreed power times each block's monthly power price, for the blocks that occur in the month only (block 1 does not in the lower season, block 5 not in the higher one). A fixed monthly amount, so it is whole from the first day. A user with no agreed power is billed on the reached peak instead (attribute `basis`). `Excess power charge` (EUR): weighting factor x power price x excess power, which the network operator bills only if the agreed power was changed. Prices are the Energy Agency's 2026 table for user groups 0-4; January and February 2027 reuse them and are flagged estimated; months with no table give no charge. The energy part is left out: net metering nets it on the bill
- new option: network-charge user group (0-4, default 0 = households), in setup and under Configure
- the data coordinator is created when the entry loads and shared through `entry.runtime_data`
- a token the API refuses is reported as invalid (the reconnect prompt) only after the refusals have lasted an hour with no successful request between; a single refusal (one on 2026-11-27 stopped the main sensors although the token still worked) is now a normal update failure and polling continues
- an agreed power of 0 kW (also sent as text, "0" or "0.0") counts as not set (a new user before the operator assigns the blocks): the agreed-power sensors read unknown, headroom and excess show unknown, and the agreed power charge uses the reached peak, instead of every interval counting as over a 0 kW limit

## [0.3.8] - 2026-11-17

- the meter device's manufacturer is the maintainer's GitHub name, LeoAlioth, instead of a personal name; Home Assistant shows it after the next update and restart

## [0.3.7] - 2026-11-17

- the integration's documentation and issue tracker links, and the README's badges, install URL and issues link, point to this fork (`LeoAlioth/homeassistant-mojelektro`); the README describes the 0.3.x series

## [0.3.6] - 2026-11-12

- new `Current block` sensor (the network tariff block 1-5 in force now) and `Current block power` sensor (that block's contracted power, kW, with the block as an attribute); both are worked out locally from the tariff schedule, so they stay right while the API is unreachable
- the tariff schedule is kept per date it applies from: the hours in force until the end of 2026 (higher-season workday block 1 = 7-14 and 16-20) and AGEN-RS's new hours from 1 January 2027 (block 1 = 6-12 and 17-20, two blocks on work-free days). 0.2.7 had put the 2027 hours in force early, so the `daily input blok N` sensors split the day by the wrong hours until now
- the meter device's manufacturer is the fork's maintainer, Anže Košir, instead of "Moj Elektro"

## [0.3.5] - 2026-11-05

- the `Total import` and `Total export` sensors have the `total_increasing` state class again, so Home Assistant no longer raises the "entity no longer has a state class" repair for them; before the state moves to the new total, the import writes the hours since the end of the data flat at that total and gives Home Assistant's newest 5-minute statistic the same value, so the day-late update is still not booked into the hour it arrived in
- the end of the imported data and its running total are kept in the integration's own storage; the sensors show that total (unknown until the first import), and installs coming from 0.3.4 fetch the last week again once

## [0.3.4] - 2026-11-02

- the hourly history is now written as the long-term statistics of the `Total import` and `Total export` sensors instead of the separate `mojelektro:` statistics, so cards that read a sensor's statistics (statistics graphs, Sankey charts that follow the date selector) can show it; the sensors still have no state class, so Home Assistant adds no statistics of its own for them
- sensors are named without the `Moj Elektro` prefix and take the device name instead (`Moj Elektro <meter id> daily input`), which fixes the doubled prefix after the device was named with the meter id; existing entity ids are unchanged

## [0.3.3] - 2026-11-02

### Long-term statistics

- import the hourly import and export from Moj Elektro's 15-minute readings into long-term statistics (`mojelektro:<meter>_import` and `_export`), so they can be picked in the Energy dashboard; the history is backfilled on first setup (option, default on), topped up daily at 06:17 and re-imported with the `mojelektro.import_history` service
- added `Total import` and `Total export` sensors that read the latest running total from those statistics; they have no state class, so Home Assistant makes no statistics of its own for them and the hourly ones stay on the right hours

### Reliability

- retry when the API answers HTTP 429 (5 requests a second per token)

### Device

- the meter is now a regular device named `Moj Elektro <meter id>` instead of a service; an existing service device is replaced on setup

## [0.2.7] - 2026-09-21

First maintained-fork release.

### Home Assistant compatibility

- migrate legacy suffixed sensor unique IDs (for example `_2`, `_3`) in the entity registry before using deterministic IDs, preserving existing entity IDs, history, dashboards and automations
- fixed the device-registry `model` value so it is a string and remains compatible with Home Assistant 2026.12+
- removed synchronous `manifest.json` reads from the Home Assistant event loop
- migrated sensor state handling to `SensorEntity.native_value`
- switched startup to `DataUpdateCoordinator.async_config_entry_first_refresh()`
- updated config-entry unloading to current Home Assistant helpers
- added `strings.json` for current config-flow validation
- refreshed CI for Python 3.14 and Home Assistant 2026.9.x

### Authentication and configuration

- added separate authentication, invalid-request and connection errors
- added Home Assistant reauthentication when an API token expires or is revoked
- added duplicate EIMM protection in the config flow
- migrate legacy config entries to a stable EIMM unique ID when safe
- made entity unique IDs deterministic while preserving the historic ID shape

### API and data robustness

- correct Slovenian network tariff-block hour boundaries and work-free-day handling against the current Energy Agency schedule
- preserve prior sensor values when Moj Elektro temporarily returns an empty successful payload instead of synthesizing zero values
- preserve `TOTAL_INCREASING` statistics from false zero/reset/rebound sequences
- fixed crashes caused by missing or unknown reading types
- fixed accidental list access using index `-1` when a required reading type is absent
- preserve the expected entity set when Moj Elektro temporarily returns partial data
- preserve previous values where appropriate during partial responses
- validate API payload shapes more defensively
- derive validation and tariff reading types from the integration's mapping rather than duplicating IDs
- removed unused `requests` dependency
- removed `dateutil` dependency and use Python's built-in datetime parser

### Contracted power

- included the upstream fix for contracted-power values becoming unavailable on the last day of their validity period

### Documentation and packaging

- changed project documentation to clearly identify this repository as a maintained fork
- updated the Moj Elektro token location to **API storitve**
- changed HACS instructions to use this repository as a custom integration
- updated repository URLs in the integration manifest
- set integration version to `0.2.7`

### Upstream work incorporated or adapted

- [upstream PR #59](https://github.com/frlequ/homeassistant-mojelektro/pull/59) — blocking `manifest.json` file read  
  Adapted and superseded by removing the runtime manifest read entirely.

- [upstream PR #60](https://github.com/frlequ/homeassistant-mojelektro/pull/60) — contracted-power validity on the final day  
  Incorporated into 0.2.7.

- [upstream PR #64](https://github.com/frlequ/homeassistant-mojelektro/pull/64) — new Moj Elektro portal wording  
  Incorporated into the documentation.

### Upstream issues addressed

- [#54](https://github.com/frlequ/homeassistant-mojelektro/issues/54) — blocking call
- [#62](https://github.com/frlequ/homeassistant-mojelektro/issues/62) — database executor / blocking-call warnings
- [#63](https://github.com/frlequ/homeassistant-mojelektro/issues/63) — integration slowdowns caused by blocking I/O
- [#65](https://github.com/frlequ/homeassistant-mojelektro/issues/65) — non-string device model

### Reviewed but intentionally deferred

- [upstream PR #57](https://github.com/frlequ/homeassistant-mojelektro/pull/57) — alternate 15-minute cache window  
  Needs validation against current API behaviour before inclusion.

- [upstream PR #58](https://github.com/frlequ/homeassistant-mojelektro/pull/58) — total meter readings  
  Planned for the 0.3.x API refresh.

- [upstream issue #66](https://github.com/frlequ/homeassistant-mojelektro/issues/66) — souporaba  
  Planned for 0.3.x using the official `GET /souporaba` endpoint.

## Planned: 0.3.x

The next feature series is intended to align the integration more closely with the current official Moj Elektro API.

Planned work includes:

- dynamic reading types from `GET /reading-type`
- reading quality handling from `GET /reading-qualities`
- souporaba support from `GET /souporaba`
- total meter-reading sensors
- improved long-term statistics and Energy Dashboard integration
- useful metering-point metadata from `GET /merilno-mesto/{identifikator}`
- improved contracted-power metadata from `GET /merilna-tocka/{gsrn}`
- automated API/config-flow tests
- Slovenian translations
