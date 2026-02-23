# Chapter 4: Adding a New Physics Model

**Previous:** [Data Flow](03-data-flow.md) | **Next:** [Adding a New Scenario](05-extending-scenarios.md)

---

## Overview

Physics models in SimLab fall into three integration patterns depending on their coupling characteristics. Each pattern determines where state lives, when it updates, and how it interacts with the rest of the system.

The pattern for every physics module is the same:

1. **A derivatives function** -- computes the rate of change for the module's state variables
2. **An equilibrium function** -- computes steady-state values for initialization
3. **An optional reactivity function** -- if the model affects core reactivity
4. **A `__main__` self-test block** -- standalone validation with assertions

This chapter first documents the **three integration patterns** established in v2.0, then walks through the **Samarium-149 implementation** as a concrete worked example of the ODE Extension pattern -- the most complex of the three.

---

## The Three Integration Patterns

SimLab v2.0 established three distinct patterns for integrating physics features. Understanding which pattern to use is the most important architectural decision when adding a new model.

### Pattern 1: ODE Extension (Fast-Coupled Physics)

**State location:** In the 17-element ODE state vector, integrated by RK4.

**Update timing:** Every RK4 sub-step (4 evaluations per tick at sub-step accuracy).

**When to use:** The variable has feedback coupling to neutronics on sub-second timescales, or must be integrated simultaneously with other ODE variables for accuracy.

**Examples in the codebase:**
- **Xenon/Iodine** (`physics/xenon.py`): Xe-135 poisoning directly affects reactivity, and xenon dynamics couple tightly with neutron population.
- **Samarium/Promethium** (`physics/samarium.py`): Sm-149 poisoning affects reactivity. Samarium equilibrium is power-independent (unlike xenon), but the transient dynamics during power changes require ODE coupling.

**Implementation pattern:**
1. Add state variables to `ReactorState` dataclass (new fields + update `to_vector()`/`from_vector()`)
2. Add parameters to `ReactorParams` dataclass
3. Create `physics/<model>.py` with `derivatives()`, `equilibrium()`, optional `reactivity()` functions
4. Wire into `coupled_derivatives()` in `engine/simulation.py`
5. Add reactivity term to `compute_reactivity()` in `physics/reactivity.py`
6. State vector size increases by N elements (one per new ODE variable)

**Performance impact:** Derivatives function is called 4 times per sub-step per tick. Must be computationally lightweight.

### Pattern 2: Auxiliary State (Slow or Decoupled Variables)

**State location:** On the `Simulator` object as instance attributes.

**Update timing:** Euler step before or after RK4, once per tick.

**When to use:** The variable changes on minute+ timescales, or is decoupled from the neutron kinetics ODE system. The variable may feed into the ODE system (e.g., through reactivity) but does not need sub-step accuracy.

**Examples in the codebase:**
- **Boron concentration** (in `Simulator.step()`): Changes at 10 ppm/min (borate) or 5 ppm/min (dilute). Updated via Euler step pre-RK4. Feeds into `compute_reactivity()` as a parameter.
- **Pressurizer** (`physics/pressurizer.py`): Pressure follows T_ave with tau=30s relaxation. Level is instantaneous function of T_ave. Updated via `pressurizer_update()` pre-RK4.

**Implementation pattern:**
1. Add state attributes to `Simulator.__init__()`
2. Add parameters to `ReactorParams` if needed
3. Create `physics/<model>.py` with update function (Euler step)
4. Add Euler update call inside `Simulator.step()` while loop (before or after RK4)
5. If it affects reactivity, pass the value through `SimContext` to `compute_reactivity()`
6. State vector size unchanged

**Performance impact:** Update function called once per tick (not 4x per sub-step). Suitable for heavier computations.

### Pattern 3: Read-Only Observer (Monitoring Systems)

**State location:** External to the Simulator (own class/object).

**Update timing:** Post-frame (after all physics and automation).

**When to use:** The system reads reactor state but must NEVER modify it. Monitoring, evaluation, and diagnostics fall here.

**Examples in the codebase:**
- **Alarm System** (`monitoring/alarms.py`): Takes an immutable `ReactorSnapshot` (NamedTuple), evaluates thresholds with hysteresis, produces alarm state. Never imports `engine/simulation.py`.
- **Scenario Scoring** (`scenarios/scoring.py`): Reads `Simulator` state through its public API, accumulates metrics, produces a `ScoreReport`. Pure observer.

**Implementation pattern:**
1. Create a standalone module with NO imports from `engine/`
2. Define an immutable input type (NamedTuple or frozen dataclass) if strong isolation is needed
3. Provide `evaluate()`/`update()` method called from `app.py` main loop
4. Report results through event log or display API
5. State vector size unchanged. Simulator code unchanged.

**Performance impact:** Called once per frame. Can be heavier since it runs outside the physics loop.

### Decision Guide: Choosing a Pattern

Use this flowchart when deciding how to integrate a new feature:

```
Does the new variable have feedback coupling to neutronics?
  |
  +-- YES: Does it change on sub-second timescales?
  |         |
  |         +-- YES --> Pattern 1: ODE Extension
  |         |           (e.g., Xe-135, Sm-149)
  |         |
  |         +-- NO ---> Pattern 2: Auxiliary State
  |                     (e.g., boron -- affects reactivity but changes slowly)
  |
  +-- NO:  Does it need to modify reactor state?
            |
            +-- YES --> Pattern 2: Auxiliary State
            |           (e.g., pressurizer -- tracks temperature but
            |            doesn't feed back into neutronics)
            |
            +-- NO ---> Pattern 3: Read-Only Observer
                        (e.g., alarms, scoring -- pure consumers)
```

| Question | Pattern 1 | Pattern 2 | Pattern 3 |
|----------|-----------|-----------|-----------|
| Affects reactivity? | Yes | Maybe | No |
| Needs sub-step accuracy? | Yes | No | No |
| Modifies Simulator state? | Yes (via ODE) | Yes (auxiliary) | Never |
| State in ODE vector? | Yes | No | No |
| Example timescale | ms to hours | minutes to hours | N/A |
| RK4 evaluations per tick | 4x per sub-step | 0 | 0 |

---

## Worked Example: Samarium-149 Poisoning Model (Pattern 1: ODE Extension)

This section documents the actual Samarium-149 implementation added in SimLab v2.0 as a concrete case study of the ODE Extension pattern. Samarium-149 is a stable fission product neutron absorber (unlike Xe-135, it does not decay), so it accumulates during operation and is only removed by neutron absorption. After shutdown (n=0), samarium builds monotonically from Pm-149 decay and never decreases.

### Step 1: Constants Added to `constants.py`

The following Samarium-149 nuclear data was added to `src/simlab/constants.py`:

```python
# Samarium-149 / Promethium-149 nuclear data
PM149_HALF_LIFE: float = 53.08 * 3600          # 53.08 hours in seconds
LAMBDA_PM149: float = 0.693 / PM149_HALF_LIFE  # ~3.63e-6 /s

GAMMA_PM149: float = 0.0113                     # Pm-149 cumulative fission yield
SM149_WORTH_FULL_POWER: float = 0.007           # dk/k = 700 pcm at equilibrium

SAMARIUM_SPEED_DEFAULT: float = 360.0           # Magic time scaler (compress ~500hr)
```

### Step 2: Parameters Added to `models/parameters.py`

The `ReactorParams` dataclass was extended with samarium parameters following the xenon parameter pattern:

```python
# Samarium-149 parameters
lambda_Pm: float = LAMBDA_PM149          # Pm-149 decay constant
gamma_Pm_eff: float = LAMBDA_PM149       # Normalized production rate (= lambda_Pm for Pm_eq=1.0 at n=1.0)
sigma_Sm_eff: float = LAMBDA_PM149       # Absorption rate coefficient (= lambda_Pm for Sm_eq=1.0 at n=1.0)
sm_worth_coefficient: float = SM149_WORTH_FULL_POWER  # rho = -coeff * Sm_149
```

The calibration ensures that at full-power equilibrium (n=1.0), both Pm_149=1.0 and Sm_149=1.0 (normalized units).

### Step 3: State Vector Extended in `models/reactor_state.py`

The `ReactorState` dataclass gained two new fields and the state vector grew from 15 to 17 elements:

```python
@dataclass
class ReactorState:
    # ... existing fields ...
    Pm_149: float = 0.0    # Promethium-149 normalized concentration
    Sm_149: float = 0.0    # Samarium-149 normalized concentration
    sim_time: float = 0.0  # Not part of ODE vector
```

**State vector layout** (17 elements):
```
y[0]     = n              neutron population
y[1:7]   = C[1..6]        delayed neutron precursor groups
y[7]     = T_fuel         fuel temperature
y[8]     = T_hot          hot leg temperature
y[9]     = T_cold         cold leg temperature
y[10]    = I_135          iodine-135 concentration
y[11]    = Xe_135         xenon-135 concentration
y[12:15] = D[1..3]        decay heat group inventories
y[15]    = Pm_149         promethium-149 concentration    <-- NEW
y[16]    = Sm_149         samarium-149 concentration      <-- NEW
```

The new elements were appended to the end of the vector. All existing indices remain unchanged, ensuring backward compatibility.

`to_vector()` and `from_vector()` were updated to pack/unpack the new elements. `cold_shutdown()` initializes both to 0.0 (no prior fission). `steady_state()` computes equilibrium values.

### Step 4: Physics Module Created at `physics/samarium.py`

The actual implementation in `src/simlab/physics/samarium.py` provides three functions:

**`samarium_derivatives(n, Pm_149, Sm_149, params, samarium_speed=360.0) -> (dPm_dt, dSm_dt)`**

Implements the Bateman equations with magic time scaler:
```
dPm/dt = gamma_Pm_eff * speed * n  -  lambda_Pm * speed * Pm
dSm/dt = lambda_Pm * speed * Pm    -  sigma_Sm_eff * speed * n * Sm
```

CRITICAL difference from xenon: Sm-149 is STABLE -- no radioactive decay term. The only Sm removal is neutron absorption (`sigma_Sm * n * Sm`). At n=0, `dSm/dt = lambda_Pm * Pm >= 0` -- samarium can only increase after shutdown.

The magic time scaler multiplies ALL rate constants uniformly, preserving equilibrium while compressing transient timescales from ~500 hours to ~1.4 hours at 360x.

**`samarium_equilibrium(n, params) -> (Pm_eq, Sm_eq)`**

At steady state:
- `Pm_eq = gamma_Pm_eff * n / lambda_Pm` (proportional to power)
- `Sm_eq = gamma_Pm_eff / sigma_Sm_eff` (POWER-INDEPENDENT)

The power-independence of `Sm_eq` is a key physical property that distinguishes samarium from xenon. With the normalization calibration, `Sm_eq = 1.0` at any power level.

Returns `(0.0, 0.0)` when coefficients are zeroed (feature disabled via SimConfig).

**`samarium_reactivity(Sm_149, params) -> rho_samarium`**

Maps normalized concentration to dk/k: `rho = -sm_worth_coefficient * Sm_149`. At equilibrium, this is -700 pcm.

### Step 5: Wired into `coupled_derivatives()` in `engine/simulation.py`

The integration required four changes:

1. **Import:** `from simlab.physics.samarium import samarium_derivatives, samarium_reactivity`

2. **Unpack** Pm_149 from `y[15]` and Sm_149 from `y[16]`

3. **Reactivity:** Sm_149 was added as a keyword argument to `compute_reactivity()`:
   ```python
   rho = compute_reactivity(rod1, rod2, T_fuel, T_ave, Xe_135, params,
                            Sm_149=Sm_149, boron_ppm=sim_context.boron_ppm)
   ```

4. **Derivatives:** Call `samarium_derivatives()` and pack `dPm_dt, dSm_dt` at the end of the 17-element return vector.

### Step 6: Simulator Class Updated

- `__init__()`: Applies coefficient zeroing when `config.enable_samarium` is False
- `initialize_at_power()`: Computes samarium equilibrium and includes `rho_samarium` in the rod positioning calculation
- `get_samarium_worth()`: Convenience getter returning current samarium reactivity
- `set_samarium_speed()`: Sets the magic time scaler
- `SimContext`: Extended with `samarium_speed` attribute

### Step 7: Feature Toggle via Coefficient Zeroing

When `SimConfig(enable_samarium=False)`:
```python
self.params.gamma_Pm_eff = 0.0
self.params.sigma_Sm_eff = 0.0
self.params.sm_worth_coefficient = 0.0
```

With zeroed coefficients, the derivatives compute `dPm/dt = 0*n - 0*Pm = 0` and `dSm/dt = 0*Pm - 0*n*Sm = 0`. The Pm_149 and Sm_149 elements remain in the 17-element vector but stay at 0.0 forever. No runtime branching needed.

---

## Checklist: Files Modified When Adding a Physics Model

The files to modify depend on which integration pattern you are using:

### Pattern 1: ODE Extension

| # | File | What to add |
|---|------|-------------|
| 1 | `src/simlab/constants.py` | Nuclear data constants (half-lives, yields, worth) |
| 2 | `src/simlab/models/parameters.py` | Parameters in `ReactorParams` dataclass |
| 3 | `src/simlab/models/reactor_state.py` | Fields in `ReactorState`, update `to_vector()`, `from_vector()`, `cold_shutdown()`, `steady_state()` |
| 4 | `src/simlab/physics/<new_model>.py` | New module: derivatives, equilibrium, reactivity functions, `__main__` self-test |
| 5 | `src/simlab/engine/simulation.py` | Import, unpack, call, pack in `coupled_derivatives()`; update `Simulator` methods |
| 6 | `src/simlab/physics/reactivity.py` | Add new reactivity term to `compute_reactivity()` and `reactivity_breakdown()` |
| 7 | `src/simlab/config.py` | (Optional) Add enable flag to `SimConfig` |
| 8 | `src/simlab/terminal/display.py` | (Optional) Add gauge/value display for the new model |

The state vector size increases by N elements (one per new ODE variable). All existing code continues to work as long as `to_vector()` / `from_vector()` remain consistent with `coupled_derivatives()`.

### Pattern 2: Auxiliary State

| # | File | What to add |
|---|------|-------------|
| 1 | `src/simlab/constants.py` | (If needed) Default parameter values |
| 2 | `src/simlab/models/parameters.py` | Parameters in `ReactorParams` dataclass |
| 3 | `src/simlab/physics/<new_model>.py` | New module: update function (Euler step), `__main__` self-test |
| 4 | `src/simlab/engine/simulation.py` | Add state attributes to `Simulator.__init__()`, add Euler call in `step()` while loop |
| 5 | `src/simlab/engine/simulation.py` | (If reactivity) Pass value through `SimContext` to `compute_reactivity()` |
| 6 | `src/simlab/config.py` | (Optional) Add enable flag to `SimConfig` |
| 7 | `src/simlab/persistence.py` | (Optional) Add fields to save/load/migrate |

State vector size is unchanged. The Simulator object gains new attributes.

### Pattern 3: Read-Only Observer

| # | File | What to add |
|---|------|-------------|
| 1 | `src/simlab/<package>/<new_observer>.py` | New module: standalone class, NO imports from `engine/` |
| 2 | `src/simlab/terminal/app.py` | Instantiate observer, call evaluate/update each frame |
| 3 | `src/simlab/terminal/display.py` | (Optional) Add display region for observer output |
| 4 | `src/simlab/terminal/input_handler.py` | (Optional) Add key bindings for observer interaction |

State vector and Simulator code are unchanged.

---

**Previous:** [Data Flow](03-data-flow.md) | **Next:** [Adding a New Scenario](05-extending-scenarios.md)
