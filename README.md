# Ecoforest for Home Assistant

Local polling integration for **Ecoforest** pellet stoves (**Air** models such as Cordoba Glass / `CC2014_*`) and **Hydro / Water** pellet boilers (**VAP** series such as VAP 24 / `CV2015_*`).

## Features

- **Automatic Air & Hydro Detection:** Detects controller family (`Me` and `pC`) and exposes the right hardware sensors automatically.
- **Full Local Telemetry (`1002`, `1020`, `1079`):**
  - Operating state, active alarm (`1079` `get_alarmas`), power switch, and target power level control (`1–9`).
  - **Hydro / VAP sensors:** Supply temperature (`Tn`), Return temperature (`Rt`), System water pressure (`Pa`), and Circulation pump speed (`Co`).
  - **Air stove sensors:** Convection fan speed (`Co`) and Room/ambient temperature (`temperatura` / `Ta`).
  - **Shared diagnostics:** Flue gas temperature (`Th`), Controller temperature (`Tp`), Exhaust fan speed (`Ex`), Intake draft (`Da`), Primary air depression (`Dp`), Auger on/off times (`Pn` / `Pf`), Ignition count (`Ne`), Total runtime (`Nh`), Igniter state (`Re`), Control mode (`pC`), and Fuel type (`Fu`).

## Installation via Home Assistant Marketplace / HACS

1. Open **Settings → Marketplace** (or **HACS**) in Home Assistant.
2. Click **Add from link** (or **Custom repositories**) and enter this repository's GitHub URL (`https://github.com/swooosh1/ha-ecoforest`).
3. Install **Ecoforest** and restart Home Assistant.
4. Go to **Settings → Devices & services → + Add integration**, search for **Ecoforest**, and enter your device IP/hostname and credentials.

## Credits

- Based on the original [`pyecoforest`](https://github.com/pjanuario/pyecoforest) library and Home Assistant Ecoforest integration created by [Pedro Januário (@pjanuario)](https://github.com/pjanuario).
