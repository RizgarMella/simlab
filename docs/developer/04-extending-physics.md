# Chapter 4: Adding a New Physics Model

**Previous:** [Data Flow](03-data-flow.md) | **Next:** [Adding a New Scenario](05-extending-scenarios.md)

---

## Overview

Physics models in SimLab are **pure functions** that compute derivatives (dy/dt) for the ODE system. Each model manages one or more state variables in the 15-element state vector integrated by `engine/simulation.py`. The coupled system is wired together in the `coupled_derivatives()` function, which calls each physics module in sequence, passing the current state and collecting derivative contributions.

The pattern for every physics module is the same:

1. **A derivatives function** -- computes the rate of change for the module's state variables
2. **An equilibrium function** -- computes steady-state values for initialization
3. **An optional reactivity function** -- if the model affects core reactivity
4. **A `__main__` self-test block** -- standalone validation with assertions

This chapter walks through adding a hypothetical **Samarium-149 poisoning** model to illustrate the full process. Samarium-149 is a stable fission product neutron absorber (unlike Xe-135, it does not decay), so it accumulates during operation and is only removed by neutron absorption. This example is not implemented in the current codebase -- it serves purely as a worked example.

---

## Worked Example: Samarium-149 Poisoning Model

### Step 1: Add Constants to `constants.py`

Open `src/simlab/constants.py` and add a new section for Samarium-149 nuclear data, following the pattern used by the Xenon-135 / Iodine-135 constants:

```python
# ---------------------------------------------------------------------------
# Samarium-149 / Promethium-149 nuclear data (U-235 thermal fission)
# ---------------------------------------------------------------------------

# Promethium-149 (precursor to Sm-149)
PM149_HALF_LIFE: float = 53.08 * 3600  # seconds (53.08 hours)
LAMBDA_PM149: float = 0.693 / PM149_HALF_LIFE  # ~3.63e-6 /s

# Samarium-149 is stable (no radioactive decay)
# It is removed only by neutron absorption

# Fission yield
GAMMA_PM149: float = 0.0113  # Pm-149 cumulative fission yield from U-235

# Equilibrium Sm-149 worth at full power
SM149_WORTH_FULL_POWER: float = 0.007  # dk/k = 700 pcm at n=1.0 equilibrium
```

**Why here:** All nuclear data constants live in `constants.py` so they can be shared across modules. The pattern is to group related constants together with a section header comment and include the source/derivation note.

### Step 2: Add Parameters to `models/parameters.py`

Open `src/simlab/models/parameters.py` and add Samarium-149 parameters to the `ReactorParams` dataclass. Follow the xenon parameter grouping pattern:

```python
from simlab.constants import (
    # ... existing imports ...
    LAMBDA_PM149,
    SM149_WORTH_FULL_POWER,
)

@dataclass
class ReactorParams:
    # ... existing fields ...

    # --- Samarium-149 ---
    lambda_Pm: float = LAMBDA_PM149
    """Promethium-149 decay constant (1/s)."""

    gamma_Pm_eff: float = LAMBDA_PM149
    """Effective normalized promethium production rate (1/s).

    Calibrated so Pm_149 = 1.0 at full-power equilibrium (n=1.0).
    From dPm/dt = 0: gamma_Pm_eff * n = lambda_Pm * Pm_eq.
    With Pm_eq = 1.0 at n = 1.0: gamma_Pm_eff = lambda_Pm.
    """

    sigma_Sm_eff: float = LAMBDA_PM149
    """Effective Sm-149 absorption rate coefficient (1/s).

    Calibrated so Sm_149 = 1.0 at full-power equilibrium (n=1.0).
    From dSm/dt = 0: lambda_Pm * Pm_eq = sigma_Sm_eff * n * Sm_eq.
    With both = 1.0 at n = 1.0: sigma_Sm_eff = lambda_Pm.
    """

    sm_worth_coefficient: float = SM149_WORTH_FULL_POWER
    """Maps normalized Sm-149 to dk/k.
    rho_samarium = -sm_worth_coefficient * Sm_149.
    At full-power equilibrium (Sm_149=1.0), rho = -700 pcm.
    """
```

**Pattern to follow:** Each parameter has a type annotation, a default value sourced from `constants.py`, and a docstring explaining what it is and how it was calibrated. The xenon parameters (`lambda_I`, `gamma_I_eff`, `sigma_eff`, `xe_worth_coefficient`) in the existing code show this exact pattern.

### Step 3: Extend the State Vector in `models/reactor_state.py`

This is the most impactful step -- it changes the ODE vector size from 15 to 17 elements.

Open `src/simlab/models/reactor_state.py` and make four changes:

**3a. Add new fields to the dataclass:**

```python
@dataclass
class ReactorState:
    # ... existing fields (n, precursors, T_fuel, T_hot, T_cold, I_135, Xe_135, decay_groups) ...
    Pm_149: float = 0.0
    Sm_149: float = 0.0
    # sim_time remains last (not part of ODE vector)
    sim_time: float = 0.0
```

**3b. Update `to_vector()`** to include the new elements:

```python
def to_vector(self) -> list[float]:
    return (
        [self.n]
        + list(self.precursors)
        + [self.T_fuel, self.T_hot, self.T_cold]
        + [self.I_135, self.Xe_135]
        + list(self.decay_groups)
        + [self.Pm_149, self.Sm_149]  # NEW: append after decay groups
    )
```

**3c. Update `from_vector()`** to unpack the new elements:

```python
@classmethod
def from_vector(cls, vec, sim_time=0.0, n_decay_groups=3):
    dg_end = 12 + n_decay_groups  # Index where decay groups end
    return cls(
        n=vec[0],
        precursors=list(vec[1:7]),
        T_fuel=vec[7],
        T_hot=vec[8],
        T_cold=vec[9],
        I_135=vec[10],
        Xe_135=vec[11],
        decay_groups=list(vec[12:dg_end]),
        Pm_149=vec[dg_end],       # NEW
        Sm_149=vec[dg_end + 1],   # NEW
        sim_time=sim_time,
    )
```

**3d. Update `cold_shutdown()` and `steady_state()`** class methods to initialize the new fields. At cold shutdown, Pm and Sm are both zero (no prior fission). At steady state, compute equilibrium values.

### Step 4: Create the Physics Module `physics/samarium.py`

Create `src/simlab/physics/samarium.py` following the pattern from `physics/xenon.py`:

```python
"""Samarium-149 / Promethium-149 coupled ODE system for fission product poisoning.

Implements the Bateman equations for the Pm-149 -> Sm-149 chain.
Unlike Xe-135, Sm-149 is stable and is only removed by neutron absorption.

Equations:
  dPm/dt = gamma_Pm_eff * n - lambda_Pm * Pm
  dSm/dt = lambda_Pm * Pm - sigma_Sm_eff * n * Sm
"""

from simlab.models.parameters import ReactorParams


def samarium_derivatives(
    n: float,
    Pm_149: float,
    Sm_149: float,
    params: ReactorParams,
) -> tuple[float, float]:
    """Compute dPm/dt and dSm/dt.

    Args:
        n: Neutron population (normalized).
        Pm_149: Promethium-149 normalized concentration.
        Sm_149: Samarium-149 normalized concentration.
        params: Reactor parameters.

    Returns:
        Tuple (dPm_dt, dSm_dt).
    """
    dPm_dt = params.gamma_Pm_eff * n - params.lambda_Pm * Pm_149
    dSm_dt = params.lambda_Pm * Pm_149 - params.sigma_Sm_eff * n * Sm_149
    return dPm_dt, dSm_dt


def samarium_equilibrium(
    n: float, params: ReactorParams
) -> tuple[float, float]:
    """Compute equilibrium Pm-149 and Sm-149 at given power.

    At steady state:
      Pm_eq = gamma_Pm_eff * n / lambda_Pm
      Sm_eq = lambda_Pm * Pm_eq / (sigma_Sm_eff * n) = gamma_Pm_eff / sigma_Sm_eff

    Note: Sm_eq is independent of power level (unlike Xe-135).

    Returns:
        Tuple (Pm_eq, Sm_eq).
    """
    if n <= 0.0:
        return 0.0, 0.0
    Pm_eq = params.gamma_Pm_eff * n / params.lambda_Pm
    Sm_eq = params.gamma_Pm_eff / params.sigma_Sm_eff  # power-independent
    return Pm_eq, Sm_eq


def samarium_reactivity(Sm_149: float, params: ReactorParams) -> float:
    """Compute samarium reactivity contribution.

    Returns:
        rho_samarium in dk/k (always negative or zero).
    """
    return -params.sm_worth_coefficient * Sm_149


if __name__ == "__main__":
    params = ReactorParams()
    print("=== Samarium Physics Self-Test ===\n")

    # Test 1: Equilibrium at n=1.0
    Pm_eq, Sm_eq = samarium_equilibrium(1.0, params)
    print(f"Equilibrium at n=1.0: Pm_149={Pm_eq:.4f}, Sm_149={Sm_eq:.4f}")
    assert abs(Sm_eq - 1.0) < 1e-6, f"Expected Sm_eq~1.0, got {Sm_eq}"
    print("  PASS: Sm_149 ~ 1.0 at full power equilibrium")

    # Test 2: Derivatives at equilibrium should be zero
    dPm, dSm = samarium_derivatives(1.0, Pm_eq, Sm_eq, params)
    assert abs(dPm) < 1e-12 and abs(dSm) < 1e-12
    print("  PASS: derivatives are zero at equilibrium")

    # Test 3: Samarium reactivity at equilibrium
    rho = samarium_reactivity(Sm_eq, params)
    print(f"  rho_samarium = {rho:.6f} dk/k ({rho * 1e5:.0f} pcm)")

    print("\n=== All samarium self-tests PASSED ===")
```

**Key pattern points:**

- **Pure functions** -- no module-level mutable state, no class instances
- **Same signature pattern** as `xenon_derivatives()`: neutron population, concentrations, params
- **Equilibrium function** returns values independent of time scaler (useful for `initialize_at_power`)
- **Reactivity function** maps concentration to dk/k
- **`__main__` self-test** with diagnostic prints and assertions

### Step 5: Wire into `coupled_derivatives()` in `engine/simulation.py`

Open `src/simlab/engine/simulation.py` and modify the `coupled_derivatives()` function:

**5a. Add the import:**

```python
from simlab.physics.samarium import samarium_derivatives, samarium_reactivity
```

**5b. Unpack new state variables** from the y vector. Since the state vector grew, the new elements are at indices after the decay heat groups:

```python
# In coupled_derivatives():
decay_groups = y[12 : 12 + params.n_decay_groups]
dg_end = 12 + params.n_decay_groups
Pm_149 = y[dg_end]      # NEW
Sm_149 = y[dg_end + 1]  # NEW
```

**5c. Add samarium to the reactivity computation.** Open `physics/reactivity.py` and add `samarium_reactivity` to `compute_reactivity()`:

```python
from simlab.physics.samarium import samarium_reactivity

def compute_reactivity(...) -> float:
    # ... existing terms ...
    rho_samarium = samarium_reactivity(Sm_149, params)
    return rho_core + rho_rod1 + rho_rod2 + rho_fuel + rho_mod + rho_xenon + rho_samarium
```

This requires passing `Sm_149` through to `compute_reactivity()` -- update its signature and all call sites.

**5d. Call the samarium derivatives function** in `coupled_derivatives()`:

```python
dPm_dt, dSm_dt = samarium_derivatives(n, Pm_149, Sm_149, params)
```

**5e. Pack new derivatives** into the return vector:

```python
return [dn_dt] + dC_dt + [dTf_dt, dTh_dt, dTc_dt] + [dI_dt, dXe_dt] + dD_dt + [dPm_dt, dSm_dt]
```

### Step 6: Update the Simulator Class

Still in `engine/simulation.py`:

**6a. Update `initialize_at_power()`** to compute Samarium equilibrium:

```python
from simlab.physics.samarium import samarium_equilibrium

def initialize_at_power(self, power_fraction: float) -> None:
    # ... existing steady_state call ...
    # Samarium equilibrium is already handled if ReactorState.steady_state()
    # computes Pm_eq and Sm_eq (Step 3d above).
```

**6b. Add a convenience getter:**

```python
def get_samarium_worth(self) -> float:
    """Return current samarium reactivity in dk/k."""
    return samarium_reactivity(self.state.Sm_149, self.params)
```

### Step 7: Wire into UI (Optional)

To display samarium worth on the terminal:

**7a. Add display in `terminal/display.py`** inside `_render_steam_xenon()` (or create a new `_render_reactivity_details()` sub-render function):

```python
# In _render_steam_xenon():
sm_worth_pcm = to_pcm(sim.get_samarium_worth())
draw_value(win, 4, 1, "SM-149 WORTH", sm_worth_pcm, "{:+8.1f} PCM", sm_attr)
```

If you add a new row, you may need to increase `STEAM_XENON_H` by 1 and adjust the layout constants.

**7b. Add to the reactivity breakdown** in `reactivity_breakdown()` if you want a "samarium" key in the diagnostics dict.

---

## Checklist: Files Modified When Adding a Physics Model

Every new physics model requires modifications to these files:

| # | File | What to add |
|---|------|-------------|
| 1 | `src/simlab/constants.py` | Nuclear data constants (half-lives, yields, worth) |
| 2 | `src/simlab/models/parameters.py` | Parameters in `ReactorParams` dataclass |
| 3 | `src/simlab/models/reactor_state.py` | Fields in `ReactorState`, update `to_vector()`, `from_vector()`, `cold_shutdown()`, `steady_state()` |
| 4 | `src/simlab/physics/<new_model>.py` | New module: derivatives, equilibrium, reactivity functions, `__main__` self-test |
| 5 | `src/simlab/engine/simulation.py` | Import, unpack, call, pack in `coupled_derivatives()`; update `Simulator` methods |
| 6 | `src/simlab/physics/reactivity.py` | Add new reactivity term to `compute_reactivity()` and `reactivity_breakdown()` |
| 7 | `src/simlab/terminal/display.py` | (Optional) Add gauge/value display for the new model |

The state vector size increases by N elements (one per new ODE variable). All existing code continues to work as long as `to_vector()` / `from_vector()` remain consistent with `coupled_derivatives()`.

---

**Previous:** [Data Flow](03-data-flow.md) | **Next:** [Adding a New Scenario](05-extending-scenarios.md)
