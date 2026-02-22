# Chapter 5: Adding a New Scenario

**Previous:** [Adding a New Physics Model](04-extending-physics.md) | **Next:** [Extending the Terminal UI](06-extending-terminal.md)

---

## Overview

Scenarios are predefined missions that configure specific initial conditions and check win/lose conditions each frame. They inherit from the `ScenarioDefinition` base class in `scenarios/base.py` and override three methods:

- **`setup(sim)`** -- configure the simulator to initial conditions (called once)
- **`check_objective(sim)`** -- check win/lose conditions (called every frame)
- **`get_status_text()`** -- return a short status string for the UI header

The scenario system is designed for simple inheritance with no metaclasses, no registration decorators, and no plugin discovery. You create a class, add it to the `SCENARIOS` list, and it appears as a `--scenario N` option.

**Existing scenarios:**

| Index | Class | File | Description |
|-------|-------|------|-------------|
| 0 | `StartupToPower` | `scenarios/startup_to_power.py` | Cold shutdown to 50% power |
| 1 | `XenonTransient` | `scenarios/xenon_transient.py` | Power reduction with xenon management |
| 2 | `EmergencyShutdown` | `scenarios/emergency_shutdown.py` | SCRAM and cooldown |

---

## Worked Example: "Load Following" Scenario

This example walks through creating a scenario where the operator must reduce power from 100% to 75% and hold stable, simulating a grid demand reduction. The scenario is not implemented in the current codebase -- it serves as a step-by-step guide.

### Step 1: Create the Scenario File

Create `src/simlab/scenarios/load_following.py`:

```python
"""Load Following scenario: reduce power from 100% to 75% and hold stable.

The operator starts at full power and must reduce reactor power to
the 70-80% band by inserting rods and adjusting the throttle, then
hold stable for 60 continuous sim-seconds.

Initial conditions: 100% power with equilibrium xenon and iodine.
Throttle fully open (sg_heat_fraction = 1.0). Xenon speed 60x.

Success: Power between 70-80% for 60 continuous sim-seconds.
Failure: T_fuel > 1000 C (safety limit) or power drops below 10%.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from simlab.scenarios.base import ObjectiveStatus, ScenarioDefinition

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator


class LoadFollowing(ScenarioDefinition):
    """Scenario: Reduce power from 100% to 75% and hold stable.

    The operator starts at full power and must:
    1. Insert rods to reduce reactivity
    2. Adjust throttle to match reduced heat generation
    3. Stabilize power in the 70-80% target band for 60 sim-seconds
    4. Manage xenon transient during power reduction

    Attributes:
        _stable_time: Accumulated time with power in target band (sim-seconds).
        _last_time: Last sim_time for dt computation.
        _fail_reason: Description of failure condition if triggered.
    """

    def __init__(self) -> None:
        super().__init__(
            name="LOAD FOLLOWING",
            description="Reduce power from 100% to 75% and hold stable",
            objective_text="REDUCE TO 75% POWER AND HOLD STABLE FOR 60 SEC",
        )
        self._stable_time: float = 0.0
        self._last_time: float = 0.0
        self._fail_reason: str = ""

    def setup(self, sim: Simulator) -> None:
        """Configure simulator to 100% power for load following.

        Args:
            sim: Simulator instance to configure.
        """
        sim.initialize_at_power(1.0)
        sim.sg_heat_fraction = 1.0
        sim.xenon_speed = 60.0
        sim.time_warp = 1
        self._stable_time = 0.0
        self._last_time = sim.state.sim_time
        self._fail_reason = ""

    def check_objective(self, sim: Simulator) -> ObjectiveStatus:
        """Check if power is stable at 70-80% for 60 sim-seconds.

        Args:
            sim: Simulator instance to check.

        Returns:
            SUCCESS if power stable for 60s,
            FAILED if safety limits exceeded,
            otherwise IN_PROGRESS.
        """
        dt = sim.state.sim_time - self._last_time
        self._last_time = sim.state.sim_time

        power_pct = sim.state.n * 100.0

        # Safety checks
        if sim.state.T_fuel > 1000.0:
            self._fail_reason = "FUEL TEMPERATURE EXCEEDED 1000 C"
            return ObjectiveStatus.FAILED

        if power_pct < 10.0:
            self._fail_reason = "POWER DROPPED BELOW 10%"
            return ObjectiveStatus.FAILED

        # Stability check
        if 70.0 <= power_pct <= 80.0:
            self._stable_time += dt
            if self._stable_time >= 60.0:
                return ObjectiveStatus.SUCCESS
        else:
            self._stable_time = 0.0

        return ObjectiveStatus.IN_PROGRESS

    def get_status_text(self) -> str:
        """Return current status text for UI display.

        Returns:
            Status showing target, current stability timer, or failure reason.
        """
        if self._fail_reason:
            return self._fail_reason
        if self._stable_time > 0:
            return f"STABLE: {self._stable_time:.0f}/60 SEC"
        return "TARGET: 70-80% POWER"
```

**Key patterns demonstrated:**

- Subclass `ScenarioDefinition` (regular class, not a dataclass)
- Constructor calls `super().__init__()` with `name`, `description`, `objective_text`
- Internal tracking state uses underscore-prefixed attributes (`_stable_time`, `_last_time`)
- `TYPE_CHECKING` guard for the `Simulator` import (avoids circular imports)

### Step 2: Implement `setup(sim)`

The `setup()` method is called once when the scenario starts. It configures the simulator to the scenario's initial conditions.

**Common patterns:**

```python
# Start at a specific power level with equilibrium xenon/iodine/decay heat
sim.initialize_at_power(1.0)     # 100% power
sim.initialize_at_power(0.5)     # 50% power

# Start at cold shutdown (default Simulator state)
# No call to initialize_at_power needed -- fresh Simulator is already at cold shutdown

# Configure steam generator
sim.sg_heat_fraction = 1.0       # Throttle fully open
sim.sg_heat_fraction = 0.0       # Throttle closed

# Configure time acceleration
sim.xenon_speed = 60.0           # Compress xenon transients (60x real-time)
sim.time_warp = 1                # Normal wall-clock speed

# Override rod positions if needed (advanced)
# sim.rod1 and sim.rod2 are ControlRodGroup instances
# sim.rod1.position gives current step (0 = fully in, 228 = fully out)
```

**Important:** All timing uses `sim.state.sim_time` (simulation clock), NEVER `time.time()` or wall-clock time. This is a firm project decision to ensure time warp and deterministic behavior work correctly.

### Step 3: Implement `check_objective(sim)`

The `check_objective()` method is called every frame after the physics step. It returns one of three `ObjectiveStatus` values:

- `ObjectiveStatus.IN_PROGRESS` -- mission is ongoing
- `ObjectiveStatus.SUCCESS` -- mission completed successfully
- `ObjectiveStatus.FAILED` -- mission failed (safety limit, time limit, etc.)

**Computing time deltas:** Since `check_objective()` is called every frame, compute dt from the simulation clock:

```python
dt = sim.state.sim_time - self._last_time
self._last_time = sim.state.sim_time
```

**Stability tracking pattern** (from `StartupToPower`):

```python
if condition_met:
    self._stable_time += dt
    if self._stable_time >= required_seconds:
        return ObjectiveStatus.SUCCESS
else:
    self._stable_time = 0.0  # Reset on condition violation
```

**Accessing simulator state:**

```python
power_pct = sim.state.n * 100.0       # Power as percentage
T_fuel = sim.state.T_fuel             # Fuel temperature (degC)
T_ave = (sim.state.T_hot + sim.state.T_cold) / 2.0  # Average coolant temp
Xe_135 = sim.state.Xe_135             # Xenon-135 concentration
is_scrammed = sim.rod1.is_scrammed    # Whether SCRAM is active
elapsed = sim.state.sim_time - self._start_time  # Time since scenario start
```

### Step 4: Implement `get_status_text()`

Returns a short string displayed in the header bar. Keep it concise (fits in ~40 characters). The base class returns an empty string.

```python
def get_status_text(self) -> str:
    if self._fail_reason:
        return self._fail_reason
    if self._stable_time > 0:
        return f"STABLE: {self._stable_time:.0f}/60 SEC"
    return "TARGET: 70-80% POWER"
```

**Existing patterns:**

- `StartupToPower`: `"STABLE: 15/30 SEC"` or `"TARGET: 45-55% POWER"`
- `EmergencyShutdown`: `"TARGET: T_AVE < 200 C"` or the failure reason

### Step 5: Register the Scenario

Open `src/simlab/scenarios/__init__.py` and add the new scenario:

```python
from simlab.scenarios.load_following import LoadFollowing

SCENARIOS: list[ScenarioDefinition] = [
    StartupToPower(),      # --scenario 1
    XenonTransient(),      # --scenario 2
    EmergencyShutdown(),   # --scenario 3
    LoadFollowing(),       # --scenario 4  <-- NEW
]
```

**Important:** The index in the `SCENARIOS` list determines the `--scenario N` number (1-indexed at the CLI, 0-indexed in the list). The CLI in `main.py` maps `--scenario N` to `SCENARIOS[N-1]`. Adding to the end of the list is the simplest approach.

Also add to `__all__`:

```python
__all__ = [
    # ... existing entries ...
    "LoadFollowing",
    "SCENARIOS",
]
```

### Step 6: Test

Run the scenario to verify it works:

```
python -m simlab --scenario 4
```

The scenario should:

1. Start at 100% power with equilibrium xenon
2. Display the objective in the header
3. Accept operator input (rod insertion, throttle adjustment)
4. Track stability when power enters the 70-80% band
5. Display SUCCESS when stable for 60 sim-seconds

**Optional: Add a `__main__` self-test block** to the scenario file, following the pattern in `scenarios/base.py`:

```python
if __name__ == "__main__":
    from simlab.engine.simulation import Simulator

    print("=== Load Following Scenario Self-Test ===\n")

    scenario = LoadFollowing()
    sim = Simulator()
    scenario.setup(sim)

    print(f"After setup:")
    print(f"  n       = {sim.state.n:.4f}")
    print(f"  T_fuel  = {sim.state.T_fuel:.1f} C")
    print(f"  Xe_135  = {sim.state.Xe_135:.4f}")
    print(f"  sg_frac = {sim.sg_heat_fraction:.2f}")

    assert abs(sim.state.n - 1.0) < 0.05, f"Expected n~1.0, got {sim.state.n}"
    assert sim.sg_heat_fraction == 1.0
    print("  PASS: 100% power, throttle open")

    print("\n=== Self-test PASSED ===")
```

---

## Key Rules

1. **All scenario timing uses `sim.state.sim_time`** -- never wall-clock time. This ensures time warp works correctly and behavior is deterministic.

2. **Operator interlock:** If a scenario involves the go-critical automation (`GoCriticalAutomaton`), manual rod input or SCRAM from the operator aborts the automation. This is handled automatically by `input_handler.py` -- scenarios do not need to implement interlock logic.

3. **`ScenarioDefinition` is a regular class, not a dataclass.** Use `super().__init__()` with keyword arguments for the display strings.

4. **Failure conditions should be checked before success conditions** in `check_objective()` to ensure safety limits are enforced even on the frame where success would otherwise trigger.

5. **The `setup()` method may be called multiple times** if the user restarts. Reset all internal state (`_stable_time`, `_last_time`, etc.) in `setup()`.

---

**Previous:** [Adding a New Physics Model](04-extending-physics.md) | **Next:** [Extending the Terminal UI](06-extending-terminal.md)
