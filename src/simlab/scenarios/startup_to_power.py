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

from dataclasses import dataclass
from typing import TYPE_CHECKING

from simlab.scenarios.base import ObjectiveStatus, ScenarioDefinition
from simlab.scenarios.scoring import ScenarioScorer, ScoreEntry, ScoreReport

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

    def create_scorer(self) -> StartupScorer:
        """Create a StartupScorer for this scenario.

        Returns:
            StartupScorer instance with start time from scenario setup.
        """
        return StartupScorer(_start_time=self._last_time)

    def get_status_text(self) -> str:
        """Return current status text for UI display.

        Returns:
            Status showing current power and stability timer.
        """
        if self._stable_time > 0:
            return f"STABLE: {self._stable_time:.0f}/30 SEC"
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
class StartupScorer(ScenarioScorer):
    """Scores the Startup to Power scenario.

    Three categories:
        TIME TO CRITICAL (weight 0.30): How quickly power first crosses 1%.
            100 if < 120s, 0 if > 600s, linear between.
        POWER CONTROL (weight 0.35): Maximum power reached.
            100 if max <= 60%, 0 if max >= 80%, linear between.
        STABILITY (weight 0.35): How quickly 45-55% target band is entered.
            100 if < 180s total, 0 if > 600s, linear between.

    All timing uses sim_time exclusively. Scorer is a pure observer.
    """

    _start_time: float = 0.0
    _critical_time: float = 0.0
    _reached_critical: bool = False
    _max_power: float = 0.0
    _target_reached_time: float = 0.0
    _reached_target: bool = False

    def update(self, sim: Simulator, dt: float) -> None:
        """Track criticality crossing, max power, and target band entry.

        Args:
            sim: Simulator instance to observe (read-only).
            dt: Elapsed simulation time this frame (sim-seconds).
        """
        power = sim.state.n

        # Track when criticality is first achieved (power > 1%)
        if not self._reached_critical and power > 0.01:
            self._reached_critical = True
            self._critical_time = sim.state.sim_time

        # Track maximum power
        if power > self._max_power:
            self._max_power = power

        # Track when target band (45-55%) first entered
        if not self._reached_target and 0.45 <= power <= 0.55:
            self._reached_target = True
            self._target_reached_time = sim.state.sim_time

    def finalize(self, sim: Simulator) -> ScoreReport:
        """Compute final scores for all three categories.

        Args:
            sim: Simulator instance at completion time.

        Returns:
            ScoreReport with TIME TO CRITICAL, POWER CONTROL, STABILITY entries.
        """
        entries: list[ScoreEntry] = []

        # Time to critical: 100 if < 120s, 0 if > 600s
        if self._reached_critical:
            elapsed = self._critical_time - self._start_time
            score = _linear_score(elapsed, 120.0, 600.0)
            detail = f"{elapsed:.0f}s"
        else:
            score = 0.0
            detail = "N/A"
        entries.append(ScoreEntry("TIME TO CRITICAL", score, 0.30, detail))

        # Power control: 100 if max <= 60%, 0 if max >= 80%
        max_pct = self._max_power * 100.0
        score = _linear_score(max_pct, 60.0, 80.0)
        entries.append(ScoreEntry("POWER CONTROL", score, 0.35, f"MAX {max_pct:.1f}%"))

        # Stability: 100 if target band reached < 180s, 0 if > 600s
        if self._reached_target:
            elapsed = self._target_reached_time - self._start_time
            score = _linear_score(elapsed, 180.0, 600.0)
            detail = f"{elapsed:.0f}s"
        else:
            score = 0.0
            detail = "N/A"
        entries.append(ScoreEntry("STABILITY", score, 0.35, detail))

        return ScoreReport(entries=entries)
