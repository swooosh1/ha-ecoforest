# Ecoforest for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)

> **Note:** This is an independent, community-maintained integration and is not affiliated with, endorsed by, or supported by Ecoforest.

Local polling Home Assistant custom integration for **Ecoforest** pellet stoves and hydronic boilers (tested on the **VAP 24 / CV** series) using the controller's local CGI interface.

## Features

- **Local Polling (No Cloud Required):** Communicates directly with the Ecoforest Wi-Fi module over your local network.
- **Operating State & Raw Status Code:** Exposes both human-readable operating states (`off`, `starting`, `heating`, `shutting_down`, `stand_by`, `alarm`) and the raw controller status code (`raw_status_code`) for precise automation triggers.
- **Full Boiler & Stove Telemetry:**
  - Supply, return, flue gas, room, and controller temperatures
  - System water pressure, circulation pump speed, exhaust fan speed, intake draft, and primary air depression
  - Auger on/off times, igniter state, ignition count, total runtime, power levels, control mode, fuel type, and active alarm codes
- **Resilient Polling:** Holds cached values during brief controller Wi-Fi hiccups and partial telemetry frames to prevent false `Unknown` / `Unavailable` sensor drops.
- **Translations:** Includes English (`en`) and Portuguese (`pt`) entity and state translations.

## Installation

### Via HACS (Custom Repository)

1. Open **HACS** in Home Assistant.
2. Click the **⋮** menu in the top-right corner and select **Custom repositories**.
3. Add `https://github.com/swooosh1/ha-ecoforest` and select **Integration** as the category.
4. Click **Add**, find **Ecoforest** in HACS, and click **Download**.
5. Restart Home Assistant.

### Manual Installation

1. Copy the `custom_components/ecoforest` folder into your Home Assistant `config/custom_components/` directory.
2. Restart Home Assistant.

## Configuration

1. Go to **Settings → Devices & Services**.
2. Click **+ Add Integration** and search for **Ecoforest**.
3. Enter your Ecoforest controller's local IP address (and credentials, if configured).

## Credits & License

- Built on original work by Pedro Januário (`pjanuario`) and maintained by `@swooosh1`.
- Licensed under the [MIT License](LICENSE).