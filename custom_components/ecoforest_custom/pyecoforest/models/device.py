"""Device model for Ecoforest Air and Hydro/VAP devices."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import logging
from typing import Final

_LOGGER = logging.getLogger(__name__)

NO_ALARM_VALUES: Final[frozenset[str]] = frozenset({"", "N", "NONE", "NULL", "-", "0"})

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


class DeviceType(str, Enum):
    """Hardware family of the Ecoforest device."""

    AIR = "air"
    HYDRO = "hydro"
    UNKNOWN = "unknown"


class OperationMode(str, Enum):
    """Device operation modes."""

    POWER = "power"
    TEMPERATURE = "temperature"
    EMERGENCY = "emergency"

    @classmethod
    def from_code(cls, raw: str | None) -> OperationMode:
        """Parse operation mode code cleanly."""
        if raw is None:
            return cls.POWER
        mapping = {
            "0": cls.POWER,
            "1": cls.TEMPERATURE,
            "2": cls.EMERGENCY,
        }
        return mapping.get(raw.strip(), cls.POWER)


class State(str, Enum):
    """Operating state of the Ecoforest device."""

    OFF = "off"
    STARTING = "starting"
    PRE_HEATING = "pre_heating"
    ON = "on"
    SHUTTING_DOWN = "shutting_down"
    STAND_BY = "stand_by"
    ALARM = "alarm"


STATE_MAPPING: dict[int, State] = {
    0: State.OFF,
    1: State.STARTING,
    2: State.PRE_HEATING,
    3: State.ON,
    4: State.ON,
    5: State.STARTING,
    6: State.STARTING,
    7: State.ON,
    8: State.SHUTTING_DOWN,
    9: State.SHUTTING_DOWN,
    10: State.STAND_BY,
    11: State.SHUTTING_DOWN,
    -2: State.ALARM,
    -3: State.SHUTTING_DOWN,
    -4: State.ALARM,
    20: State.STAND_BY,
    -20: State.STAND_BY,
}


class Alarm(str, Enum):
    """Alarms reported by the Ecoforest controller (via 1079 get_alarmas)."""

    AIR_DEPRESSION = "air_depression"
    PELLETS = "pellets"
    CPU_OVERHEATING = "cpu_overheating"
    UNKNOWN = "unknown"


ALARM_MAPPING: dict[str, Alarm] = {
    "A01": Alarm.AIR_DEPRESSION,
    "A001": Alarm.AIR_DEPRESSION,
    "A02": Alarm.AIR_DEPRESSION,
    "A002": Alarm.AIR_DEPRESSION,
    "A15": Alarm.AIR_DEPRESSION,
    "A015": Alarm.AIR_DEPRESSION,
    "A18": Alarm.AIR_DEPRESSION,
    "A018": Alarm.AIR_DEPRESSION,
    "A12": Alarm.CPU_OVERHEATING,
    "A012": Alarm.CPU_OVERHEATING,
    "A99": Alarm.PELLETS,
    "A099": Alarm.PELLETS,
    "A03": Alarm.PELLETS,
    "A003": Alarm.PELLETS,
}

FUEL_MAPPING: dict[str, str] = {
    "00": "Pellet",
    "01": "Orujo",
    "02": "Pellet",
    "03": "Almond shell",
    "04": "Firewood",
}


def normalize_alarm_code(raw_alarm: str | None) -> str | None:
    """Normalize an Ecoforest alarm string into an 'AXXX' code, or None when clear."""
    if raw_alarm is None:
        return None
    cleaned = raw_alarm.strip().upper()
    if cleaned in NO_ALARM_VALUES:
        return None
    return cleaned


def get_alarm_description(alarm_code: str | None) -> str | None:
    """Return a human-readable description for an active 'AXXX' alarm code."""
    if not alarm_code:
        return None
    return ALARM_DESCRIPTIONS.get(alarm_code, f"Unknown alarm ({alarm_code})")


def resolve_state(status_code: int | None, alarm_code: str | None) -> State:
    """Resolve operating state from raw status code and normalized AXXX alarm code."""
    if alarm_code is not None or status_code in (-4, -2):
        return State.ALARM
    if status_code is None:
        return State.OFF
    return STATE_MAPPING.get(status_code, State.OFF)


def _safe_float(val: str | None, default: float | None = None) -> float | None:
    """Safely parse float strings from Ecoforest API."""
    if val is None:
        return default
    cleaned = val.strip()
    if cleaned in ("", "--.-", "---.-", "N/A", "null", "None"):
        return default
    try:
        return float(cleaned)
    except ValueError:
        return default


def _safe_int(val: str | None, default: int | None = None) -> int | None:
    """Safely parse integer or float-formatted integer strings."""
    if val is None:
        return default
    cleaned = val.strip()
    if cleaned in ("", "--.-", "---.-", "N/A", "null", "None"):
        return default
    try:
        return int(cleaned)
    except ValueError:
        try:
            return int(float(cleaned))
        except ValueError:
            return default


def _detect_device_type(model: str, control_mode: str | None) -> DeviceType:
    """Detect Air vs. Hydro/VAP hardware family from model (Me) and control mode (pC)."""
    model_upper = model.upper()
    mode_upper = (control_mode or "").upper()
    if model_upper.startswith("CV") or mode_upper.startswith("T"):
        return DeviceType.HYDRO
    if model_upper.startswith("CC") or mode_upper == "P":
        return DeviceType.AIR
    return DeviceType.UNKNOWN


@dataclass
class Device:
    """Normalized Ecoforest device state across Air and Hydro/VAP models."""

    model: str
    serial_number: str
    firmware: str
    device_type: DeviceType
    control_mode: str | None
    fuel_type: str | None

    on: bool
    state: State
    operation_mode: OperationMode
    target_power: int | None
    target_temperature: float | None

    alarm: Alarm | None
    alarm_code: str | None
    alarm_description: str | None
    raw_alarm: str | None

    # Temperatures (°C)
    supply_temperature: float | None
    return_temperature: float | None
    controller_temperature: float | None
    flue_gas_temperature: float | None
    room_temperature: float | None

    # Hydronic & airflow metrics
    system_water_pressure: float | None
    circulation_pump_speed: float | None
    convection_fan_speed: float | None
    exhaust_fan_speed: float | None
    intake_draft: float | None
    primary_air_depression: float | None

    # Pellet auger & runtime counters
    auger_on_time: float | None
    auger_off_time: float | None
    max_power_level: int | None
    operating_state_code: int | None
    raw_status_code: int | None
    ignition_count: int | None
    total_runtime_hours: float | None
    igniter_state: int | None

    # Unconfirmed / diagnostic raw fields
    auxiliary_raw: float | None

    @property
    def is_hydro(self) -> bool:
        """Return True if device is a Hydro/VAP water boiler."""
        return self.device_type == DeviceType.HYDRO

    @property
    def is_air(self) -> bool:
        """Return True if device is an Air stove."""
        return self.device_type == DeviceType.AIR

    @classmethod
    def build(cls, data: dict[str, dict[str, str]]) -> Device:
        """Build a Device instance from 1002 (status), 1020 (stats), and 1079 (alarms)."""
        status = data.get("status", {})
        stats = data.get("stats", data.get("information", {}))
        alarms = data.get("alarms", {})

        model = stats.get("Me", "").strip() or "Unknown"
        serial_number = stats.get("Ns", "").strip() or "unknown"
        firmware = stats.get("Vs", "").strip() or "unknown"
        control_mode = stats.get("pC", "").strip() or None
        device_type = _detect_device_type(model, control_mode)

        raw_fuel = stats.get("Fu", "").strip()
        fuel_type = FUEL_MAPPING.get(raw_fuel, raw_fuel if raw_fuel else None)

        status_code = _safe_int(status.get("estado"))
        stats_code = _safe_int(stats.get("Es"))
        raw_status_code = status_code if status_code is not None else stats_code

        raw_alarm = alarms.get("get_alarmas", "").strip() or None
        alarm_code = normalize_alarm_code(raw_alarm)
        alarm_description = get_alarm_description(alarm_code)
        state = resolve_state(raw_status_code, alarm_code)

        if alarm_code is None:
            alarm = Alarm.UNKNOWN if state == State.ALARM else None
        else:
            alarm = ALARM_MAPPING.get(alarm_code, Alarm.UNKNOWN)

        on_raw = status.get("on_off", "").strip()
        on = on_raw in ("1", "true", "True")

        # Supply (Tn) and Return (Rt) temperatures
        supply_temp = _safe_float(stats.get("Tn"))
        return_temp = _safe_float(stats.get("Rt"))
        # Air models typically report -30.0 or -0.7 on unused hydro probes
        if device_type == DeviceType.AIR:
            if return_temp is not None and return_temp <= -20.0:
                return_temp = None

        # Room temperature: prefer 1002 temperatura, fallback to 1020 Ta; ignore sentinel -30.0
        room_temp = _safe_float(status.get("temperatura"))
        if room_temp is None:
            room_temp = _safe_float(stats.get("Ta"))
        if room_temp is not None and room_temp <= -25.0:
            room_temp = None

        # Co is circulation pump (%) on Hydro/VAP and convection fan (%) on Air
        co_val = _safe_float(stats.get("Co"))
        circulation_pump_speed = co_val if device_type != DeviceType.AIR else None
        convection_fan_speed = co_val if device_type == DeviceType.AIR else None

        water_pressure = _safe_float(stats.get("Pa"))
        if device_type == DeviceType.AIR and water_pressure is not None and water_pressure < 0:
            water_pressure = None

        return cls(
            model=model,
            serial_number=serial_number,
            firmware=firmware,
            device_type=device_type,
            control_mode=control_mode,
            fuel_type=fuel_type,
            on=on,
            state=state,
            operation_mode=OperationMode.from_code(status.get("modo_operacion")),
            target_power=_safe_int(status.get("consigna_potencia")),
            target_temperature=_safe_float(status.get("consigna_temperatura")),
            alarm=alarm,
            alarm_code=alarm_code,
            alarm_description=alarm_description,
            raw_alarm=raw_alarm,
            supply_temperature=supply_temp,
            return_temperature=return_temp,
            controller_temperature=_safe_float(stats.get("Tp")),
            flue_gas_temperature=_safe_float(stats.get("Th")),
            room_temperature=room_temp,
            system_water_pressure=water_pressure,
            circulation_pump_speed=circulation_pump_speed,
            convection_fan_speed=convection_fan_speed,
            exhaust_fan_speed=_safe_float(stats.get("Ex")),
            intake_draft=_safe_float(stats.get("Da")),
            primary_air_depression=_safe_float(stats.get("Dp")),
            auger_on_time=_safe_float(stats.get("Pn")),
            auger_off_time=_safe_float(stats.get("Pf")),
            max_power_level=_safe_int(stats.get("Ni")),
            operating_state_code=stats_code,
            raw_status_code=raw_status_code,
            ignition_count=_safe_int(stats.get("Ne")),
            total_runtime_hours=_safe_float(stats.get("Nh")),
            igniter_state=_safe_int(stats.get("Re")),
            auxiliary_raw=_safe_float(stats.get("Am")),
        )