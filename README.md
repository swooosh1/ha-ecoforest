# Ecoforest Custom for Home Assistant

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=swooosh1&repository=ha-ecoforest&category=integration)

An enhanced, community-maintained local-polling Home Assistant integration for **Ecoforest** Air and Hydro (VAP) pellet stoves and boilers.

## Features

- **100% Local Polling** — communicates directly with your stove/boiler over your local network (30-second polling interval).
- **Air & Hydro / VAP Support** — exposes supply/return water temperatures, system water pressure, flue gas temperature, circulation pump speed, exhaust/convection fans, intake draft, auger timers, ignition count, and total runtime.
- **Accurate Operating States** — cleanly resolves controller status codes (including pre-heating, starting, standby, shutting down, and alarm states).
- **Full `AXXX` Alarm Mapping** — maps controller alarm codes to human-readable descriptions via a dedicated **Alarm description** diagnostic sensor and `Active alarm` attributes.
- **Controls** — power switch and target power level control.
- **Translations** — English (`en`) and Portuguese (`pt`).

## Installation

### Via HACS (Recommended)

1. Click the **Open in HACS** badge above (or open **HACS → Integrations → three-dot menu → Custom repositories**, add `https://github.com/swooosh1/ha-ecoforest` with category **Integration**).
2. Search for **Ecoforest Custom** and click **Download**.
3. **Restart Home Assistant** (**Settings → System → Restart**).
4. Go to **Settings → Devices & services → + Add integration**, search for **Ecoforest Custom**, and enter your device's IP address/host and credentials.

### Manual Installation

1. Copy `custom_components/ecoforest_custom` into your Home Assistant `/config/custom_components/` directory.
2. Restart Home Assistant and add **Ecoforest Custom** via **Settings → Devices & services**.

## Upgrading from v2.x

Version `3.0.0` renames the integration domain from `ecoforest` to `ecoforest_custom` so it can coexist safely alongside Home Assistant Core's built-in integration and meet official HACS catalog requirements. If you previously installed v2.x:

1. Remove the old `ecoforest` entry from **Settings → Devices & services**.
2. Update to `v3.0.0` in HACS and restart Home Assistant.
3. Add **Ecoforest Custom** as a fresh integration.

## Disclaimer

This is an independent, unofficial community integration and is not affiliated with, endorsed by, or supported by Ecoforest. All product names and trademarks belong to their respective owners.

## Credits & Attribution

This integration builds upon the work of [Pedro Januário (`@pjanuario`)](https://github.com/pjanuario), author of the [`pyecoforest`](https://github.com/pjanuario/pyecoforest) library and the built-in Home Assistant Core `ecoforest` integration.

`Ecoforest Custom` extends that foundation with Hydro model support, expanded sensor coverage, resolved controller operating states, official `AXXX` alarm code mapping, a dedicated `Alarm description` diagnostic sensor, and English/Portuguese translations.