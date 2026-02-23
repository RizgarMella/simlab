"""Automation manager with mutual exclusion.

Owns all three automation scripts (go-critical, power ascension, load follow)
and enforces the constraint that only one can be active at a time.  Starting
a new script automatically aborts any currently active script.

Mutual exclusion semantics:
    - start_go_critical() / start_power_ascension() / start_load_follow()
      each call abort() first, then start the requested script.
    - abort() calls abort() on ALL three scripts (safe because abort()
      is a no-op when the script is not active).
    - abort_if_active() only calls abort if something is currently running
      (for use as a manual interlock -- e.g., when operator presses a rod key).

The manager provides a unified dispatch point for the main loop:
    - step() calls step() on whichever script is active (if/elif chain).
    - is_active is True if any script is running.
    - active_name returns a human-readable name of the active script.

Exports:
    AutomationManager - the manager dataclass
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from simlab.automation.go_critical import GoCriticalAutomaton
from simlab.automation.load_follow import LoadFollowAutomaton
from simlab.automation.power_ascension import PowerAscensionAutomaton

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator


@dataclass
class AutomationManager:
    """Manages all automation scripts with mutual exclusion.

    Only one automation script can be active at a time.  Starting a new
    script aborts any currently active script.  Provides a unified abort
    mechanism for all scripts.

    Attributes:
        go_critical: Go-critical startup automaton.
        power_ascension: Power ascension ramp automaton.
        load_follow: Load-follow tracking automaton.
    """

    go_critical: GoCriticalAutomaton = field(default_factory=GoCriticalAutomaton)
    power_ascension: PowerAscensionAutomaton = field(
        default_factory=PowerAscensionAutomaton
    )
    load_follow: LoadFollowAutomaton = field(default_factory=LoadFollowAutomaton)

    @property
    def is_active(self) -> bool:
        """True if any automation script is currently active."""
        return (
            self.go_critical.is_active
            or self.power_ascension.is_active
            or self.load_follow.is_active
        )

    @property
    def active_name(self) -> str:
        """Name of the currently active script, or empty string if none."""
        if self.go_critical.is_active:
            return "GO CRITICAL"
        if self.power_ascension.is_active:
            return "POWER ASCENSION"
        if self.load_follow.is_active:
            return "LOAD FOLLOW"
        return ""

    def abort(self, event_log: object, sim_time: float) -> None:
        """Abort all automation scripts.

        Safe to call unconditionally -- each script's abort() is a no-op
        when that script is not active.

        Args:
            event_log: EventLog instance with add(time, message) method.
            sim_time: Current simulation time for log timestamp.
        """
        self.go_critical.abort(event_log, sim_time)
        self.power_ascension.abort(event_log, sim_time)
        self.load_follow.abort(event_log, sim_time)

    def abort_if_active(self, event_log: object, sim_time: float) -> None:
        """Abort only if something is currently active.

        Used as a manual interlock: when the operator presses a manual
        control key (rod movement, SCRAM), this aborts any active
        automation first.

        Args:
            event_log: EventLog instance with add(time, message) method.
            sim_time: Current simulation time for log timestamp.
        """
        if self.is_active:
            self.abort(event_log, sim_time)

    def start_go_critical(self, event_log: object, sim_time: float) -> None:
        """Start go-critical automation, aborting any active script first.

        Args:
            event_log: EventLog instance with add(time, message) method.
            sim_time: Current simulation time for log timestamp.
        """
        self.abort(event_log, sim_time)
        self.go_critical.start(event_log, sim_time)

    def start_power_ascension(
        self, target: float, event_log: object, sim_time: float
    ) -> None:
        """Start power ascension, aborting any active script first.

        Args:
            target: Target power as fraction (0.0 to 1.0).
            event_log: EventLog instance with add(time, message) method.
            sim_time: Current simulation time for log timestamp.
        """
        self.abort(event_log, sim_time)
        self.power_ascension.start(target, event_log, sim_time)

    def start_load_follow(
        self, target: float, event_log: object, sim_time: float
    ) -> None:
        """Start load follow, aborting any active script first.

        Args:
            target: Target power as fraction (0.0 to 1.0).
            event_log: EventLog instance with add(time, message) method.
            sim_time: Current simulation time for log timestamp.
        """
        self.abort(event_log, sim_time)
        self.load_follow.start(target, event_log, sim_time)

    def step(self, sim: Simulator, wall_dt: float, event_log: object) -> None:
        """Step whichever automation is active.

        Called once per main loop iteration.  Dispatches to the
        active script's step() method.  If no script is active, no-op.

        Args:
            sim: Simulator instance to control.
            wall_dt: Wall-clock time since last frame (s).
            event_log: EventLog instance for status messages.
        """
        if self.go_critical.is_active:
            self.go_critical.step(sim, wall_dt, event_log)
        elif self.power_ascension.is_active:
            self.power_ascension.step(sim, wall_dt, event_log)
        elif self.load_follow.is_active:
            self.load_follow.step(sim, wall_dt, event_log)


# ---------------------------------------------------------------------------
# Self-test / demonstration
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    class SimpleLog:
        """Minimal event log for self-test."""

        def add(self, sim_time: float, message: str) -> None:
            print(f"  [{sim_time:6.1f}s] {message}")

    print("=" * 60)
    print("AutomationManager Self-Test")
    print("=" * 60)

    log = SimpleLog()
    mgr = AutomationManager()

    # Test 1: Initial state -- nothing active
    print("\n  Test 1: Initial state")
    assert not mgr.is_active, "Expected not active initially"
    assert mgr.active_name == "", f"Expected empty active_name, got '{mgr.active_name}'"
    print("    PASS: not active, active_name is empty")

    # Test 2: Start go-critical
    print("\n  Test 2: Start go-critical")
    mgr.start_go_critical(log, 0.0)
    assert mgr.is_active, "Expected active after starting go-critical"
    assert mgr.active_name == "GO CRITICAL", f"Expected 'GO CRITICAL', got '{mgr.active_name}'"
    print(f"    PASS: active_name = '{mgr.active_name}'")

    # Test 3: Start power ascension (should auto-abort go-critical)
    print("\n  Test 3: Start power ascension (mutual exclusion)")
    mgr.start_power_ascension(0.5, log, 10.0)
    assert mgr.is_active, "Expected active after starting power ascension"
    assert mgr.active_name == "POWER ASCENSION", f"Expected 'POWER ASCENSION', got '{mgr.active_name}'"
    assert not mgr.go_critical.is_active, "Expected go-critical to be aborted"
    print(f"    PASS: go-critical aborted, active_name = '{mgr.active_name}'")

    # Test 4: Start load follow (should auto-abort power ascension)
    print("\n  Test 4: Start load follow (mutual exclusion)")
    mgr.start_load_follow(0.75, log, 20.0)
    assert mgr.is_active, "Expected active after starting load follow"
    assert mgr.active_name == "LOAD FOLLOW", f"Expected 'LOAD FOLLOW', got '{mgr.active_name}'"
    assert not mgr.power_ascension.is_active, "Expected power ascension to be aborted"
    print(f"    PASS: power ascension aborted, active_name = '{mgr.active_name}'")

    # Test 5: Abort all
    print("\n  Test 5: Abort all")
    mgr.abort(log, 30.0)
    assert not mgr.is_active, "Expected not active after abort"
    assert mgr.active_name == "", f"Expected empty active_name, got '{mgr.active_name}'"
    print("    PASS: all aborted, not active")

    # Test 6: abort_if_active (no-op when nothing active)
    print("\n  Test 6: abort_if_active (no-op)")
    mgr.abort_if_active(log, 40.0)  # Should not log anything
    print("    PASS: no-op when nothing active")

    # Test 7: abort_if_active (active)
    print("\n  Test 7: abort_if_active (active)")
    mgr.start_go_critical(log, 50.0)
    mgr.abort_if_active(log, 55.0)
    assert not mgr.is_active, "Expected not active after abort_if_active"
    print("    PASS: aborted via abort_if_active")

    print("\n  All tests passed!")
    print("=" * 60)
