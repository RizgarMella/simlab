"""Alarm annunciator system with configurable threshold monitoring.

Evaluates reactor state snapshots against setpoint thresholds with
hysteresis deadbands to prevent alarm chatter.  The system is a pure
observer -- it takes an immutable ``ReactorSnapshot`` and never imports
or references the simulation engine (ALRM-03).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import NamedTuple


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class AlarmSeverity(Enum):
    """Visual severity classification for alarm annunciators."""

    WARNING = "yellow"
    ALARM = "red"


class AlarmStatus(Enum):
    """Lifecycle state of an individual alarm point."""

    CLEAR = "CLEAR"
    ACTIVE = "ACTIVE"
    ACKNOWLEDGED = "ACKNOWLEDGED"


# ---------------------------------------------------------------------------
# Immutable reactor state snapshot (enforces pure-observer constraint)
# ---------------------------------------------------------------------------

class ReactorSnapshot(NamedTuple):
    """Immutable snapshot of reactor state for alarm evaluation.

    Using a NamedTuple enforces the pure-observer contract: the alarm
    system cannot mutate reactor state because the snapshot is immutable.
    """

    power_pct: float        # reactor power %
    T_fuel: float           # fuel temperature degC
    T_hot: float            # hot leg temperature degC
    T_cold: float           # cold leg temperature degC
    T_ave: float            # average coolant temperature degC
    pressure: float         # pressurizer pressure psi
    level: float            # pressurizer level %
    xenon_worth_pcm: float  # xenon reactivity pcm
    boron_ppm: float        # boron concentration ppm
    total_rho_pcm: float    # total reactivity pcm


# ---------------------------------------------------------------------------
# Alarm definition and runtime state
# ---------------------------------------------------------------------------

@dataclass
class AlarmDefinition:
    """Static alarm point definition.

    Parameters
    ----------
    name : str
        Human-readable alarm tag (e.g. "HIGH POWER").
    parameter : str
        ReactorSnapshot field name to monitor.
    setpoint : float
        Threshold that triggers the alarm.
    severity : AlarmSeverity
        Visual severity (WARNING=yellow, ALARM=red).
    deadband : float
        Hysteresis band for clearing the alarm.  For high alarms the
        alarm clears when value drops below ``setpoint - deadband``.
        For low alarms it clears above ``setpoint + deadband``.
    high : bool
        ``True`` for high alarms (triggers above setpoint),
        ``False`` for low alarms (triggers below setpoint).
    """

    name: str
    parameter: str
    setpoint: float
    severity: AlarmSeverity
    deadband: float = 0.0
    high: bool = True


@dataclass
class AlarmState:
    """Runtime state of a single alarm point."""

    definition: AlarmDefinition
    status: AlarmStatus = AlarmStatus.CLEAR
    triggered_time: float = 0.0


# ---------------------------------------------------------------------------
# AlarmSystem
# ---------------------------------------------------------------------------

class AlarmSystem:
    """Threshold alarm evaluator with hysteresis deadbands.

    Instantiate with a list of :class:`AlarmDefinition` objects, then
    call :meth:`evaluate` each simulation frame with a fresh
    :class:`ReactorSnapshot`.
    """

    def __init__(self, definitions: list[AlarmDefinition]) -> None:
        self.alarms: list[AlarmState] = [
            AlarmState(definition=d) for d in definitions
        ]

    # -- Evaluation ---------------------------------------------------------

    def evaluate(self, snapshot: ReactorSnapshot, sim_time: float) -> None:
        """Evaluate all alarms against *snapshot*.

        For **high** alarms:
        - CLEAR -> ACTIVE when ``value >= setpoint``
        - ACTIVE/ACKNOWLEDGED -> CLEAR when ``value < setpoint - deadband``

        For **low** alarms:
        - CLEAR -> ACTIVE when ``value <= setpoint``
        - ACTIVE/ACKNOWLEDGED -> CLEAR when ``value > setpoint + deadband``
        """
        for alarm in self.alarms:
            defn = alarm.definition
            value = getattr(snapshot, defn.parameter)

            if defn.high:
                # High alarm logic
                if alarm.status == AlarmStatus.CLEAR:
                    if value >= defn.setpoint:
                        alarm.status = AlarmStatus.ACTIVE
                        alarm.triggered_time = sim_time
                else:
                    # ACTIVE or ACKNOWLEDGED
                    if value < defn.setpoint - defn.deadband:
                        alarm.status = AlarmStatus.CLEAR
            else:
                # Low alarm logic
                if alarm.status == AlarmStatus.CLEAR:
                    if value <= defn.setpoint:
                        alarm.status = AlarmStatus.ACTIVE
                        alarm.triggered_time = sim_time
                else:
                    # ACTIVE or ACKNOWLEDGED
                    if value > defn.setpoint + defn.deadband:
                        alarm.status = AlarmStatus.CLEAR

    # -- Operator actions ---------------------------------------------------

    def acknowledge_all(self) -> int:
        """Acknowledge all ACTIVE alarms.  Returns count acknowledged."""
        count = 0
        for alarm in self.alarms:
            if alarm.status == AlarmStatus.ACTIVE:
                alarm.status = AlarmStatus.ACKNOWLEDGED
                count += 1
        return count

    # -- Queries ------------------------------------------------------------

    def active_alarms(self) -> list[AlarmState]:
        """Return all non-CLEAR alarms (ACTIVE + ACKNOWLEDGED)."""
        return [a for a in self.alarms if a.status != AlarmStatus.CLEAR]

    def active_count(self) -> int:
        """Return count of ACTIVE (unacknowledged) alarms only."""
        return sum(1 for a in self.alarms if a.status == AlarmStatus.ACTIVE)


# ---------------------------------------------------------------------------
# Default alarm setpoints
# ---------------------------------------------------------------------------

DEFAULT_ALARMS: list[AlarmDefinition] = [
    # Power
    AlarmDefinition("HIGH POWER",       "power_pct",      107.0, AlarmSeverity.WARNING, deadband=2.0),
    AlarmDefinition("HIGH-HIGH POWER",  "power_pct",      112.0, AlarmSeverity.ALARM,   deadband=2.0),
    # Fuel temperature
    AlarmDefinition("HIGH T-FUEL",      "T_fuel",         700.0, AlarmSeverity.WARNING, deadband=20.0),
    AlarmDefinition("HIGH-HIGH T-FUEL", "T_fuel",         900.0, AlarmSeverity.ALARM,   deadband=20.0),
    # Pressurizer pressure
    AlarmDefinition("HIGH PRESS",       "pressure",      2350.0, AlarmSeverity.WARNING, deadband=20.0),
    AlarmDefinition("LOW PRESS",        "pressure",      2100.0, AlarmSeverity.WARNING, deadband=20.0, high=False),
    AlarmDefinition("HIGH-HIGH PRESS",  "pressure",      2450.0, AlarmSeverity.ALARM,   deadband=20.0),
    AlarmDefinition("LOW-LOW PRESS",    "pressure",      1950.0, AlarmSeverity.ALARM,   deadband=20.0, high=False),
    # Pressurizer level
    AlarmDefinition("HIGH LEVEL",       "level",           80.0, AlarmSeverity.WARNING, deadband=3.0),
    AlarmDefinition("LOW LEVEL",        "level",           30.0, AlarmSeverity.WARNING, deadband=3.0, high=False),
    # Reactivity
    AlarmDefinition("HIGH REACTIVITY",  "total_rho_pcm",  500.0, AlarmSeverity.ALARM,   deadband=50.0),
]
