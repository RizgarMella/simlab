"""Xenon Transient scenario: reduce power from 100% to 50% and maintain despite xenon buildup.

The operator starts at full power with equilibrium xenon. They must
reduce power to 45-55% and hold it stable for 60 continuous sim-seconds
despite the xenon transient caused by the power reduction.

Initial conditions: 100% power with equilibrium xenon and iodine.
Throttle fully open (sg_heat_fraction = 1.0). Xenon speed set to 120
to compress the transient to a few minutes of sim-time.

Success: Power between 45-55% for 60 continuous sim-seconds.
Failure: Power exceeds 110% or drops below 5%.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from simlab.scenarios.base import ObjectiveStatus, ScenarioDefinition

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator


class XenonTransient(ScenarioDefinition):
    """Scenario 2: Manage xenon transient during power reduction.

    The operator starts at 100% power with equilibrium xenon and must:
    1. Reduce power to the 45-55% target band
    2. Manage the resulting xenon transient (xenon peaks then decays)
    3. Stabilize power within the band for 60 sim-seconds

    Attributes:
        _stable_time: Accumulated time with power in target band (sim-seconds).
        _last_time: Last sim_time for dt computation.
        _fail_reason: Description of failure condition if triggered.
    """

    def __init__(self) -> None:
        super().__init__(
            name="XENON TRANSIENT",
            description="Reduce power from 100% to 50% and maintain despite xenon transient",
            objective_text="REDUCE TO 50% POWER AND HOLD STABLE FOR 60 SEC",
        )
        self._stable_time: float = 0.0
        self._last_time: float = 0.0
        self._fail_reason: str = ""

    def setup(self, sim: Simulator) -> None:
        """Configure simulator to 100% power with equilibrium xenon.

        Args:
            sim: Simulator instance to configure.
        """
        sim.initialize_at_power(1.0)
        sim.xenon_speed = 120.0
        sim.sg_heat_fraction = 1.0
        self._stable_time = 0.0
        self._last_time = sim.state.sim_time
        self._fail_reason = ""

    def check_objective(self, sim: Simulator) -> ObjectiveStatus:
        """Check power stability and failure conditions.

        Args:
            sim: Simulator instance to check.

        Returns:
            SUCCESS if power stable for 60s, FAILED if limits exceeded,
            otherwise IN_PROGRESS.
        """
        dt = sim.state.sim_time - self._last_time
        self._last_time = sim.state.sim_time

        power = sim.state.n  # Normalized (1.0 = 100%)

        # Failure conditions
        if power > 1.1:
            self._fail_reason = "POWER EXCEEDED 110%"
            return ObjectiveStatus.FAILED
        if power < 0.05:
            self._fail_reason = "POWER DROPPED BELOW 5%"
            return ObjectiveStatus.FAILED

        # Stability check
        power_pct = power * 100.0
        if 45.0 <= power_pct <= 55.0:
            self._stable_time += dt
            if self._stable_time >= 60.0:
                return ObjectiveStatus.SUCCESS
        else:
            self._stable_time = 0.0

        return ObjectiveStatus.IN_PROGRESS

    def get_status_text(self) -> str:
        """Return current status text for UI display.

        Returns:
            Status showing stability timer or failure reason.
        """
        if self._fail_reason:
            return self._fail_reason
        if self._stable_time > 0:
            return f"STABLE: {self._stable_time:.0f}/60 SEC"
        return "TARGET: 45-55% POWER"
