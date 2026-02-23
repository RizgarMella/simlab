"""Power ascension automation state machine.

Automates the reactor power ramp-up procedure by progressively withdrawing
control rods and adjusting steam generator throttle to reach a target power
level.  The automaton uses existing Simulator APIs only -- it does NOT bypass
physics or directly set rod positions.

State machine phases:
    IDLE        - Waiting for activation
    RAMPING     - Actively adjusting rods/throttle toward target power
    STABILIZING - Near target, fine-tuning for stability
    COMPLETE    - Target achieved and stable for stability_threshold seconds
    ABORTED     - Operator interrupted

The automaton runs one step per main loop iteration (single-threaded,
curses-safe).  It can be started, aborted, and queries the simulation
for power level to adapt its behavior.

Exports:
    PowerAscensionPhase     - enum of automaton states
    PowerAscensionAutomaton - the state machine dataclass
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator


class PowerAscensionPhase(Enum):
    """States of the power ascension automation."""

    IDLE = auto()
    RAMPING = auto()
    STABILIZING = auto()
    COMPLETE = auto()
    ABORTED = auto()


@dataclass
class PowerAscensionAutomaton:
    """Automated power ascension to a target power level.

    Withdraws control rods and adjusts throttle to ramp reactor power
    from current level to a target percentage.  Uses proportional control
    with adaptive rod stepping rate.

    The automaton operates exclusively through existing Simulator APIs:
    rod1.step_out(), rod2.step_out(), rod2.step_in(), sg_heat_fraction.

    Attributes:
        phase: Current automaton state.
        target_power: Target power as fraction (0.0 to 1.0).
        stable_time: Accumulated sim-time within tolerance of target (s).
        stability_threshold: Sim-seconds at target to declare complete.
        power_tolerance: Fraction band around target (+/- 2%).
        throttle_step: Throttle adjustment per frame.
    """

    phase: PowerAscensionPhase = PowerAscensionPhase.IDLE
    target_power: float = 0.5
    stable_time: float = 0.0
    stability_threshold: float = 10.0

    # Tuning constants
    power_tolerance: float = 0.02
    """Power fraction tolerance band around target (+/- 2%)."""

    throttle_step: float = 0.02
    """Throttle adjustment per frame."""

    def start(self, target_power: float, event_log: object, sim_time: float) -> None:
        """Activate power ascension to target.

        Args:
            target_power: Target power as fraction (0.0 to 1.0).
            event_log: EventLog instance with add(time, message) method.
            sim_time: Current simulation time for log timestamp.
        """
        self.target_power = target_power
        self.phase = PowerAscensionPhase.RAMPING
        self.stable_time = 0.0
        event_log.add(sim_time, f"AUTO: POWER ASCENSION TO {target_power * 100:.0f}%")

    def abort(self, event_log: object, sim_time: float) -> None:
        """Abort the automation if currently active.

        Only aborts if in RAMPING or STABILIZING phase.

        Args:
            event_log: EventLog instance with add(time, message) method.
            sim_time: Current simulation time for log timestamp.
        """
        if self.phase in (PowerAscensionPhase.RAMPING, PowerAscensionPhase.STABILIZING):
            self.phase = PowerAscensionPhase.ABORTED
            event_log.add(sim_time, "AUTO: POWER ASCENSION ABORTED")

    def step(self, sim: Simulator, wall_dt: float, event_log: object) -> None:
        """Advance the automaton by one frame.

        Called once per main loop iteration.  Dispatches to the
        appropriate phase handler.

        Args:
            sim: Simulator instance to control.
            wall_dt: Wall-clock time since last frame (s).
            event_log: EventLog instance for status messages.
        """
        if self.phase == PowerAscensionPhase.RAMPING:
            self._step_ramping(sim, wall_dt, event_log)
        elif self.phase == PowerAscensionPhase.STABILIZING:
            self._step_stabilizing(sim, wall_dt, event_log)
        # IDLE, COMPLETE, ABORTED: no-op

    def _step_ramping(
        self, sim: Simulator, wall_dt: float, event_log: object
    ) -> None:
        """Handle RAMPING phase: adjust rods and throttle toward target."""
        current_power = sim.state.n
        error = self.target_power - current_power

        # Adjust throttle proportionally for large errors
        if abs(error) > 0.05:
            if error > 0:
                sim.sg_heat_fraction = min(sim.sg_heat_fraction + self.throttle_step, 1.0)
            else:
                sim.sg_heat_fraction = max(sim.sg_heat_fraction - self.throttle_step, 0.0)

        # Adjust rods based on error magnitude.
        # Pass sim_dt (wall_dt * time_warp) so automation rod movement
        # scales with time warp -- same pattern as go_critical.py.
        sim_dt = wall_dt * sim.time_warp
        if error > 0.01:  # Need more power -- withdraw rods
            sim.rod2.step_out(sim_dt)
            if error > 0.10:  # Far from target -- also withdraw coarse rods
                sim.rod1.step_out(sim_dt)
        elif error < -0.01:  # Too much power -- insert regulating rods
            sim.rod2.step_in(sim_dt)

        # Check if near target -- transition to STABILIZING
        if abs(error) < self.power_tolerance:
            self.phase = PowerAscensionPhase.STABILIZING
            self.stable_time = 0.0

    def _step_stabilizing(
        self, sim: Simulator, wall_dt: float, event_log: object
    ) -> None:
        """Handle STABILIZING phase: fine rod2 adjustments near target."""
        current_power = sim.state.n
        error = self.target_power - current_power
        sim_dt = wall_dt * sim.time_warp

        # If error exceeds tolerance, revert to RAMPING with reset
        if error > self.power_tolerance:
            sim.rod2.step_out(sim_dt)
            self.stable_time = 0.0
            self.phase = PowerAscensionPhase.RAMPING
        elif error < -self.power_tolerance:
            sim.rod2.step_in(sim_dt)
            self.stable_time = 0.0
            self.phase = PowerAscensionPhase.RAMPING
        else:
            # Within tolerance -- accumulate stable time
            self.stable_time += wall_dt * sim.time_warp
            if self.stable_time >= self.stability_threshold:
                self.phase = PowerAscensionPhase.COMPLETE
                event_log.add(
                    sim.state.sim_time,
                    f"AUTO: POWER ASCENSION COMPLETE AT {current_power * 100:.1f}%",
                )

    @property
    def is_active(self) -> bool:
        """True if the automaton is actively running (RAMPING or STABILIZING)."""
        return self.phase in (
            PowerAscensionPhase.RAMPING,
            PowerAscensionPhase.STABILIZING,
        )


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
    print("Power Ascension Automaton Self-Test")
    print("=" * 60)

    sim = Simulator()
    sim.time_warp = 10  # Speed up for testing
    log = SimpleLog()

    # First go critical by withdrawing rod1 manually
    print("\n  Phase 1: Going critical (manual rod withdrawal)...")
    wall_dt = 0.05
    for _ in range(20000):
        sim.step(wall_dt)
        sim_dt = wall_dt * sim.time_warp
        sim.rod1.step_out(sim_dt)
        if sim.state.n > 1e-4:
            break
    print(f"  Reactor critical: n={sim.state.n:.2e}, rod1={sim.rod1.position}/{sim.rod1.total_steps}")

    # Now start power ascension
    target = 0.5
    auto = PowerAscensionAutomaton()
    auto.start(target, log, sim.state.sim_time)
    print(f"\n  Phase 2: Power ascension to {target * 100:.0f}%")

    max_sim_time = sim.state.sim_time + 600.0  # 600 sim-seconds timeout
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
                f"rod1={sim.rod1.position:3d}/{sim.rod1.total_steps}  "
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
    print(f"    Rod1:     {sim.rod1.position}/{sim.rod1.total_steps}")
    print(f"    Rod2:     {sim.rod2.position}/{sim.rod2.total_steps}")

    # Assertions
    assert auto.phase == PowerAscensionPhase.COMPLETE, (
        f"Expected COMPLETE phase, got {auto.phase.name}"
    )
    assert abs(sim.state.n - target) < auto.power_tolerance * 2, (
        f"Expected power near {target}, got {sim.state.n:.4f}"
    )
    assert sim.state.sim_time < max_sim_time, (
        f"Expected completion within timeout, took {sim.state.sim_time:.1f}s"
    )

    print("\n  All assertions passed!")
    print("=" * 60)
