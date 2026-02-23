"""Scenario framework: base class, objective status, and simulation mode.

Provides the ScenarioDefinition base class that all predefined missions
inherit from, plus the ObjectiveStatus enum for tracking mission
progress and SimMode enum for distinguishing sandbox from scenario play.

Each scenario defines:
    - name, description, objective_text: display strings
    - setup(sim): configure simulator to initial conditions
    - check_objective(sim): check win/lose conditions each frame
    - get_status_text(): return current status for UI display

All timing in scenarios uses sim.state.sim_time (simulation time),
NEVER wall-clock time -- per research Pitfall 2.

Exports:
    ObjectiveStatus     - IN_PROGRESS, SUCCESS, FAILED
    SimMode             - SANDBOX, SCENARIO
    ScenarioDefinition  - base class for scenario definitions
"""

from __future__ import annotations

from enum import Enum, auto
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator

from simlab.scenarios.scoring import ScenarioScorer


class ObjectiveStatus(Enum):
    """Status of a scenario's mission objective."""

    IN_PROGRESS = auto()
    SUCCESS = auto()
    FAILED = auto()


class SimMode(Enum):
    """Simulation operating mode."""

    SANDBOX = auto()
    SCENARIO = auto()


class ScenarioDefinition:
    """Base class for predefined mission scenarios.

    Subclasses override setup(), check_objective(), and get_status_text()
    to define specific missions with initial conditions and win/lose logic.

    This is a regular class (not a dataclass) for inheritance convenience.

    Attributes:
        name: Uppercase scenario title (e.g., "STARTUP TO POWER").
        description: One-line description of the mission.
        objective_text: Uppercase objective shown in UI.
    """

    def __init__(
        self,
        name: str = "",
        description: str = "",
        objective_text: str = "",
    ) -> None:
        self.name = name
        self.description = description
        self.objective_text = objective_text

    def setup(self, sim: Simulator) -> None:
        """Configure simulator to scenario initial conditions.

        Called once when the scenario starts. Base implementation does nothing.

        Args:
            sim: Simulator instance to configure.
        """

    def check_objective(self, sim: Simulator) -> ObjectiveStatus:
        """Check mission objective each frame.

        Called once per main loop iteration after physics step. Returns
        the current objective status.

        Args:
            sim: Simulator instance to check.

        Returns:
            ObjectiveStatus indicating progress, success, or failure.
        """
        return ObjectiveStatus.IN_PROGRESS

    def get_status_text(self) -> str:
        """Return current status string for display.

        Used by the terminal UI to show scenario progress (e.g.,
        "STABLE: 15/30 SEC"). Base returns empty string.

        Returns:
            Status text for display.
        """
        return ""

    def create_scorer(self) -> ScenarioScorer | None:
        """Create a scorer for this scenario, or None if no scoring defined.

        Subclasses override to return their specific scorer.
        Base returns None.

        Returns:
            ScenarioScorer instance or None.
        """
        return None


# ---------------------------------------------------------------------------
# Self-test / demonstration
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    from simlab.engine.simulation import Simulator
    from simlab.scenarios.startup_to_power import StartupToPower
    from simlab.scenarios.xenon_transient import XenonTransient
    from simlab.scenarios.emergency_shutdown import EmergencyShutdown

    print("=" * 60)
    print("Scenario System Self-Test")
    print("=" * 60)

    scenarios = [StartupToPower(), XenonTransient(), EmergencyShutdown()]

    for i, scenario in enumerate(scenarios, 1):
        print(f"\n--- Scenario {i}: {scenario.name} ---")
        print(f"  Description: {scenario.description}")
        print(f"  Objective:   {scenario.objective_text}")

        sim = Simulator()
        scenario.setup(sim)

        print(f"  After setup:")
        print(f"    n       = {sim.state.n:.4e}")
        print(f"    T_fuel  = {sim.state.T_fuel:.1f} C")
        print(f"    T_hot   = {sim.state.T_hot:.1f} C")
        print(f"    T_cold  = {sim.state.T_cold:.1f} C")
        print(f"    I_135   = {sim.state.I_135:.4f}")
        print(f"    Xe_135  = {sim.state.Xe_135:.4f}")
        print(f"    sg_frac = {sim.sg_heat_fraction:.2f}")
        print(f"    rod1    = {sim.rod1.position}/{sim.rod1.total_steps}")
        print(f"    rod2    = {sim.rod2.position}/{sim.rod2.total_steps}")

        # Verify initial conditions
        if i == 1:  # StartupToPower: cold shutdown
            assert sim.state.n < 1e-6, f"Startup: n should be near zero, got {sim.state.n}"
            assert sim.sg_heat_fraction == 0.0, f"Startup: throttle should be closed"
            print("  PASS: Cold shutdown, throttle closed")

        elif i == 2:  # XenonTransient: 100% power with xenon
            assert abs(sim.state.n - 1.0) < 0.05, f"Xenon: n should be ~1.0, got {sim.state.n}"
            assert sim.state.Xe_135 > 0.9, f"Xenon: Xe_135 should be ~1.0, got {sim.state.Xe_135}"
            assert sim.sg_heat_fraction == 1.0, f"Xenon: throttle should be fully open"
            print("  PASS: 100% power, equilibrium xenon, throttle open")

        elif i == 3:  # EmergencyShutdown: 100% power
            assert abs(sim.state.n - 1.0) < 0.05, f"Emergency: n should be ~1.0, got {sim.state.n}"
            assert sim.sg_heat_fraction == 1.0, f"Emergency: throttle should be fully open"
            print("  PASS: 100% power, throttle open")

    # Verify ObjectiveStatus and SimMode enums
    print(f"\n--- Enum Verification ---")
    print(f"  ObjectiveStatus: {[s.name for s in ObjectiveStatus]}")
    print(f"  SimMode: {[s.name for s in SimMode]}")
    assert len(ObjectiveStatus) == 3
    assert len(SimMode) == 2

    # Verify imports from package
    from simlab.scenarios import SCENARIOS
    assert len(SCENARIOS) == 3, f"Expected 3 scenarios, got {len(SCENARIOS)}"
    print(f"  SCENARIOS list: {[s.name for s in SCENARIOS]}")

    print("\n  All assertions passed!")
    print("=" * 60)
