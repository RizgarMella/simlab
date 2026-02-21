"""Emergency Shutdown scenario: SCRAM the reactor and cool down to safe temperature.

The operator starts at full power and must perform an emergency shutdown:
SCRAM the reactor and reduce the average coolant temperature below 200 C.

Initial conditions: 100% power with equilibrium xenon and iodine.
Throttle fully open (sg_heat_fraction = 1.0).

Success: T_ave < 200 C, reactor scrammed, and n < 0.01 (1% power).
Failure: T_fuel > 1200 C (fuel safety limit) or SCRAM not initiated
within 300 sim-seconds.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from simlab.scenarios.base import ObjectiveStatus, ScenarioDefinition

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator


class EmergencyShutdown(ScenarioDefinition):
    """Scenario 3: Emergency reactor shutdown and cooldown.

    The operator starts at 100% power and must:
    1. SCRAM the reactor (emergency rod insertion)
    2. Wait for power to drop and temperatures to decrease
    3. Achieve T_ave < 200 C with reactor subcritical

    Attributes:
        _start_time: Sim-time when scenario was set up (for time limit).
        _time_limit: Maximum sim-seconds allowed before SCRAM (300s).
        _fail_reason: Description of failure condition if triggered.
    """

    def __init__(self) -> None:
        super().__init__(
            name="EMERGENCY SHUTDOWN",
            description="SCRAM the reactor and cool down to safe temperature",
            objective_text="SCRAM REACTOR AND REDUCE T_AVE BELOW 200 C",
        )
        self._start_time: float = 0.0
        self._time_limit: float = 300.0
        self._fail_reason: str = ""

    def setup(self, sim: Simulator) -> None:
        """Configure simulator to 100% power for emergency shutdown.

        Args:
            sim: Simulator instance to configure.
        """
        sim.initialize_at_power(1.0)
        sim.sg_heat_fraction = 1.0
        self._start_time = sim.state.sim_time
        self._fail_reason = ""

    def check_objective(self, sim: Simulator) -> ObjectiveStatus:
        """Check shutdown progress and safety limits.

        Args:
            sim: Simulator instance to check.

        Returns:
            SUCCESS if T_ave < 200 and reactor scrammed and n < 0.01,
            FAILED if fuel temp exceeds limit or time runs out,
            otherwise IN_PROGRESS.
        """
        T_ave = (sim.state.T_hot + sim.state.T_cold) / 2.0
        is_scrammed = sim.rod1.is_scrammed

        # Fuel safety limit
        if sim.state.T_fuel > 1200.0:
            self._fail_reason = "FUEL TEMPERATURE EXCEEDED 1200 C"
            return ObjectiveStatus.FAILED

        # Time limit: must initiate SCRAM within 300 sim-seconds
        elapsed = sim.state.sim_time - self._start_time
        if elapsed > self._time_limit and not is_scrammed:
            self._fail_reason = "SCRAM NOT INITIATED IN TIME"
            return ObjectiveStatus.FAILED

        # Success: T_ave < 200, reactor scrammed, power < 1%
        if T_ave < 200.0 and is_scrammed and sim.state.n < 0.01:
            return ObjectiveStatus.SUCCESS

        return ObjectiveStatus.IN_PROGRESS

    def get_status_text(self) -> str:
        """Return current status text for UI display.

        Returns:
            Status showing T_ave and SCRAM status.
        """
        if self._fail_reason:
            return self._fail_reason
        return "TARGET: T_AVE < 200 C"
