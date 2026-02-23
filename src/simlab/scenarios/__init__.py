"""Predefined mission scenarios for the reactor simulator.

Provides three scenarios with initial conditions and objective checking:
    1. StartupToPower: Cold shutdown to 50% power
    2. XenonTransient: Power reduction with xenon management
    3. EmergencyShutdown: SCRAM and cooldown

Also exports the base classes and SCENARIOS list for indexed access.
"""

from simlab.scenarios.base import ObjectiveStatus, ScenarioDefinition, SimMode
from simlab.scenarios.emergency_shutdown import EmergencyShutdown
from simlab.scenarios.scoring import ScenarioScorer, ScoreReport, ScoreEntry
from simlab.scenarios.startup_to_power import StartupToPower
from simlab.scenarios.xenon_transient import XenonTransient

SCENARIOS: list[ScenarioDefinition] = [
    StartupToPower(),
    XenonTransient(),
    EmergencyShutdown(),
]
"""List of all predefined scenarios for indexed access (0-based)."""

__all__ = [
    "ObjectiveStatus",
    "SimMode",
    "ScenarioDefinition",
    "ScenarioScorer",
    "ScoreReport",
    "ScoreEntry",
    "StartupToPower",
    "XenonTransient",
    "EmergencyShutdown",
    "SCENARIOS",
]
