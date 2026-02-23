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

from dataclasses import dataclass
from typing import TYPE_CHECKING

from simlab.scenarios.base import ObjectiveStatus, ScenarioDefinition
from simlab.scenarios.scoring import ScenarioScorer, ScoreEntry, ScoreReport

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

    def create_scorer(self) -> XenonScorer:
        """Create a XenonScorer for this scenario.

        Returns:
            XenonScorer instance with start time from scenario setup.
        """
        return XenonScorer(_start_time=self._last_time)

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
class XenonScorer(ScenarioScorer):
    """Scores the Xenon Transient scenario.

    Three categories:
        POWER EXCURSION (weight 0.35): Minimum power after initial reduction.
            100 if min >= 40%, 0 if min <= 10%, linear between.
            Lower minimum = worse control during xenon peak.
        ROD MANIPULATION (weight 0.30): Total rod2 position changes observed.
            100 if <= 20 changes, 0 if >= 100, linear between.
            Fewer steps = smoother operator technique.
        STABILITY (weight 0.35): Time to reach 45-55% target band after transient.
            100 if < 300s, 0 if > 900s, linear between.

    All timing uses sim_time exclusively. Scorer is a pure observer.
    """

    _start_time: float = 0.0
    _min_power: float = 1.0
    _min_power_tracking: bool = False  # Start tracking after initial 10s
    _rod2_last_position: float = -1.0  # Sentinel for first frame
    _rod2_changes: int = 0
    _target_reached_time: float = 0.0
    _reached_target: bool = False
    _elapsed_since_start: float = 0.0

    def update(self, sim: Simulator, dt: float) -> None:
        """Track min power, rod2 changes, and target band entry.

        Args:
            sim: Simulator instance to observe (read-only).
            dt: Elapsed simulation time this frame (sim-seconds).
        """
        power = sim.state.n
        self._elapsed_since_start = sim.state.sim_time - self._start_time

        # Track min power (only after initial 10s to avoid counting the
        # intentional power reduction from the operator)
        if self._elapsed_since_start > 10.0:
            if not self._min_power_tracking:
                self._min_power_tracking = True
                self._min_power = power
            elif power < self._min_power:
                self._min_power = power

        # Track rod2 position changes
        rod2_pos = sim.rod2.position
        if self._rod2_last_position < 0:
            # First frame: initialize without counting
            self._rod2_last_position = rod2_pos
        elif rod2_pos != self._rod2_last_position:
            self._rod2_changes += 1
            self._rod2_last_position = rod2_pos

        # Track when target band (45-55%) first achieved
        if not self._reached_target and 0.45 <= power <= 0.55:
            self._reached_target = True
            self._target_reached_time = sim.state.sim_time

    def finalize(self, sim: Simulator) -> ScoreReport:
        """Compute final scores for all three categories.

        Args:
            sim: Simulator instance at completion time.

        Returns:
            ScoreReport with POWER EXCURSION, ROD MANIPULATION, STABILITY entries.
        """
        entries: list[ScoreEntry] = []

        # Power excursion: 100 if min >= 40%, 0 if min <= 10%
        min_pct = self._min_power * 100.0
        # Note: higher min is better, so best=40, worst=10 reversed
        score = _linear_score(min_pct, 40.0, 10.0)
        entries.append(
            ScoreEntry("POWER EXCURSION", score, 0.35, f"MIN {min_pct:.1f}%")
        )

        # Rod manipulation: 100 if <= 20, 0 if >= 100
        score = _linear_score(float(self._rod2_changes), 20.0, 100.0)
        entries.append(
            ScoreEntry("ROD MANIPULATION", score, 0.30, f"{self._rod2_changes} STEPS")
        )

        # Stability: 100 if target reached < 300s, 0 if > 900s
        if self._reached_target:
            elapsed = self._target_reached_time - self._start_time
            score = _linear_score(elapsed, 300.0, 900.0)
            detail = f"{elapsed:.0f}s"
        else:
            score = 0.0
            detail = "N/A"
        entries.append(ScoreEntry("STABILITY", score, 0.35, detail))

        return ScoreReport(entries=entries)
