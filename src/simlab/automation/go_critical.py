"""Go-critical automation state machine.

Automates the reactor startup procedure by withdrawing control rods in
adaptive bursts while monitoring reactivity for criticality detection.
The automaton uses existing Simulator APIs only -- it does NOT bypass
physics or directly set rod positions.

State machine phases:
    IDLE          - Waiting for activation
    WITHDRAWING   - Pulling Group 1 rods out in bursts
    PAUSE_MONITOR - Pausing between bursts to let neutron population respond
    CRITICAL      - Criticality achieved (|rho| < tolerance, n > threshold)
    ABORTED       - Operator interrupted or rods fully withdrawn without criticality

The automaton runs one step per main loop iteration (single-threaded,
curses-safe). It can be started, aborted, and queries the simulation
for reactivity breakdown to adapt its behavior.

Exports:
    GoCriticalPhase     - enum of automaton states
    GoCriticalAutomaton - the state machine dataclass
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator


class GoCriticalPhase(Enum):
    """States of the go-critical automation."""

    IDLE = auto()
    WITHDRAWING = auto()
    PAUSE_MONITOR = auto()
    CRITICAL = auto()
    ABORTED = auto()


@dataclass
class GoCriticalAutomaton:
    """Automated go-critical startup procedure.

    Withdraws control rod group 1 in adaptive bursts, pausing between
    bursts to monitor neutron population response. Burst size adapts
    based on proximity to criticality: large bursts when far from critical,
    single steps when close.

    Criticality is detected when |total reactivity| < criticality_tolerance
    and neutron population exceeds min_n_for_critical.

    Attributes:
        phase: Current automaton state.
        pause_remaining: Sim-time countdown remaining during PAUSE_MONITOR (s).
        steps_this_burst: Steps withdrawn in current burst.
        burst_size: Target steps per burst (adapts: 15 -> 5 -> 1).
        last_cps: Last recorded CPS for doubling detection.
        pause_duration: Sim-seconds to pause between rod withdrawal bursts.
        criticality_tolerance: |rho| threshold in dk/k for criticality detection.
        min_n_for_critical: Minimum neutron population to declare critical.
    """

    phase: GoCriticalPhase = GoCriticalPhase.IDLE
    pause_remaining: float = 0.0
    steps_this_burst: int = 0
    burst_size: int = 15
    last_cps: float = 0.0

    # Tuning constants
    pause_duration: float = 3.0
    """Sim-seconds between rod withdrawal bursts."""

    criticality_tolerance: float = 5e-4
    """Criticality detection threshold: |rho| < 50 pcm (dk/k)."""

    min_n_for_critical: float = 1e-6
    """Minimum neutron population to declare criticality."""

    def start(self, event_log: object, sim_time: float) -> None:
        """Activate the go-critical automation.

        Transitions from IDLE to WITHDRAWING and logs initiation.

        Args:
            event_log: EventLog instance with add(time, message) method.
            sim_time: Current simulation time for log timestamp.
        """
        self.phase = GoCriticalPhase.WITHDRAWING
        event_log.add(sim_time, "AUTO: GO CRITICAL INITIATED")

    def abort(self, event_log: object, sim_time: float) -> None:
        """Abort the automation if currently active.

        Only aborts if not already IDLE or CRITICAL.

        Args:
            event_log: EventLog instance with add(time, message) method.
            sim_time: Current simulation time for log timestamp.
        """
        if self.phase not in (GoCriticalPhase.IDLE, GoCriticalPhase.CRITICAL):
            self.phase = GoCriticalPhase.ABORTED
            event_log.add(sim_time, "AUTO: ABORTED BY OPERATOR")

    def step(self, sim: Simulator, wall_dt: float, event_log: object) -> None:
        """Advance the automaton by one frame.

        Called once per main loop iteration. Behavior depends on current phase:

        WITHDRAWING: Withdraw rod1 one step at a time (rate-limited by
            rod physics). After burst_size steps, transition to PAUSE_MONITOR.
            Check criticality after each step.

        PAUSE_MONITOR: Count down pause_remaining using sim time. When
            expired, read reactivity and adapt burst size, then resume
            WITHDRAWING.

        IDLE, CRITICAL, ABORTED: No-op.

        Args:
            sim: Simulator instance to control.
            wall_dt: Wall-clock time since last frame (s).
            event_log: EventLog instance for status messages.
        """
        if self.phase == GoCriticalPhase.WITHDRAWING:
            self._step_withdrawing(sim, wall_dt, event_log)
        elif self.phase == GoCriticalPhase.PAUSE_MONITOR:
            self._step_pause_monitor(sim, wall_dt, event_log)
        # IDLE, CRITICAL, ABORTED: no-op

    def _step_withdrawing(
        self, sim: Simulator, wall_dt: float, event_log: object
    ) -> None:
        """Handle WITHDRAWING phase: withdraw rods and check criticality."""
        # Attempt one rate-limited rod step.
        # Pass sim_dt (wall_dt * time_warp) so automation rod movement
        # scales with time warp -- the automated script operates in sim-time,
        # unlike a human operator who is limited to wall-time keystrokes.
        sim_dt = wall_dt * sim.time_warp
        moved = sim.rod1.step_out(sim_dt)
        if moved:
            self.steps_this_burst += 1

        # Check if burst is complete
        if self.steps_this_burst >= self.burst_size:
            self.phase = GoCriticalPhase.PAUSE_MONITOR
            self.pause_remaining = self.pause_duration

        # Check criticality after each frame
        bd = sim.get_reactivity_breakdown()
        if (
            abs(bd["total"]) < self.criticality_tolerance
            and sim.state.n > self.min_n_for_critical
        ):
            self.phase = GoCriticalPhase.CRITICAL
            event_log.add(sim.state.sim_time, "AUTO: CRITICALITY ACHIEVED")
            return

        # Check if rod1 is fully withdrawn without reaching criticality
        if sim.rod1.position >= sim.rod1.total_steps:
            bd = sim.get_reactivity_breakdown()
            if not (
                abs(bd["total"]) < self.criticality_tolerance
                and sim.state.n > self.min_n_for_critical
            ):
                self.phase = GoCriticalPhase.ABORTED
                event_log.add(
                    sim.state.sim_time,
                    "AUTO: RODS FULLY WITHDRAWN - NOT CRITICAL",
                )

    def _step_pause_monitor(
        self, sim: Simulator, wall_dt: float, event_log: object
    ) -> None:
        """Handle PAUSE_MONITOR phase: wait, then adapt burst size."""
        self.pause_remaining -= wall_dt * sim.time_warp
        if self.pause_remaining <= 0:
            # Read reactivity and adapt burst size
            bd = sim.get_reactivity_breakdown()
            rho_pcm = bd["total"] * 1e5

            if rho_pcm > -200:
                self.burst_size = 1  # Very close -- one step at a time
            elif rho_pcm > -1000:
                self.burst_size = 5  # Getting closer
            else:
                self.burst_size = 15  # Far from critical, bigger steps

            self.steps_this_burst = 0
            self.phase = GoCriticalPhase.WITHDRAWING

    @property
    def is_active(self) -> bool:
        """True if the automaton is actively running (WITHDRAWING or PAUSE_MONITOR)."""
        return self.phase in (
            GoCriticalPhase.WITHDRAWING,
            GoCriticalPhase.PAUSE_MONITOR,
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
    print("Go-Critical Automaton Self-Test")
    print("=" * 60)

    sim = Simulator()
    sim.time_warp = 10  # Speed up for testing
    log = SimpleLog()
    auto = GoCriticalAutomaton()

    # Start the automation
    auto.start(log, sim.state.sim_time)
    print(f"\n  Initial state: n={sim.state.n:.2e}, rod1={sim.rod1.position}/{sim.rod1.total_steps}")

    # Step until criticality or 300 sim-seconds
    wall_dt = 0.05  # 50ms frames
    max_sim_time = 300.0
    last_report = 0.0
    report_interval = 20.0  # Report every 20 sim-seconds

    while auto.is_active and sim.state.sim_time < max_sim_time:
        # Run physics
        sim.step(wall_dt)
        # Run automation
        auto.step(sim, wall_dt, log)

        # Periodic progress report
        if sim.state.sim_time - last_report >= report_interval:
            bd = sim.get_reactivity_breakdown()
            rho_pcm = bd["total"] * 1e5
            print(
                f"  t={sim.state.sim_time:6.1f}s  "
                f"rod1={sim.rod1.position:3d}/{sim.rod1.total_steps}  "
                f"n={sim.state.n:.2e}  "
                f"rho={rho_pcm:+.0f} pcm  "
                f"phase={auto.phase.name}  "
                f"burst={auto.burst_size}"
            )
            last_report = sim.state.sim_time

    # Final state
    print(f"\n  Final state:")
    print(f"    Phase:    {auto.phase.name}")
    print(f"    Sim time: {sim.state.sim_time:.1f} s")
    print(f"    Rod1:     {sim.rod1.position}/{sim.rod1.total_steps}")
    print(f"    n:        {sim.state.n:.4e}")
    bd = sim.get_reactivity_breakdown()
    print(f"    rho:      {bd['total']*1e5:+.1f} pcm")

    # Assertions
    assert auto.phase == GoCriticalPhase.CRITICAL, (
        f"Expected CRITICAL phase, got {auto.phase.name}"
    )
    assert sim.state.n > 1e-4, (
        f"Expected n > 1e-4 after criticality, got {sim.state.n:.2e}"
    )
    assert sim.state.sim_time < max_sim_time, (
        f"Expected criticality within {max_sim_time}s, took {sim.state.sim_time:.1f}s"
    )

    print("\n  All assertions passed!")
    print("=" * 60)
