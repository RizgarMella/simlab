# Chapter 1: Architecture Overview

SimLab is a zero-dimensional Pressurized Water Reactor (PWR) training simulator written in pure Python. It couples a 17-element ODE system (point kinetics, thermal-hydraulics, xenon/iodine dynamics, samarium/promethium dynamics, and decay heat) with a real-time curses terminal interface to produce an interactive reactor control experience. The entire codebase runs single-threaded with no external dependencies beyond the Python standard library (plus `windows-curses` on Windows).

## Component Diagram

The simulator is organized into 8 packages plus three top-level modules, totaling 42 source files:

```
simlab/
|
|-- __init__.py           Package marker, version string
|-- __main__.py           Module entry: python -m simlab
|-- main.py               CLI parsing, test harness, entry point
|-- constants.py          Nuclear constants (Keepin 6-group, xenon, samarium, boron, decay heat, detectors)
|-- config.py             SimConfig feature toggle dataclass (v1/v2 mode control)
|-- persistence.py        Save/load reactor state to/from JSON files
|
|-- models/               Data layer
|   |-- parameters.py     ReactorParams dataclass (50+ fields)
|   +-- reactor_state.py  ReactorState dataclass (17-element state vector)
|
|-- physics/              Pure-function physics modules (10 modules)
|   |-- neutronics.py     Point kinetics (dn/dt, dC/dt)
|   |-- reactivity.py     Reactivity summation (rods + feedback + xenon + samarium + boron)
|   |-- control_rods.py   Rod worth curves, ControlRodGroup class
|   |-- thermal.py        3-node thermal-hydraulics (dT/dt)
|   |-- steam_generator.py SG heat removal
|   |-- xenon.py          Xenon/Iodine dynamics (dI/dt, dXe/dt)
|   |-- samarium.py       Samarium-149/Promethium-149 dynamics (dPm/dt, dSm/dt)
|   |-- pressurizer.py    Pressurizer pressure and level first-order dynamics
|   |-- decay_heat.py     3-group decay heat (dD/dt)
|   +-- instruments.py    Detector range readings
|
|-- engine/               ODE solver and simulation loop
|   |-- integrator.py     RK4 single-step solver + vector math
|   +-- simulation.py     Coupled ODE system, Simulator class, SimContext
|
|-- terminal/             Curses UI (5 modules)
|   |-- app.py            Main loop (frame sequence, mode dispatch, alarm/scoring wiring)
|   |-- display.py        Screen layout manager, render_frame (8 regions, MIN_HEIGHT=32)
|   |-- gauges.py         Gauge drawing primitives, color management
|   |-- event_log.py      Circular buffer event log
|   +-- input_handler.py  Keyboard mapping (17 key bindings) and command dispatch
|
|-- monitoring/           Alarm and annunciator system
|   +-- alarms.py         AlarmSystem, ReactorSnapshot, hysteresis deadbands
|
|-- automation/           Automated procedures (3 scripts + manager)
|   |-- go_critical.py    Go-critical state machine
|   |-- power_ascension.py Power ascension ramp state machine
|   |-- load_follow.py    Load follow tracking state machine
|   +-- manager.py        AutomationManager with mutual exclusion
|
+-- scenarios/            Mission definitions and scoring
    |-- __init__.py       SCENARIOS list, re-exports
    |-- base.py           ScenarioDefinition base, ObjectiveStatus, SimMode
    |-- scoring.py        ScenarioScorer base, ScoreReport, ScoreEntry
    |-- startup_to_power.py     Scenario 1
    |-- xenon_transient.py      Scenario 2
    +-- emergency_shutdown.py   Scenario 3
```

## Dependency and Data Flow Diagram

The packages form a layered dependency graph. Data flows from the models layer through physics computations, into the engine, and out to the terminal display. The v2 architecture adds three integration patterns for extending the physics system:

```
                 +------------------+
                 |   constants.py   |   Nuclear data (read-only)
                 +--------+---------+
                          |
                 +--------v---------+
                 |   config.py      |   SimConfig feature toggle (leaf module)
                 +--------+---------+
                          |
                 +--------v---------+
                 |     models/      |   ReactorParams, ReactorState
                 | parameters.py   |   (data layer -- no physics logic)
                 | reactor_state.py |   (17-element state vector)
                 +--------+---------+
                          |
    +---------------------+---------------------+
    |                     |                     |
    |  ODE-Coupled        |  Auxiliary State    |
    |  (in RK4 vector)    |  (outside RK4)     |
    |                     |                     |
    v                     v                     v
+---+----------------+ +--+-----------------+ +-+-----------------+
|    physics/        | |    physics/        | |   physics/        |
| neutronics         | | pressurizer        | |                   |
| reactivity         | |                   | |                   |
| control_rods       | | (Euler step       | |                   |
| thermal            | |  pre/post RK4)    | |                   |
| steam_generator    | |                   | |                   |
| xenon              | +-------------------+ |                   |
| samarium           |                       |                   |
| decay_heat         |   Boron (Euler step   |                   |
| instruments        |   on Simulator)       |                   |
+---+----------------+                       |                   |
    |                                         +---------+---------+
    +---------------------+                             |
                          |                             |
                 +--------v---------+                   |
                 |     engine/      |   coupled_derivatives + RK4
                 | integrator.py    |   Simulator owns state + rods +
                 | simulation.py    |   boron + pressurizer auxiliary
                 +--------+---------+
                          |
          +---------------+---------------+
          |               |               |
          |  Read-Only Observers          |
          |  (pure snapshot consumers)    |
          |               |               |
+---------v----+ +--------v-------+ +-----v-----------+
| automation/  | | monitoring/    | |   terminal/     |
| go_critical  | | alarms.py      | |   app           |
| power_       | | (ReactorSnap-  | |   display       |
|  ascension   | |  shot, pure    | |   gauges        |
| load_follow  | |  observer)     | |   event_log     |
| manager      | +----------------+ |   input_handler |
+--------------+                    +-----------------+
          |               |               |
+---------v----+ +--------v-------+       |
|  scenarios/  | | scenarios/     |       |
|  base        | | scoring.py     |       |
|  startup_to_ | | (ScenarioScorer|       |
|    power     | |  pure observer)|       |
|  xenon_      | +----------------+       |
|    transient |                          |
|  emergency_  |                          |
|    shutdown  |                          |
+--------------+                          |
          |               |               |
          +---------------+---------------+
                          |
                 +--------v---------+
                 |     main.py      |   Entry point, CLI parsing,
                 |  persistence.py  |   SimConfig flags, --load
                 +------------------+
```

**Key dependency rules:**
- `constants.py` and `config.py` are leaf modules (no simlab imports)
- `models/` depends only on `constants.py`
- `physics/` depends on `models/` (and `constants.py` indirectly)
- `engine/` depends on `physics/`, `models/`, and `config.py`
- `monitoring/` is standalone (no simlab imports) -- enforces pure observer at API level
- `terminal/`, `automation/`, and `scenarios/` depend on `engine/`
- `persistence.py` depends on `config.py` only
- `main.py` wires everything together at the top level

## Three Integration Patterns

The v2 architecture established three distinct patterns for integrating new physics and monitoring features into the simulator. Each pattern has different coupling characteristics:

| Pattern | State Location | Update Timing | Coupling | Examples |
|---------|---------------|--------------|----------|----------|
| **ODE Extension** | In 17-element state vector | Inside RK4 (sub-step accurate) | Bidirectional with neutronics | Xenon/Iodine, Samarium/Promethium |
| **Auxiliary State** | On Simulator object | Euler step pre-RK4 | One-way into reactivity | Boron, Pressurizer |
| **Read-Only Observer** | External to Simulator | Post-frame, reads snapshot | None (pure consumer) | Alarms, Scoring |

**ODE Extension** is used when a variable has fast feedback coupling to the neutronics on sub-second timescales. The variable lives in the state vector and participates in the RK4 integration, ensuring sub-step accuracy for the coupled system.

**Auxiliary State** is used for variables that change on minute+ timescales or are decoupled from the RK4 integration. These are updated with a simple Euler step before (or after) the RK4 loop. Boron concentration changes at 10 ppm/min (borate) or 5 ppm/min (dilute) -- far slower than the 5ms physics timestep. Pressurizer pressure/level tracks average coolant temperature with a 30-second relaxation constant.

**Read-Only Observer** is used for systems that must never modify reactor state. The alarm system receives an immutable `ReactorSnapshot` (NamedTuple) and produces alarm evaluations. The scoring system reads `Simulator` state through its public API but never writes to it. This pattern enforces separation at the API level.

## SimConfig Feature Toggle Architecture

SimLab v2 introduced a `SimConfig` dataclass that controls which physics features are active. The toggle mechanism uses **coefficient zeroing at initialization time**, not runtime branching. This is a critical design decision that ensures zero performance overhead in the ODE integration hot path.

### SimConfig Dataclass

`SimConfig` in `src/simlab/config.py` has four boolean flags:

| Flag | Default | Controls |
|------|---------|----------|
| `enable_boron` | `True` | Boron concentration control and boron reactivity term |
| `enable_samarium` | `True` | Pm-149/Sm-149 fission product dynamics |
| `enable_pressurizer` | `True` | Pressurizer pressure/level tracking |
| `enable_alarms` | `True` | Alarm/annunciator monitoring system |

Two factory classmethods provide convenience constructors:
- `SimConfig.v1_mode()` -- all four flags `False` (identical to v1.0 behavior)
- `SimConfig.v2_mode()` -- all four flags `True` (default)

### Coefficient Zeroing Pattern

When a feature is disabled, its physics coefficients are set to 0.0 during `Simulator.__init__()`:

```
SimConfig(enable_samarium=False)
  -> Simulator.__init__()
    -> params.gamma_Pm_eff = 0.0
    -> params.sigma_Sm_eff = 0.0
    -> params.sm_worth_coefficient = 0.0
```

With zeroed coefficients:
- `samarium_derivatives()` computes `dPm/dt = 0*n - 0*Pm = 0` and `dSm/dt = 0*Pm - 0*n*Sm = 0`
- `samarium_reactivity()` returns `-0.0 * Sm = 0`
- The Pm_149 and Sm_149 elements remain in the 17-element vector but stay at 0.0 forever

**Why this matters:** The ODE hot path (`coupled_derivatives`) executes the same code regardless of which features are enabled. There are no `if config.enable_samarium:` branches inside the integration loop. The physics modules receive zeroed parameters and naturally produce zero contributions. This means:
- Zero runtime overhead for disabled features
- No branch prediction misses in the inner loop
- Same code path for all configurations (fewer bugs from untested branches)

### Threading Pattern

```
CLI (main.py) -> parses --v1, --no-boron, etc. -> creates SimConfig
  -> passed to Simulator.__init__(config=config)
    -> coefficient zeroing applied at init
      -> SimConfig stored as sim.config for persistence
```

## Package Overview

| Package / Module | Purpose |
|-----------------|---------|
| `constants.py` | Nuclear constants: Keepin 6-group delayed neutron data, xenon/iodine/samarium nuclear data, boron constants, pressurizer defaults, decay heat group parameters, detector range boundaries |
| `config.py` | `SimConfig` dataclass with 4 boolean feature flags and `v1_mode()`/`v2_mode()` factory classmethods |
| `models/` | Data layer: `ReactorParams` (all 50+ physical constants as a dataclass), `ReactorState` (17-element ODE state with pack/unpack methods) |
| `physics/` | Ten stateless physics computation modules. Each takes `ReactorParams` and state variables, returns derivatives or computed values. `ControlRodGroup` is the one stateful class (tracks rod position and SCRAM state) |
| `engine/` | ODE integration: `rk4_step` (classic 4th-order Runge-Kutta), `coupled_derivatives` (wires all physics into one 17-element derivative function), `Simulator` (owns state, rods, boron/pressurizer auxiliary state, accumulator, and the step loop) |
| `terminal/` | Curses terminal interface: `app.py` runs the main loop at ~10 FPS with alarm evaluation and scoring, `display.py` manages 8 screen regions (MIN_HEIGHT=32), `gauges.py` provides drawing primitives, `event_log.py` stores timestamped messages, `input_handler.py` maps 17 key bindings to simulator commands |
| `monitoring/` | `AlarmSystem` with hysteresis deadbands: takes immutable `ReactorSnapshot` (NamedTuple), evaluates 11 default alarm thresholds, tracks CLEAR/ACTIVE/ACKNOWLEDGED states. Pure observer -- never imports engine |
| `automation/` | Four automation modules: `GoCriticalAutomaton` (startup), `PowerAscensionAutomaton` (ramp to target), `LoadFollowAutomaton` (track target), `AutomationManager` (mutual exclusion, unified dispatch). All duck-typed with start/abort/step/is_active interface |
| `scenarios/` | Three predefined missions (`StartupToPower`, `XenonTransient`, `EmergencyShutdown`) inheriting from `ScenarioDefinition`, plus `ScenarioScorer` base class and `ScoreReport` for performance evaluation |
| `persistence.py` | Save/load reactor state: `save_state()` extracts ~35 fields to flat dict, `save_to_file()` writes timestamped JSON, `load_from_file()` reads with migration, `migrate_save()` fills v1-to-v2 defaults |
| `main.py` | CLI entry point: parses `--test`, `--scenario N`, `--v1`, `--no-boron`, `--no-samarium`, `--no-pressurizer`, `--no-alarms`, `--load FILE` |

## Design Principles

The following architectural decisions govern the codebase:

### Pure Python, No External Dependencies

The entire simulator runs on the Python standard library. No NumPy, SciPy, or other scientific libraries are used. Vector math is done with plain `list[float]` and list comprehensions. The only exception is `windows-curses` on Windows (which provides the standard `curses` module that ships with Python on other platforms).

**Rationale:** Eliminates dependency management, makes the project easy to clone and run, and keeps the physics code transparent and educational.

### Normalized Units

All physics quantities use normalized, dimensionless units where possible:

- Neutron population `n`: 0.0 = shutdown, 1.0 = full rated power
- Temperatures: degrees Celsius (degC)
- Reactivity: dk/k (dimensionless). 1 pcm = 1e-5 dk/k
- Xenon/Iodine concentrations: normalized so 1.0 = full-power equilibrium
- Samarium/Promethium concentrations: normalized so 1.0 = full-power equilibrium
- Decay heat groups: normalized inventories
- Pressurizer pressure: psi (operator-familiar for US PWR training)
- Pressurizer level: percent (%)

**Rationale:** Normalized units eliminate scale factors in equations, reduce numerical conditioning issues, and make gauge displays intuitive. Pressurizer uses PSI for operator familiarity.

### Pure Functions for Physics, Stateful Wrapper Classes

Physics computation modules (`neutronics.py`, `thermal.py`, `xenon.py`, `samarium.py`, `pressurizer.py`, `decay_heat.py`, `steam_generator.py`, `instruments.py`) expose pure functions that take parameters and state values, returning derivatives or computed values. They do not read or modify global state.

`ControlRodGroup` is the exception -- it is a stateful class that tracks rod position and SCRAM progress. `Simulator` is the top-level stateful class that owns the `ReactorState`, rod groups, auxiliary state (boron, pressurizer), and integration loop.

The **read-only observer pattern** extends this principle to monitoring systems: `AlarmSystem` and `ScenarioScorer` receive reactor state through immutable snapshots or read-only API access, enforcing separation at the type level.

**Rationale:** Pure functions are easy to test (each module has a `__main__` self-test block), easy to reason about, and easy to compose into the coupled ODE system. The observer pattern prevents accidental state mutation from monitoring subsystems.

### State Vector Pattern

The reactor state is represented in two forms:

1. **`ReactorState` dataclass**: Named fields (`n`, `precursors`, `T_fuel`, `T_hot`, `T_cold`, `I_135`, `Xe_135`, `decay_groups`, `Pm_149`, `Sm_149`, `sim_time`) for readable access
2. **17-element `list[float]`**: Flat vector `[n, C1..C6, T_fuel, T_hot, T_cold, I_135, Xe_135, D1..D3, Pm_149, Sm_149]` for the ODE solver

`to_vector()` and `from_vector()` convert between the two representations. The coupled derivative function `coupled_derivatives()` takes and returns the flat vector form. `sim_time` is tracked separately (not part of the ODE state). Boron concentration, pressurizer state, and alarm state are auxiliary (not part of the ODE vector).

**Rationale:** The ODE solver needs a flat vector; the rest of the code needs named fields. The conversion methods keep both representations in sync. Auxiliary state variables that change on slower timescales are kept outside the ODE vector to avoid unnecessary stiffness.

### Fix Your Timestep Accumulator Pattern

The simulation loop uses a frame-rate-independent accumulator:

1. `wall_dt * time_warp` gives `sim_dt` (clamped to `MAX_FRAME_TIME` for spiral-of-death prevention)
2. `sim_dt` is added to the accumulator
3. While `accumulator >= dt`: update auxiliary state (boron, pressurizer), take one RK4 step with fixed `dt` (5ms), drain `dt` from accumulator

This ensures physics runs at a fixed timestep regardless of frame rate, and time warp accelerates simulation by feeding more simulated time per wall-clock frame.

**Rationale:** Fixed-timestep integration avoids numerical instability from variable timesteps. The accumulator pattern is standard in game physics.

### Single-Threaded Design

Everything -- input polling, physics stepping, boron/pressurizer auxiliary updates, automation, alarm evaluation, scenario scoring, and curses rendering -- runs on a single thread in sequence each frame. `stdscr.timeout(100)` provides non-blocking input polling at approximately 10 FPS.

**Rationale:** The `curses` library is not thread-safe. A single-threaded design eliminates race conditions, mutex complexity, and curses rendering corruption.

## Navigation

- **Previous:** [Developer Manual Index](README.md)
- **Next:** [Chapter 2: Module Reference](02-module-reference.md)

---

*SimLab Developer Manual -- Chapter 1: Architecture Overview*
