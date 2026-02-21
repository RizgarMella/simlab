"""Startup to Power scenario: bring the reactor from cold shutdown to 50% power.

The operator must withdraw rods to achieve criticality, then increase
power to 45-55% and hold it stable for 30 continuous sim-seconds.
The "go critical" automation can be used to assist with the startup.

Initial conditions: Cold shutdown (all rods in, n near zero, cold temps).
Throttle closed (sg_heat_fraction = 0.0). Xenon speed set to 60 so
xenon effects are noticeable but not glacially slow.

Success: Power between 45-55% for 30 continuous sim-seconds.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from simlab.scenarios.base import ObjectiveStatus, ScenarioDefinition

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator


class StartupToPower(ScenarioDefinition):
    """Scenario 1: Bring the reactor from cold shutdown to 50% power.

    The operator starts with a cold, subcritical reactor and must:
    1. Withdraw rods to achieve criticality
    2. Increase power to the 45-55% target band
    3. Stabilize power within the band for 30 sim-seconds

    Attributes:
        _stable_time: Accumulated time with power in target band (sim-seconds).
        _last_time: Last sim_time for dt computation.
    """

    def __init__(self) -> None:
        super().__init__(
            name="STARTUP TO POWER",
            description="Bring the reactor from cold shutdown to 50% power",
            objective_text="ACHIEVE 50% POWER AND HOLD STABLE FOR 30 SEC",
        )
        self._stable_time: float = 0.0
        self._last_time: float = 0.0

    def setup(self, sim: Simulator) -> None:
        """Configure simulator to cold shutdown with throttle closed.

        Args:
            sim: Simulator instance to configure.
        """
        # Cold shutdown is the default state -- fresh Simulator() is already
        # at cold shutdown. Just ensure throttle is closed and set xenon speed.
        sim.sg_heat_fraction = 0.0
        sim.xenon_speed = 60.0
        self._stable_time = 0.0
        self._last_time = sim.state.sim_time

    def check_objective(self, sim: Simulator) -> ObjectiveStatus:
        """Check if power is stable at 45-55% for 30 sim-seconds.

        Args:
            sim: Simulator instance to check.

        Returns:
            SUCCESS if power stable for 30s, otherwise IN_PROGRESS.
        """
        dt = sim.state.sim_time - self._last_time
        self._last_time = sim.state.sim_time

        power_pct = sim.state.n * 100.0

        if 45.0 <= power_pct <= 55.0:
            self._stable_time += dt
            if self._stable_time >= 30.0:
                return ObjectiveStatus.SUCCESS
        else:
            self._stable_time = 0.0

        return ObjectiveStatus.IN_PROGRESS

    def get_status_text(self) -> str:
        """Return current status text for UI display.

        Returns:
            Status showing current power and stability timer.
        """
        if self._stable_time > 0:
            return f"STABLE: {self._stable_time:.0f}/30 SEC"
        return "TARGET: 45-55% POWER"
