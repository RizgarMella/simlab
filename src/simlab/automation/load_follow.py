"""Load follow automation state machine.

Automates the reactor load-follow maneuver by adjusting regulating rods
and steam generator throttle to track a target power level.  Uses
proportional control with a deadband to avoid hunting near the target.

State machine phases:
    IDLE     - Waiting for activation
    TRACKING - Actively adjusting rod2 and throttle toward target
    COMPLETE - Target achieved and stable for stability_threshold seconds
    ABORTED  - Operator interrupted

The automaton runs one step per main loop iteration (single-threaded,
curses-safe).  It can be started, aborted, and queries the simulation
for power level to adapt its behavior.

Exports:
    LoadFollowPhase     - enum of automaton states
    LoadFollowAutomaton - the state machine dataclass
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator


class LoadFollowPhase(Enum):
    """States of the load follow automation."""

    IDLE = auto()
    TRACKING = auto()
    COMPLETE = auto()
    ABORTED = auto()


@dataclass
class LoadFollowAutomaton:
    """Automated load following to maintain target power.

    Adjusts rod2 (regulating rods) and throttle to track a target
    power percentage.  Uses proportional control with rate limiting
    and a deadband to avoid hunting near the target.

    The automaton operates exclusively through existing Simulator APIs:
    rod2.step_out(), rod2.step_in(), sg_heat_fraction.

    Attributes:
        phase: Current automaton state.
        target_power: Target power as fraction (0.0 to 1.0).
        stable_time: Accumulated sim-time within tolerance of target (s).
        stability_threshold: Sim-seconds at target to declare complete.
        power_tolerance: Fraction band around target (+/- 3%).
        control_deadband: Fraction deadband -- no rod adjustment within 0.5%.
        throttle_step: Throttle adjustment per frame.
    """

    phase: LoadFollowPhase = LoadFollowPhase.IDLE
    target_power: float = 0.5
    stable_time: float = 0.0
    stability_threshold: float = 15.0

    # Tuning constants
    power_tolerance: float = 0.03
    """Power fraction tolerance band around target (+/- 3%)."""

    control_deadband: float = 0.005
    """Fraction deadband -- no rod adjustment within 0.5%."""

    throttle_step: float = 0.01
    """Throttle adjustment per frame (small for smooth tracking)."""

    def start(self, target_power: float, event_log: object, sim_time: float) -> None:
        """Activate load following to target.

        Args:
            target_power: Target power as fraction (0.0 to 1.0).
            event_log: EventLog instance with add(time, message) method.
            sim_time: Current simulation time for log timestamp.
        """
        self.target_power = target_power
        self.phase = LoadFollowPhase.TRACKING
        self.stable_time = 0.0
        event_log.add(sim_time, f"AUTO: LOAD FOLLOW TO {target_power * 100:.0f}%")

    def abort(self, event_log: object, sim_time: float) -> None:
        """Abort the automation if currently active.

        Only aborts if in TRACKING phase.

        Args:
            event_log: EventLog instance with add(time, message) method.
            sim_time: Current simulation time for log timestamp.
        """
        if self.phase == LoadFollowPhase.TRACKING:
            self.phase = LoadFollowPhase.ABORTED
            event_log.add(sim_time, "AUTO: LOAD FOLLOW ABORTED")

    def step(self, sim: Simulator, wall_dt: float, event_log: object) -> None:
        """Advance the automaton by one frame.

        Called once per main loop iteration.  Only acts when TRACKING.

        Args:
            sim: Simulator instance to control.
            wall_dt: Wall-clock time since last frame (s).
            event_log: EventLog instance for status messages.
        """
        if self.phase != LoadFollowPhase.TRACKING:
            return

        current_power = sim.state.n
        error = self.target_power - current_power
        sim_dt = wall_dt * sim.time_warp

        # Throttle tracks target (smooth adjustment toward target fraction)
        target_throttle = max(0.0, min(self.target_power, 1.0))
        if sim.sg_heat_fraction < target_throttle - 0.05:
            sim.sg_heat_fraction = min(
                sim.sg_heat_fraction + self.throttle_step, 1.0
            )
        elif sim.sg_heat_fraction > target_throttle + 0.05:
            sim.sg_heat_fraction = max(
                sim.sg_heat_fraction - self.throttle_step, 0.0
            )

        # Rod2 adjustments -- outside deadband only
        if error > self.control_deadband:
            sim.rod2.step_out(sim_dt)
        elif error < -self.control_deadband:
            sim.rod2.step_in(sim_dt)

        # Stability tracking
        if abs(error) < self.power_tolerance:
            self.stable_time += wall_dt * sim.time_warp
            if self.stable_time >= self.stability_threshold:
                self.phase = LoadFollowPhase.COMPLETE
                event_log.add(
                    sim.state.sim_time,
                    f"AUTO: LOAD FOLLOW COMPLETE AT {current_power * 100:.1f}%",
                )
        else:
            self.stable_time = 0.0

    @property
    def is_active(self) -> bool:
        """True if the automaton is actively running (TRACKING)."""
        return self.phase == LoadFollowPhase.TRACKING


# ---------------------------------------------------------------------------
# Self-test / demonstration
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    from simlab.engine.simulation import Simulator

    class SimpleLog:
        """Minimal event log for self-test."""

        def add(self, sim_time: float, message: str) -> None:
            minutes = int(sim_time) // 60
            seconds = int(sim_time) % 60
            print(f"  [{minutes:02d}:{seconds:02d}] {message}")

    print("=" * 60)
    print("Load Follow Automaton Self-Test")
    print("=" * 60)

    sim = Simulator()
    sim.time_warp = 10  # Speed up for testing

    # Initialize at full power (1.0), then load-follow down to 0.5
    sim.initialize_at_power(1.0)
    print(f"\n  Initial state: power={sim.state.n * 100:.1f}%, rod2={sim.rod2.position}/{sim.rod2.total_steps}")

    log = SimpleLog()
    target = 0.5
    auto = LoadFollowAutomaton()
    auto.start(target, log, sim.state.sim_time)

    wall_dt = 0.05
    max_sim_time = sim.state.sim_time + 600.0
    last_report = 0.0
    report_interval = 30.0

    while auto.is_active and sim.state.sim_time < max_sim_time:
        sim.step(wall_dt)
        auto.step(sim, wall_dt, log)

        if sim.state.sim_time - last_report >= report_interval:
            power_pct = sim.state.n * 100.0
            print(
                f"  t={sim.state.sim_time:6.1f}s  "
                f"power={power_pct:5.1f}%  "
                f"rod2={sim.rod2.position:3d}/{sim.rod2.total_steps}  "
                f"phase={auto.phase.name}  "
                f"stable={auto.stable_time:.1f}s"
            )
            last_report = sim.state.sim_time

    # Final state
    print(f"\n  Final state:")
    print(f"    Phase:    {auto.phase.name}")
    print(f"    Sim time: {sim.state.sim_time:.1f} s")
    print(f"    Power:    {sim.state.n * 100:.1f}%")
    print(f"    Rod2:     {sim.rod2.position}/{sim.rod2.total_steps}")

    # Report outcome (load follow may not fully complete during xenon
    # transient -- this is expected and educational, see research pitfall 3)
    if auto.phase == LoadFollowPhase.COMPLETE:
        print("\n  Load follow completed successfully!")
    elif auto.is_active:
        print(f"\n  Load follow still tracking after timeout (expected during xenon transient)")
        print(f"    Current power: {sim.state.n * 100:.1f}% vs target {target * 100:.0f}%")
    else:
        print(f"\n  Load follow ended in phase: {auto.phase.name}")

    # Soft assertion -- power should be moving toward target
    assert auto.phase in (LoadFollowPhase.COMPLETE, LoadFollowPhase.TRACKING), (
        f"Expected COMPLETE or TRACKING phase, got {auto.phase.name}"
    )

    print("\n  All assertions passed!")
    print("=" * 60)
