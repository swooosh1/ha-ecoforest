"""Constants for the Ecoforest integration."""
DOMAIN: Final = "ecoforest"
MANUFACTURER: Final = "Ecoforest"
from __future__ import annotations

from typing import Final

DOMAIN: Final = "ecoforest"

CONF_HOST: Final = "host"
CONF_PORT: Final = "port"
DEFAULT_PORT: Final = 80
DEFAULT_SCAN_INTERVAL: Final = 15

NO_ALARM_VALUES: Final[frozenset[str]] = frozenset({"", "N", "NONE", "NULL", "0"})

# Official Ecoforest safety and operating alarm codes (AXXX)
ALARM_DESCRIPTIONS: Final[dict[str, str]] = {
    "A000": "Power disconnected while an alarm was active",
    "A001": "Low air intake vacuum",
    "A002": "High air intake vacuum",
    "A003": "Minimum flue gas temperature (flame extinguished or out of pellets)",
    "A004": "Maximum flue gas temperature exceeded",
    "A008": "Water overpressure",
    "A010": "Room overheated",
    "A011": "Minimum CPU temperature",
    "A012": "Motor overload or mechanical blockage (auger or extractor)",
    "A013": "Motor current below minimum threshold",
    "A014": "Motor current above maximum threshold (short circuit)",
    "A015": "Very low air intake vacuum",
    "A016": "Maximum flue gas temperature warning",
    "A017": "Maximum NTC water/convection temperature warning",
    "A018": "Extractor at 100% without sustained minimum vacuum",
    "A019": "Flue gas extractor at 100% (maintenance required)",
    "A020": "Temperature probe error or swapped sensors",
    "A024": "Return NTC swapped with flow NTC or short-circuited",
    "A026": "Maximum DHW tank temperature (sensor 1)",
    "A029": "Minimum buffer tank temperature (sensor 1)",
    "A030": "Maximum buffer tank temperature (sensor 1)",
    "A031": "Minimum buffer tank temperature (sensor 2)",
    "A032": "Maximum buffer tank temperature (sensor 2)",
    "A033": "Burn pot open during cleaning phase",
    "A039": "Burn pot cleaning failure or ash drawer open",
    "A099": "No pellets / ignition failure (flue gas temperature did not reach 80 °C)",
    "A101": "Maximum flow temperature (Zone 1)",
    "A102": "Maximum flow temperature (Zone 2)",
    "A103": "Maximum flow temperature (Zone 3)",
    "A104": "Minimum flow temperature (Zone 1)",
    "A105": "Minimum flow temperature (Zone 2)",
    "A106": "Minimum flow temperature (Zone 3)",
    "A107": "Maximum room temperature (Zone 1)",
    "A108": "Maximum room temperature (Zone 2)",
    "A109": "Maximum room temperature (Zone 3)",
    "A110": "Minimum room temperature (Zone 1)",
    "A111": "Minimum room temperature (Zone 2)",
    "A112": "Minimum room temperature (Zone 3)",
    "A120": "MODBUS communication failure (Zone 1)",
    "A121": "THT1 not communicating",
    "A122": "THT2 not communicating",
    "A123": "THT3 not communicating",
}

# Ecoforest ESTADOS mapping
STATUS_MAP: Final[dict[int, str]] = {
    -4: "alarm",
    0: "off",
    1: "starting",
    2: "starting",
    3: "starting",
    4: "starting",
    5: "starting",
    6: "starting",
    7: "heating",
    8: "shutting_down",
    9: "stand_by",
    10: "stand_by",
    11: "shutting_down",
}


def normalize_alarm_code(raw_alarm: object) -> str | None:
    """Normalize an Ecoforest alarm value into an 'AXXX' code, or None when clear."""
    if raw_alarm is None:
        return None
    cleaned = str(raw_alarm).strip().upper()
    if cleaned in NO_ALARM_VALUES:
        return None
    return cleaned


def get_alarm_description(alarm_code: str | None) -> str | None:
    """Return a human-readable description for an active alarm code."""
    if not alarm_code:
        return None
    return ALARM_DESCRIPTIONS.get(alarm_code, f"Unknown alarm ({alarm_code})")


def resolve_boiler_state(
    status_code: int | None,
    alarm_code: str | None,
) -> str | None:
    """Resolve boiler state from raw status code and normalized AXXX alarm code."""
    if alarm_code is not None or status_code == -4:
        return "alarm"

    if status_code is None:
        return None

    if status_code in STATUS_MAP:
        return STATUS_MAP[status_code]

    if status_code < 0:
        return f"unknown ({status_code})"

    return f"unknown ({status_code})"
