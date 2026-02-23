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

from dataclasses import dataclass
from typing import TYPE_CHECKING

from simlab.scenarios.base import ObjectiveStatus, ScenarioDefinition
from simlab.scenarios.scoring import ScenarioScorer, ScoreEntry, ScoreReport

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

    def create_scorer(self) -> EmergencyScorer:
        """Create an EmergencyScorer for this scenario.

        Returns:
            EmergencyScorer instance with start time from scenario setup.
        """
        return EmergencyScorer(_start_time=self._start_time)

    def get_status_text(self) -> str:
        """Return current status text for UI display.

        Returns:
            Status showing T_ave and SCRAM status.
        """
        if self._fail_reason:
            return self._fail_reason
        return "TARGET: T_AVE < 200 C"


def _linear_score(value: float, best: float, worst: float) -> float:
    """Compute linear interpolation score between best (100) and worst (0).

    Args:
        value: Measured value.
        best: Value that yields score 100.
        worst: Value that yields score 0.

    Returns:
        Score clamped to 0-100.
    """
    if worst == best:
        return 100.0 if value <= best else 0.0
    return max(0.0, min(100.0, 100.0 * (1.0 - (value - best) / (worst - best))))


@dataclass
class EmergencyScorer(ScenarioScorer):
    """Scores the Emergency Shutdown scenario.

    Three categories:
        SCRAM RESPONSE (weight 0.40): Time from start to SCRAM initiation.
            100 if < 10s, 0 if > 120s, linear between.
        COOLDOWN RATE (weight 0.30): Time from SCRAM to T_ave < 200 C.
            100 if < 120s after SCRAM, 0 if > 600s, linear between.
        FUEL TEMP MARGIN (weight 0.30): Maximum T_fuel observed.
            100 if max T_fuel <= 800 C, 0 if >= 1200 C, linear between.

    All timing uses sim_time exclusively. Scorer is a pure observer.
    """

    _start_time: float = 0.0
    _scram_time: float = 0.0
    _detected_scram: bool = False
    _cooldown_time: float = 0.0
    _reached_cooldown: bool = False
    _max_T_fuel: float = 0.0

    def update(self, sim: Simulator, dt: float) -> None:
        """Track SCRAM initiation, cooldown achievement, and max fuel temp.

        Args:
            sim: Simulator instance to observe (read-only).
            dt: Elapsed simulation time this frame (sim-seconds).
        """
        # Track maximum fuel temperature
        if sim.state.T_fuel > self._max_T_fuel:
            self._max_T_fuel = sim.state.T_fuel

        # Detect SCRAM initiation
        if not self._detected_scram and sim.rod1.is_scrammed:
            self._detected_scram = True
            self._scram_time = sim.state.sim_time

        # Track when T_ave drops below 200 C after SCRAM
        if self._detected_scram and not self._reached_cooldown:
            T_ave = (sim.state.T_hot + sim.state.T_cold) / 2.0
            if T_ave < 200.0:
                self._reached_cooldown = True
                self._cooldown_time = sim.state.sim_time

    def finalize(self, sim: Simulator) -> ScoreReport:
        """Compute final scores for all three categories.

        Args:
            sim: Simulator instance at completion time.

        Returns:
            ScoreReport with SCRAM RESPONSE, COOLDOWN RATE, FUEL TEMP MARGIN entries.
        """
        entries: list[ScoreEntry] = []

        # SCRAM response: 100 if < 10s from start, 0 if > 120s
        if self._detected_scram:
            elapsed = self._scram_time - self._start_time
            score = _linear_score(elapsed, 10.0, 120.0)
            detail = f"{elapsed:.0f}s"
        else:
            score = 0.0
            detail = "N/A"
        entries.append(ScoreEntry("SCRAM RESPONSE", score, 0.40, detail))

        # Cooldown rate: 100 if T_ave < 200 within 120s after SCRAM, 0 if > 600s
        if self._detected_scram and self._reached_cooldown:
            elapsed = self._cooldown_time - self._scram_time
            score = _linear_score(elapsed, 120.0, 600.0)
            detail = f"{elapsed:.0f}s"
        else:
            score = 0.0
            detail = "N/A"
        entries.append(ScoreEntry("COOLDOWN RATE", score, 0.30, detail))

        # Fuel temp margin: 100 if max T_fuel <= 800, 0 if >= 1200
        score = _linear_score(self._max_T_fuel, 800.0, 1200.0)
        entries.append(
            ScoreEntry("FUEL TEMP MARGIN", score, 0.30, f"MAX {self._max_T_fuel:.0f} C")
        )

        return ScoreReport(entries=entries)
