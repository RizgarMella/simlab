# Phase 11: Automation and Evaluation - Research

**Researched:** 2026-02-23
**Domain:** Automation state machines (power ascension, load follow) with manager mutual exclusion; scenario scoring framework with per-category and aggregate metrics
**Confidence:** HIGH

## Summary

Phase 11 adds two functionally independent systems to SimLab: an automation framework with power ascension and load follow scripts, and a scenario scoring/evaluation system. Both systems build on well-established patterns already in the codebase.

The **automation system** extends the existing `GoCriticalAutomaton` pattern in `automation/go_critical.py`. The go-critical automaton is already a dataclass-based state machine that operates through the Simulator's public API (rod stepping, throttle, etc.) and runs one step per main loop iteration (single-threaded, curses-safe). Phase 11 adds two new automation scripts (power ascension and load follow) and an `AutomationManager` class that enforces mutual exclusion (AUTO-03: only one automation active at a time). The manager also provides a unified abort mechanism (AUTO-04). The key architectural insight is that all three automatons (go-critical, power ascension, load follow) share an identical interface pattern: `start()`, `abort()`, `step(sim, wall_dt, event_log)`, and an `is_active` property. The AutomationManager wraps these behind a single dispatch point, ensuring mutual exclusion and providing the abort-any-active capability required by AUTO-04.

The **scoring/evaluation system** is the project's first use of the "read-only observer" pattern (established in Phase 10 for alarms) applied to scenario assessment. Each scenario defines scoring criteria that are evaluated each frame during execution. The scorer reads reactor state but never modifies it -- same immutable snapshot approach as the alarm system. The three existing scenarios (Startup, Xenon Transient, Emergency Shutdown) each get scoring criteria tailored to their educational objectives: time-to-criticality and power stability for Startup; reactivity control smoothness and overshoot avoidance for Xenon Transient; SCRAM response time and cooldown management for Emergency Shutdown. Scores are computed per-category and summed to a total, displayed on scenario completion.

Both systems are **pure additions** -- neither modifies the ODE system, control rod physics, or thermal model. Automation operates through existing Simulator methods. Scoring observes existing state. This makes Phase 11 structurally simpler than Phase 9 (which modified the ODE vector) or Phase 10 (which added auxiliary state).

**Primary recommendation:** Build the AutomationManager and shared automation interface first (refactoring the existing go-critical to conform), then power ascension and load follow scripts, then the scoring framework with per-scenario criteria, and finally the terminal integration (display, key bindings, completion screen). Test each automation script independently before integrating with the manager.

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| AUTO-01 | Operator can initiate power ascension automation to ramp reactor to a target power level | New `PowerAscensionAutomaton` state machine: controls rod1/rod2 withdrawal and throttle adjustment to reach target power; uses existing `sim.rod1.step_out()`, `sim.rod2.step_out()`, and `sim.sg_heat_fraction` APIs; adaptive rate based on proximity to target (fast ramp far away, fine control near target); key binding to initiate with target prompt or fixed target |
| AUTO-02 | Operator can initiate load follow to adjust power to a target percentage via rods and throttle | New `LoadFollowAutomaton` state machine: adjusts rod2 position and throttle to track target power percentage; uses feedback loop comparing current power to target; operates through existing Simulator API (rod stepping + throttle); key binding to initiate |
| AUTO-03 | AutomationManager enforces mutual exclusion (only one automation script active at a time) | `AutomationManager` class holds references to all three automatons (go-critical, power ascension, load follow); `start(script_name)` aborts any active script before starting the new one; `is_active` property delegates to whichever is running; single `step()` dispatches to active script |
| AUTO-04 | Operator can abort any active automation at any time | `AutomationManager.abort()` calls `abort()` on whichever script is currently active; key binding (existing G key or new key) triggers abort; manual rod/throttle/SCRAM keys also trigger abort (same interlock pattern as existing go-critical) |
| EVAL-01 | Each scenario mission tracks multi-metric performance scores during execution | New `ScenarioScorer` base class with `update(sim, dt)` called each frame; accumulates per-category scores based on time-weighted metrics (power stability, temperature control, response time, etc.); each scenario subclass defines its own scoring categories and criteria |
| EVAL-02 | Score summary displays per-category and total scores on scenario completion | On `ObjectiveStatus.SUCCESS` or `FAILED`, the scenario's scorer produces a `ScoreReport` with category names, individual scores (0-100), and weighted total; displayed in event log or dedicated completion screen; formatted for 80-column terminal |
| EVAL-03 | All 3 existing scenarios (Startup, Xenon Transient, Emergency Shutdown) have scoring criteria | `StartupScorer`: time-to-critical, power overshoot, stability time; `XenonScorer`: power excursion magnitude, rod manipulation count, stability achievement; `EmergencyScorer`: SCRAM response time, cooldown rate, fuel temperature margin |
</phase_requirements>

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python stdlib | 3.10+ | All Phase 11 implementation | Zero-dependency runtime is a project architectural constraint |
| `dataclasses` | stdlib | AutomationManager, PowerAscensionAutomaton, LoadFollowAutomaton, ScenarioScorer, ScoreReport | Consistent with project pattern (all domain objects use dataclasses) |
| `enum` | stdlib | AutomationPhase enums for each script, ScoreCategory enum | Consistent with project pattern (GoCriticalPhase, ObjectiveStatus, AlarmSeverity) |
| curses / windows-curses | stdlib / 0.2.x | Completion score display, automation status in header | Existing display module extended |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| `typing.NamedTuple` | stdlib | ScoreReport immutable result | Same pattern as ReactorSnapshot -- scores are read-only results |
| `collections.deque` | stdlib | Score history tracking during scenario | If time-windowed averaging needed for scoring |
| `time` | stdlib | Already used in main loop | No new usage |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Separate automaton classes | Single generic automaton with strategy pattern | Separate classes are simpler, match existing GoCriticalAutomaton pattern, and allow each script to have unique states/tuning |
| AutomationManager as wrapper | Enum-based dispatch in app.py | Manager encapsulates mutual exclusion logic; keeping it in app.py would bloat the main loop |
| Per-scenario scorer subclasses | Generic configurable scorer with YAML/JSON criteria | Code-as-configuration is the established project pattern (scenarios are Python classes, not data files); keeps scoring logic co-located with scenario logic |
| Score display in event log | Dedicated popup/overlay curses window | Event log is simpler, fits within existing layout, and avoids curses overlay complexity; a multi-line score report in the event log is sufficient |

**Installation:**
```bash
# No new dependencies -- Phase 11 uses only stdlib
```

## Architecture Patterns

### Recommended Project Structure Changes

```
src/simlab/
  automation/
    __init__.py              # MODIFIED: export AutomationManager + new automatons
    go_critical.py           # UNCHANGED (or minor: add conform to shared interface)
    power_ascension.py       # NEW: PowerAscensionAutomaton state machine
    load_follow.py           # NEW: LoadFollowAutomaton state machine
    manager.py               # NEW: AutomationManager with mutual exclusion
  scenarios/
    base.py                  # MODIFIED: add scorer hook to ScenarioDefinition
    startup_to_power.py      # MODIFIED: add StartupScorer
    xenon_transient.py       # MODIFIED: add XenonScorer
    emergency_shutdown.py    # MODIFIED: add EmergencyScorer
    scoring.py               # NEW: ScenarioScorer base, ScoreReport, ScoreCategory
  terminal/
    app.py                   # MODIFIED: integrate AutomationManager, scorer updates,
                             #   completion score display
    input_handler.py         # MODIFIED: new key bindings for automation scripts,
                             #   abort routing through AutomationManager
    display.py               # MODIFIED: automation status in header, score display
```

### Pattern 1: Automation State Machine (extends existing GoCriticalAutomaton pattern)

**What:** Dataclass-based state machine that operates through the Simulator's public API. Runs one step per main loop iteration (single-threaded, curses-safe). Each automaton has `start()`, `abort()`, `step(sim, wall_dt, event_log)`, and `is_active`.
**When to use:** For any automated reactor operation that sequences multiple control actions over time.
**Source:** Direct extension of `src/simlab/automation/go_critical.py`.

```python
# automation/power_ascension.py

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator


class PowerAscensionPhase(Enum):
    """States of the power ascension automation."""
    IDLE = auto()
    RAMPING = auto()          # Actively adjusting rods/throttle toward target
    STABILIZING = auto()      # Near target, fine-tuning for stability
    COMPLETE = auto()         # Target achieved and stable
    ABORTED = auto()          # Operator interrupted


@dataclass
class PowerAscensionAutomaton:
    """Automated power ascension to a target power level.

    Withdraws rods and adjusts throttle to ramp reactor power from
    current level to a target percentage. Uses proportional control
    with adaptive rod stepping rate.

    The automaton operates exclusively through existing Simulator APIs:
    rod1.step_out(), rod2.step_out(), sg_heat_fraction adjustments.
    """

    phase: PowerAscensionPhase = PowerAscensionPhase.IDLE
    target_power: float = 0.5       # Target as fraction (0.0 to 1.0)
    stable_time: float = 0.0        # Accumulated time within tolerance of target
    stability_threshold: float = 10.0  # Seconds at target to declare complete

    # Tuning
    power_tolerance: float = 0.02   # +/- 2% band around target
    throttle_step: float = 0.02     # Throttle adjustment per frame

    def start(self, target_power: float, event_log: object, sim_time: float) -> None:
        """Activate power ascension to target."""
        self.target_power = target_power
        self.phase = PowerAscensionPhase.RAMPING
        self.stable_time = 0.0
        event_log.add(sim_time, f"AUTO: POWER ASCENSION TO {target_power * 100:.0f}%")

    def abort(self, event_log: object, sim_time: float) -> None:
        """Abort if currently active."""
        if self.phase in (PowerAscensionPhase.RAMPING, PowerAscensionPhase.STABILIZING):
            self.phase = PowerAscensionPhase.ABORTED
            event_log.add(sim_time, "AUTO: POWER ASCENSION ABORTED")

    def step(self, sim: "Simulator", wall_dt: float, event_log: object) -> None:
        """Advance one frame."""
        if self.phase == PowerAscensionPhase.RAMPING:
            self._step_ramping(sim, wall_dt, event_log)
        elif self.phase == PowerAscensionPhase.STABILIZING:
            self._step_stabilizing(sim, wall_dt, event_log)

    def _step_ramping(self, sim: "Simulator", wall_dt: float, event_log: object) -> None:
        """Ramp power toward target by adjusting rods and throttle."""
        current_power = sim.state.n
        error = self.target_power - current_power

        # Adjust throttle proportionally
        if abs(error) > 0.05:
            # Large error: coarse throttle adjustment
            if error > 0:
                sim.sg_heat_fraction = min(sim.sg_heat_fraction + self.throttle_step, 1.0)
            else:
                sim.sg_heat_fraction = max(sim.sg_heat_fraction - self.throttle_step, 0.0)

        # Adjust rods based on error magnitude
        sim_dt = wall_dt * sim.time_warp
        if error > 0.01:  # Need more power
            sim.rod2.step_out(sim_dt)
            if error > 0.10:
                sim.rod1.step_out(sim_dt)
        elif error < -0.01:  # Need less power
            sim.rod2.step_in(sim_dt)

        # Check if near target
        if abs(error) < self.power_tolerance:
            self.phase = PowerAscensionPhase.STABILIZING
            self.stable_time = 0.0

    def _step_stabilizing(self, sim: "Simulator", wall_dt: float, event_log: object) -> None:
        """Fine-tune near target and check for stable completion."""
        current_power = sim.state.n
        error = self.target_power - current_power
        sim_dt = wall_dt * sim.time_warp

        # Fine rod adjustments
        if error > self.power_tolerance:
            sim.rod2.step_out(sim_dt)
            self.stable_time = 0.0
            self.phase = PowerAscensionPhase.RAMPING
        elif error < -self.power_tolerance:
            sim.rod2.step_in(sim_dt)
            self.stable_time = 0.0
            self.phase = PowerAscensionPhase.RAMPING
        else:
            self.stable_time += wall_dt * sim.time_warp
            if self.stable_time >= self.stability_threshold:
                self.phase = PowerAscensionPhase.COMPLETE
                event_log.add(sim.state.sim_time,
                    f"AUTO: POWER ASCENSION COMPLETE AT {current_power * 100:.1f}%")

    @property
    def is_active(self) -> bool:
        """True if actively running."""
        return self.phase in (
            PowerAscensionPhase.RAMPING,
            PowerAscensionPhase.STABILIZING,
        )
```

### Pattern 2: AutomationManager with Mutual Exclusion

**What:** A manager class that owns all automation scripts and enforces the constraint that only one can be active at a time (AUTO-03). Provides a single `abort()` method that stops whatever is running (AUTO-04).
**When to use:** When multiple automation scripts exist and only one can operate at a time.
**Source:** New pattern for this project, but follows single-responsibility principle.

```python
# automation/manager.py

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator
    from simlab.terminal.event_log import EventLog

from simlab.automation.go_critical import GoCriticalAutomaton
from simlab.automation.power_ascension import PowerAscensionAutomaton
from simlab.automation.load_follow import LoadFollowAutomaton


@dataclass
class AutomationManager:
    """Manages all automation scripts with mutual exclusion.

    Only one automation script can be active at a time. Starting a new
    script aborts any currently active script. Provides a unified abort
    mechanism for all scripts.

    Attributes:
        go_critical: Go-critical startup automaton.
        power_ascension: Power ascension ramp automaton.
        load_follow: Load-follow tracking automaton.
    """

    go_critical: GoCriticalAutomaton = field(default_factory=GoCriticalAutomaton)
    power_ascension: PowerAscensionAutomaton = field(default_factory=PowerAscensionAutomaton)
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
        """Name of the currently active script, or empty string."""
        if self.go_critical.is_active:
            return "GO CRITICAL"
        if self.power_ascension.is_active:
            return "POWER ASCENSION"
        if self.load_follow.is_active:
            return "LOAD FOLLOW"
        return ""

    def abort(self, event_log: object, sim_time: float) -> None:
        """Abort whichever automation is currently active."""
        if self.go_critical.is_active:
            self.go_critical.abort(event_log, sim_time)
        if self.power_ascension.is_active:
            self.power_ascension.abort(event_log, sim_time)
        if self.load_follow.is_active:
            self.load_follow.abort(event_log, sim_time)

    def abort_if_active(self, event_log: object, sim_time: float) -> None:
        """Abort only if something is active (for manual interlock)."""
        if self.is_active:
            self.abort(event_log, sim_time)

    def start_go_critical(self, event_log: object, sim_time: float) -> None:
        """Start go-critical, aborting any active script first."""
        self.abort(event_log, sim_time)
        self.go_critical.start(event_log, sim_time)

    def start_power_ascension(
        self, target: float, event_log: object, sim_time: float
    ) -> None:
        """Start power ascension, aborting any active script first."""
        self.abort(event_log, sim_time)
        self.power_ascension.start(target, event_log, sim_time)

    def start_load_follow(
        self, target: float, event_log: object, sim_time: float
    ) -> None:
        """Start load follow, aborting any active script first."""
        self.abort(event_log, sim_time)
        self.load_follow.start(target, event_log, sim_time)

    def step(self, sim: "Simulator", wall_dt: float, event_log: object) -> None:
        """Step whichever automation is active."""
        if self.go_critical.is_active:
            self.go_critical.step(sim, wall_dt, event_log)
        elif self.power_ascension.is_active:
            self.power_ascension.step(sim, wall_dt, event_log)
        elif self.load_follow.is_active:
            self.load_follow.step(sim, wall_dt, event_log)
```

### Pattern 3: Scenario Scoring (Read-Only Observer)

**What:** A scorer that observes reactor state each frame and accumulates performance metrics. Follows the same pure-observer pattern as the alarm system: reads state, never writes.
**When to use:** For evaluating operator performance during scenario execution.
**Source:** New pattern, but structurally identical to alarm system's read-only approach.

```python
# scenarios/scoring.py

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator


class ScoreEntry(NamedTuple):
    """A single scoring category result."""
    category: str
    score: float        # 0-100
    weight: float       # 0.0-1.0
    detail: str         # Human-readable explanation


@dataclass
class ScoreReport:
    """Final score report after scenario completion."""
    entries: list[ScoreEntry] = field(default_factory=list)

    @property
    def total(self) -> float:
        """Weighted total score (0-100)."""
        if not self.entries:
            return 0.0
        total_weight = sum(e.weight for e in self.entries)
        if total_weight == 0:
            return 0.0
        return sum(e.score * e.weight for e in self.entries) / total_weight

    def format_lines(self) -> list[str]:
        """Format score report for display in event log."""
        lines = ["--- PERFORMANCE SCORE ---"]
        for entry in self.entries:
            lines.append(f"  {entry.category:<20s} {entry.score:5.1f} / 100  {entry.detail}")
        lines.append(f"  {'TOTAL':<20s} {self.total:5.1f} / 100")
        lines.append("-" * 40)
        return lines


class ScenarioScorer:
    """Base class for per-scenario scoring.

    Subclasses override update() and finalize() to implement
    scenario-specific scoring criteria.
    """

    def update(self, sim: "Simulator", dt: float) -> None:
        """Called each frame with current state and elapsed sim dt."""
        pass

    def finalize(self, sim: "Simulator") -> ScoreReport:
        """Produce final score report. Called on scenario completion."""
        return ScoreReport()
```

### Pattern 4: Terminal Integration for Automation Status

**What:** Displaying automation status in the header region and score reports in the event log on completion.
**When to use:** When new systems need UI presence without layout changes.
**Source:** Existing `mode_text` mechanism in `app.py` lines 185-197.

```python
# In app.py main_loop(), step 7 (build mode_text):

# Current code for go_critical status:
if go_critical.is_active:
    auto_suffix = "  [AUTO: GO CRITICAL]"

# NEW: use AutomationManager for unified status:
if auto_manager.is_active:
    auto_suffix = f"  [AUTO: {auto_manager.active_name}]"
    if mode_text:
        mode_text += auto_suffix
    else:
        mode_text = auto_suffix.strip()
```

### Anti-Patterns to Avoid

- **Automation bypassing Simulator API:** Automation scripts must NEVER directly modify `sim.state.n`, `sim.rod1.position`, or other internal state. They must use existing methods: `rod1.step_out(dt)`, `rod2.step_in(dt)`, `sim.sg_heat_fraction = x`, `sim.borate()`, `sim.dilute()`. The go-critical automaton already follows this pattern (see go_critical.py line 143: `sim.rod1.step_out(sim_dt)`).
- **Scoring modifying reactor state:** The scorer must be a pure observer, like the alarm system. It reads `sim.state.n`, `sim.state.T_fuel`, etc., but never writes. No `sim.state.n = ...` in scoring code.
- **Multiple automations running simultaneously:** The AutomationManager's mutual exclusion is critical. Every `start_*()` method must call `abort()` on any active script first. If this is violated, two scripts may fight over rod position, causing oscillation.
- **Complex target input requiring interactive curses prompt:** Curses non-blocking mode (`stdscr.timeout(100)`) makes multi-character input awkward. Use fixed power targets (e.g., "P" key starts ascension to 50%, "L" starts load follow to 75%) or use the existing scenario-defined targets rather than prompting the user for numeric input.
- **Scoring that penalizes time warp usage:** Scoring must use sim_time, not wall-clock time. An operator using 100x time warp should get the same score as one using 1x, because sim_time elapsed is what matters for reactor physics.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| PID controller for automation | Full PID with integral windup, derivative filtering | Simple proportional control with adaptive rate | Training simulator -- automation needs to be understandable and debuggable; PID complexity provides negligible benefit for the coarse control actions (rod stepping is discrete, not continuous) |
| Automation timing with threads | Threaded automation executor | Single-threaded step-per-frame pattern | Curses is NOT thread-safe; existing go-critical automation proves single-threaded approach works; no benefit from threading |
| Score persistence to disk | Database or file-based score history | In-memory ScoreReport displayed in event log | Score persistence is not a Phase 11 requirement; Phase 12 (Persistence) handles save/load. Scores are displayed, not stored. |
| Complex scoring normalization | Bayesian scoring, statistical normalization | Linear scaling with hard-coded min/max bounds per category | Training simulator -- simple 0-100 linear scores are intuitive and sufficient for educational feedback |
| Interactive text input for target power | Curses text input widget, popup dialog | Predefined targets per key binding (e.g., P=50%, L=75%) or derive from scenario context | Curses non-blocking mode makes character-by-character input fragile; predefined targets are operationally clear |

**Key insight:** Phase 11's automation should be simple and predictable, not sophisticated. The go-critical automaton is ~100 lines of straightforward state machine code and works perfectly. Power ascension and load follow should follow the same philosophy: simple proportional control with adaptive rates, clear phase transitions, and logging at every state change.

## Common Pitfalls

### Pitfall 1: Automation and Manual Controls Fighting

**What goes wrong:** When automation is active and the operator also presses rod control keys, both are trying to control rods simultaneously, causing oscillation or unexpected behavior.
**Why it happens:** Manual inputs and automation both call `rod1.step_out()` / `rod2.step_in()` on the same frame.
**How to avoid:** The existing interlock pattern already handles this. In `input_handler.py` lines 141-143, manual rod keys abort the go-critical automaton before processing the rod command. Extend this pattern to all automation scripts via `auto_manager.abort_if_active()`. The manual operator always wins.
**Warning signs:** Rod position oscillating rapidly during automation; automation logging "ABORTED" without operator input.

### Pitfall 2: Power Ascension Overshooting Target

**What goes wrong:** The automation ramps power past the target because rod withdrawal adds positive reactivity that takes time to manifest as thermal feedback.
**Why it happens:** The reactor has a delayed response: rod withdrawal -> positive reactivity -> power increase -> temperature rise -> negative feedback. If the automation keeps withdrawing rods until power reaches the target, thermal feedback will push power above the target.
**How to avoid:**
1. Stop rod withdrawal early (anticipatory control): begin stabilization when power reaches target - margin (e.g., stop at 48% if target is 50%)
2. Use small rod steps near the target (adaptive burst size, same as go-critical automaton)
3. Allow the stabilization phase to use both rod-in and rod-out to oscillate toward equilibrium
4. Set the throttle first (match target heat removal), then adjust rods for the remaining power error
**Warning signs:** Power consistently overshoots target by >5%; oscillating power after reaching target region.

### Pitfall 3: Load Follow Conflicting with Xenon Dynamics

**What goes wrong:** The load follow automation adjusts rods to track a power target, but xenon buildup/decay causes reactivity changes that the simple controller cannot distinguish from control error.
**Why it happens:** After a power reduction, xenon builds up (adding negative reactivity), which the load follow interprets as "need more power" and withdraws rods. When xenon eventually decays, there's too much positive reactivity and power overshoots.
**How to avoid:**
1. Accept that load follow will be imperfect during xenon transients -- this is realistic and educational
2. Use slow control response (limit rod stepping rate during load follow to 1-2 steps per control cycle)
3. AUTO-05/AUTO-06 (advanced load follow with boron compensation) are explicitly deferred to future requirements -- do NOT implement boron automation in Phase 11
4. Log xenon-related control actions so the operator can see what's happening
**Warning signs:** Load follow constantly stepping rods in/out during xenon transient; power oscillating rather than tracking target.

### Pitfall 4: Scoring Using Wall-Clock Time Instead of Sim-Time

**What goes wrong:** Scores depend on how fast the operator reacted in wall-clock time, but the operator was using 100x time warp, making "reaction time" meaningless.
**Why it happens:** Using `time.perf_counter()` instead of `sim.state.sim_time` for timing-based scores.
**How to avoid:** ALL scoring metrics must use `sim.state.sim_time`. The sim_time is frame-rate independent and warp-independent (it advances at the physics rate, not the wall-clock rate). The existing scenario `check_objective()` methods already use sim_time correctly (see startup_to_power.py line 68: `dt = sim.state.sim_time - self._last_time`).
**Warning signs:** Scores change significantly when running same scenario at different time warp settings.

### Pitfall 5: Score Display Timing Collision with Scenario Completion

**What goes wrong:** The scenario returns `ObjectiveStatus.SUCCESS`, the score is computed, but the event log entry for the score appears BEFORE the "MISSION COMPLETE" message, making the sequence confusing.
**Why it happens:** Score computation and scenario completion are checked in the same frame, and the ordering of event log entries depends on which fires first.
**How to avoid:** Ensure score display happens AFTER the mission complete/failed message. In `app.py`, check objective status first (which logs "MISSION COMPLETE"), then call `scorer.finalize()` and log the score report. Use the `mission_complete_logged` flag (already exists, line 114) to ensure scores are logged exactly once.
**Warning signs:** Score report appearing before "MISSION COMPLETE" in event log; scores appearing multiple times.

### Pitfall 6: Key Binding Collision with Existing Layout

**What goes wrong:** New automation keys conflict with existing bindings (W/S/E/D for rods, R/F for throttle, G for go-critical, etc.) or the key legend overflows 80 columns.
**Why it happens:** Not checking the existing KEY_MAP before adding new bindings.
**How to avoid:**
1. Current key map uses: W/S (rod1), E/D (rod2), R/F (throttle), A/Z (boron), X (stop boron), H (heaters), J (spray), K (ack alarms), T (warp), G (go-critical), SPACE (scram), Q (quit)
2. Available keys: B, C, I, L, M, N, O, P, U, V, Y, 1-9, F1-F12
3. Recommended: P for power ascension, L for load follow, G remains for go-critical (or overloaded as cycle through automation modes)
4. Key legend must fit in 2 rows at 80 columns -- abbreviate as needed
**Warning signs:** Key bindings not responding; unexpected behavior when pressing new keys; legend text truncated.

## Code Examples

### LoadFollowAutomaton

```python
# automation/load_follow.py

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator


class LoadFollowPhase(Enum):
    IDLE = auto()
    TRACKING = auto()
    COMPLETE = auto()
    ABORTED = auto()


@dataclass
class LoadFollowAutomaton:
    """Automated load following to maintain target power.

    Adjusts rod2 (regulating rods) and throttle to track a target
    power percentage. Uses proportional control with rate limiting
    to avoid overshoot.
    """

    phase: LoadFollowPhase = LoadFollowPhase.IDLE
    target_power: float = 0.5
    stable_time: float = 0.0
    stability_threshold: float = 15.0

    # Tuning
    power_tolerance: float = 0.03      # +/- 3% band
    control_deadband: float = 0.005    # Don't adjust within 0.5%
    throttle_step: float = 0.01        # Small throttle steps

    def start(self, target_power: float, event_log: object, sim_time: float) -> None:
        self.target_power = target_power
        self.phase = LoadFollowPhase.TRACKING
        self.stable_time = 0.0
        event_log.add(sim_time, f"AUTO: LOAD FOLLOW TO {target_power * 100:.0f}%")

    def abort(self, event_log: object, sim_time: float) -> None:
        if self.phase == LoadFollowPhase.TRACKING:
            self.phase = LoadFollowPhase.ABORTED
            event_log.add(sim_time, "AUTO: LOAD FOLLOW ABORTED")

    def step(self, sim: "Simulator", wall_dt: float, event_log: object) -> None:
        if self.phase != LoadFollowPhase.TRACKING:
            return

        current_power = sim.state.n
        error = self.target_power - current_power
        sim_dt = wall_dt * sim.time_warp

        # Throttle tracks target
        target_throttle = max(0.0, min(self.target_power, 1.0))
        if sim.sg_heat_fraction < target_throttle - 0.05:
            sim.sg_heat_fraction = min(sim.sg_heat_fraction + self.throttle_step, 1.0)
        elif sim.sg_heat_fraction > target_throttle + 0.05:
            sim.sg_heat_fraction = max(sim.sg_heat_fraction - self.throttle_step, 0.0)

        # Rod2 adjustments (within deadband = no action)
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
                    f"AUTO: LOAD FOLLOW COMPLETE AT {current_power * 100:.1f}%"
                )
        else:
            self.stable_time = 0.0

    @property
    def is_active(self) -> bool:
        return self.phase == LoadFollowPhase.TRACKING
```

### Startup Scenario Scorer

```python
# In scenarios/startup_to_power.py (or scenarios/scoring.py)

from __future__ import annotations

from dataclasses import dataclass, field
from simlab.scenarios.scoring import ScenarioScorer, ScoreReport, ScoreEntry


@dataclass
class StartupScorer(ScenarioScorer):
    """Scores the Startup to Power scenario.

    Categories:
    - Time to critical: How quickly criticality was achieved
    - Power overshoot: Maximum power excursion above target band
    - Stability: How quickly stable power was achieved
    """

    _critical_time: float = 0.0      # sim_time when power first crossed 1%
    _reached_critical: bool = False
    _start_time: float = 0.0
    _max_power: float = 0.0
    _target_reached_time: float = 0.0
    _reached_target: bool = False

    def update(self, sim: "Simulator", dt: float) -> None:
        power = sim.state.n

        # Track when criticality is first achieved
        if not self._reached_critical and power > 0.01:
            self._reached_critical = True
            self._critical_time = sim.state.sim_time

        # Track maximum power
        if power > self._max_power:
            self._max_power = power

        # Track when target band first entered
        if not self._reached_target and 0.45 <= power <= 0.55:
            self._reached_target = True
            self._target_reached_time = sim.state.sim_time

    def finalize(self, sim: "Simulator") -> ScoreReport:
        entries = []

        # Time to critical (target: <120s = perfect, >600s = 0)
        if self._reached_critical:
            elapsed = self._critical_time - self._start_time
            score = max(0.0, min(100.0, 100.0 * (1.0 - (elapsed - 120.0) / 480.0)))
        else:
            score = 0.0
        entries.append(ScoreEntry("TIME TO CRITICAL", score, 0.3, f"{elapsed:.0f}s" if self._reached_critical else "N/A"))

        # Power overshoot (target: <60% = perfect, >80% = 0)
        max_pct = self._max_power * 100.0
        if max_pct <= 60.0:
            score = 100.0
        elif max_pct >= 80.0:
            score = 0.0
        else:
            score = 100.0 * (1.0 - (max_pct - 60.0) / 20.0)
        entries.append(ScoreEntry("POWER CONTROL", score, 0.35, f"MAX {max_pct:.1f}%"))

        # Time to stable at target
        if self._reached_target:
            elapsed = self._target_reached_time - self._start_time
            score = max(0.0, min(100.0, 100.0 * (1.0 - (elapsed - 180.0) / 420.0)))
        else:
            score = 0.0
        entries.append(ScoreEntry("STABILITY", score, 0.35, f"{elapsed:.0f}s" if self._reached_target else "N/A"))

        return ScoreReport(entries=entries)
```

### App Loop Integration

```python
# In app.py main_loop():

# BEFORE main loop -- create AutomationManager (replaces standalone go_critical):
auto_manager = AutomationManager()

# Create per-scenario scorer if in scenario mode:
scorer = None
if mode == SimMode.SCENARIO and scenario is not None:
    scorer = scenario.create_scorer()  # New method on ScenarioDefinition

# INSIDE main loop:

# Step 3: Step automation (replaces go_critical.step)
auto_manager.step(sim, wall_dt, event_log)

# Step 3.5: Update scorer (if scenario mode)
if scorer is not None:
    scorer.update(sim, wall_dt * sim.time_warp)

# Step 4: Check scenario objective -- add score display on completion
if mode == SimMode.SCENARIO and scenario is not None:
    status = scenario.check_objective(sim)
    if status == ObjectiveStatus.SUCCESS and not mission_complete_logged:
        event_log.add(sim.state.sim_time, "*** MISSION COMPLETE ***")
        mission_complete_logged = True
        # Display scores
        if scorer is not None:
            report = scorer.finalize(sim)
            for line in report.format_lines():
                event_log.add(sim.state.sim_time, line)
    elif status == ObjectiveStatus.FAILED and not mission_failed_logged:
        event_log.add(sim.state.sim_time, "*** MISSION FAILED ***")
        mission_failed_logged = True
        if scorer is not None:
            report = scorer.finalize(sim)
            for line in report.format_lines():
                event_log.add(sim.state.sim_time, line)

# Step 7: Build mode_text with unified automation status
if auto_manager.is_active:
    auto_suffix = f"  [AUTO: {auto_manager.active_name}]"
    if mode_text:
        mode_text += auto_suffix
    else:
        mode_text = auto_suffix.strip()
```

### Input Handler Extensions

```python
# New key bindings in input_handler.py KEY_MAP:

KEY_MAP.update({
    ord('p'): ("POWER ASCEND", "power_ascension"),
    ord('l'): ("LOAD FOLLOW", "load_follow"),
})

# In handle_input(), new action handlers:

if action == "power_ascension":
    if auto_manager is not None:
        if auto_manager.power_ascension.is_active:
            auto_manager.abort(event_log, sim_time)
        else:
            # Default target: 50% (matches startup scenario)
            auto_manager.start_power_ascension(0.5, event_log, sim_time)
    return True

if action == "load_follow":
    if auto_manager is not None:
        if auto_manager.load_follow.is_active:
            auto_manager.abort(event_log, sim_time)
        else:
            # Default target: 75%
            auto_manager.start_load_follow(0.75, event_log, sim_time)
    return True

# Manual interlock: rod/scram keys abort via auto_manager
if action in ("rod1_out", "rod1_in", "rod2_out", "rod2_in", "scram"):
    if auto_manager is not None:
        auto_manager.abort_if_active(event_log, sim_time)
```

### Key Legend Update

```python
def format_key_legend() -> list[str]:
    return [
        "[W/S]ROD1 [E/D]ROD2 [R/F]THROT [A/Z]BORON [T]WARP [G]AUTO [SPC]SCRAM",
        "[H]HTRS [J]SPRAY [K]ACK [P]ASCEND [L]FOLLOW                    [Q]QUIT",
    ]
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Single go-critical automaton in app.py | AutomationManager with 3 scripts + mutual exclusion | Phase 11 | Unified automation interface; manual interlock routes through manager |
| No scenario scoring | Per-scenario scorers with category scores | Phase 11 | Educational feedback after each mission |
| go_critical referenced directly in app.py | AutomationManager wraps go_critical | Phase 11 | app.py simplified; automation logic encapsulated |
| Scenario check_objective only (pass/fail) | check_objective + scorer (pass/fail + performance score) | Phase 11 | Richer feedback; scenarios become evaluation tools |
| G key toggles single automation | G for go-critical, P for power ascension, L for load follow | Phase 11 | Three automation scripts, each with dedicated key |

**Deprecated/outdated:**
- Direct `GoCriticalAutomaton` reference in `app.py` will be replaced by `AutomationManager`
- `go_critical.is_active` checks in app.py will be replaced by `auto_manager.is_active`
- `go_critical.step()` calls in app.py will be replaced by `auto_manager.step()`

## Open Questions

1. **Automation Target Power Input Method**
   - What we know: Power ascension and load follow need a target power percentage. Curses non-blocking mode makes numeric input awkward.
   - What's unclear: Whether to use fixed defaults (P=50%, L=75%), scenario-context-derived targets, or attempt numeric input.
   - Recommendation: Use fixed defaults for the initial implementation. P key starts power ascension to 50% (matches Startup scenario target). L key starts load follow to 75% (a common load maneuver target). This avoids curses input complexity. Future enhancement could cycle through predefined targets (50%, 75%, 100%) with repeated presses. HIGH confidence.

2. **Scoring Granularity and Weight Tuning**
   - What we know: Each scenario needs 3-4 scoring categories. Weights determine how each category contributes to the total.
   - What's unclear: Exact category weights and score curves. These will need tuning based on actual gameplay.
   - Recommendation: Start with equal weights (0.33 each for 3 categories) and linear score curves. Adjust during implementation testing. Document the scoring formulas in the scenario docstrings. MEDIUM confidence -- will need iteration.

3. **Score Display Location**
   - What we know: EVAL-02 requires "score summary displays per-category and total scores on scenario completion."
   - What's unclear: Whether to use the event log (multi-line score report) or a dedicated curses overlay.
   - Recommendation: Use the event log. The event log already supports multi-line output and scrolling. A score report of 5-6 lines fits naturally. A curses overlay would require new window management code for minimal benefit. HIGH confidence.

4. **Go-Critical Automaton Refactoring Scope**
   - What we know: The existing `GoCriticalAutomaton` works perfectly. The AutomationManager needs to wrap it. The interface is already compatible (`start()`, `abort()`, `step()`, `is_active`).
   - What's unclear: Whether to modify go_critical.py to inherit from a base class, or just use duck typing.
   - Recommendation: Use duck typing (Protocol if type checking desired). The existing GoCriticalAutomaton already has the right interface. No need to refactor working code to add a base class. The AutomationManager holds typed references to each script. HIGH confidence.

5. **Load Follow Completing vs. Persisting**
   - What we know: Go-critical transitions to CRITICAL (terminal state). Power ascension has COMPLETE (terminal state). Should load follow auto-complete, or persist indefinitely until aborted?
   - What's unclear: Whether load follow should be a "set and forget" mode or a one-shot operation.
   - Recommendation: Load follow should persist (keep TRACKING indefinitely) until the operator aborts it or presses another automation key. This matches real load-follow behavior where the controller continuously adjusts. Add a COMPLETE transition only after sustained stability (e.g., 15s within tolerance), which the operator can re-initiate if needed. MEDIUM confidence.

## Sources

### Primary (HIGH confidence)

- `src/simlab/automation/go_critical.py` -- Existing automation pattern: state machine phases (line 34-41), step-per-frame design (line 108), sim API usage (line 143: `sim.rod1.step_out(sim_dt)`), is_active property (line 196-201), abort interlock (line 95-106)
- `src/simlab/automation/__init__.py` -- Package exports (lines 1-10)
- `src/simlab/scenarios/base.py` -- ScenarioDefinition class: setup/check_objective/get_status_text interface (lines 46-102), ObjectiveStatus enum (lines 31-36)
- `src/simlab/scenarios/startup_to_power.py` -- Scenario implementation pattern: _stable_time tracking (line 43), sim_time-based dt (line 68), check_objective returns (lines 59-80)
- `src/simlab/scenarios/xenon_transient.py` -- Failure conditions pattern (lines 78-83), stability tracking (lines 86-93)
- `src/simlab/scenarios/emergency_shutdown.py` -- Time-limited scenario pattern (lines 79-80), multi-condition success (line 85)
- `src/simlab/terminal/app.py` -- Main loop frame sequence (lines 117-204), go_critical integration (lines 89-90, 128-129), mode_text building (lines 185-197), mission completion logging (lines 159-165)
- `src/simlab/terminal/input_handler.py` -- KEY_MAP structure (lines 48-65), handle_input dispatch (lines 85-288), format_key_legend (lines 291-302), manual abort interlock (lines 141-143)
- `src/simlab/engine/simulation.py` -- Simulator public API: step(wall_dt) (line 323), sg_heat_fraction (line 257), rod1/rod2 (lines 236-251), get_power_percent (line 411-417), get_reactivity_breakdown (line 419-431)
- `src/simlab/monitoring/alarms.py` -- Read-only observer pattern: ReactorSnapshot NamedTuple (lines 39-55), evaluate() takes immutable data (line 121)
- `.planning/REQUIREMENTS.md` -- AUTO-01 through AUTO-04 (lines 36-39), EVAL-01 through EVAL-03 (lines 43-45), out-of-scope (lines 79-94), future AUTO-05/AUTO-06 (lines 73-75)
- `.planning/STATE.md` -- Key decisions: project patterns, feature toggle, auxiliary state convention

### Secondary (MEDIUM confidence)

- Phase 10 research document -- Established patterns reused: auxiliary state, read-only observer, display layout budgeting, key binding allocation strategy
- Phase 9 research document -- ODE vector patterns, coefficient zeroing, SimConfig extension pattern
- DOE Fundamentals Handbook -- Power ascension procedures, load following concepts, reactor operator training expectations

### Tertiary (LOW confidence)

- Automation control tuning values (power_tolerance, throttle_step, burst_size): Estimated from existing go-critical automaton tuning. Will need adjustment during implementation testing.
- Scoring category weights and score curve parameters: Initial equal weighting with linear curves. Requires gameplay testing to validate that scores feel fair and informative.
- Load follow behavior during xenon transients: Known to be imperfect with simple proportional control. Acceptable for training simulator scope (AUTO-05/AUTO-06 deferred to future release).

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- zero new dependencies; all patterns are direct extensions of existing codebase (automation state machines, scenario classes, curses display)
- Architecture: HIGH -- AutomationManager is a thin coordination layer over existing automaton pattern; scoring follows alarm system's read-only observer pattern; all integration points clearly identified in app.py, input_handler.py, display.py
- Pitfalls: HIGH -- 6 specific pitfalls identified from direct code inspection and domain analysis; control overshooting and xenon interference are well-understood nuclear engineering phenomena; timing and display pitfalls are concrete and preventable

**Research date:** 2026-02-23
**Valid until:** 2026-03-23 (stable -- all patterns are internal to the codebase; no external dependencies to become outdated)
