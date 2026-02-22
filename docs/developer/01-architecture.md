# Chapter 1: Architecture Overview

SimLab is a zero-dimensional Pressurized Water Reactor (PWR) training simulator written in pure Python. It couples a 15-element ODE system (point kinetics, thermal-hydraulics, xenon/iodine dynamics, and decay heat) with a real-time curses terminal interface to produce an interactive reactor control experience. The entire codebase runs single-threaded with no external dependencies beyond the Python standard library (plus `windows-curses` on Windows).

## Component Diagram

The simulator is organized into 6 packages plus two top-level modules:

```
simlab/
|
|-- __init__.py           Package marker, version string
|-- __main__.py           Module entry: python -m simlab
|-- main.py               CLI parsing, test harness, entry point
|-- constants.py          Nuclear constants (Keepin 6-group, xenon, decay heat, detectors)
|
|-- models/               Data layer
|   |-- parameters.py     ReactorParams dataclass (40+ fields)
|   +-- reactor_state.py  ReactorState dataclass (15-element state vector)
|
|-- physics/              Pure-function physics modules (8 modules)
|   |-- neutronics.py     Point kinetics (dn/dt, dC/dt)
|   |-- reactivity.py     Reactivity summation (rods + feedback + xenon)
|   |-- control_rods.py   Rod worth curves, ControlRodGroup class
|   |-- thermal.py        3-node thermal-hydraulics (dT/dt)
|   |-- steam_generator.py SG heat removal
|   |-- xenon.py          Xenon/Iodine dynamics (dI/dt, dXe/dt)
|   |-- decay_heat.py     3-group decay heat (dD/dt)
|   +-- instruments.py    Detector range readings
|
|-- engine/               ODE solver and simulation loop
|   |-- integrator.py     RK4 single-step solver + vector math
|   +-- simulation.py     Coupled ODE system, Simulator class
|
|-- terminal/             Curses UI (5 modules)
|   |-- app.py            Main loop (frame sequence, mode dispatch)
|   |-- display.py        Screen layout manager, render_frame
|   |-- gauges.py         Gauge drawing primitives, color management
|   |-- event_log.py      Circular buffer event log
|   +-- input_handler.py  Keyboard mapping and command dispatch
|
|-- automation/           Automated procedures
|   +-- go_critical.py    Go-critical state machine
|
+-- scenarios/            Mission definitions
    |-- __init__.py       SCENARIOS list, re-exports
    |-- base.py           ScenarioDefinition base, ObjectiveStatus, SimMode
    |-- startup_to_power.py     Scenario 1
    |-- xenon_transient.py      Scenario 2
    +-- emergency_shutdown.py   Scenario 3
```

## Dependency and Data Flow Diagram

The packages form a layered dependency graph. Data flows from the models layer through physics computations, into the engine, and out to the terminal display:

```
                 +------------------+
                 |   constants.py   |   Nuclear data (read-only)
                 +--------+---------+
                          |
                 +--------v---------+
                 |     models/      |   ReactorParams, ReactorState
                 | parameters.py   |   (data layer -- no physics logic)
                 | reactor_state.py |
                 +--------+---------+
                          |
                 +--------v---------+
                 |    physics/      |   8 pure-function modules
                 | neutronics       |   (stateless computation)
                 | reactivity       |
                 | control_rods     |   ControlRodGroup is the one
                 | thermal          |   stateful physics class
                 | steam_generator  |
                 | xenon            |
                 | decay_heat       |
                 | instruments      |
                 +--------+---------+
                          |
                 +--------v---------+
                 |     engine/      |   coupled_derivatives + RK4
                 | integrator.py    |   Simulator owns state + rods
                 | simulation.py    |
                 +--------+---------+
                          |
          +---------------+---------------+
          |               |               |
+---------v----+ +--------v-------+ +-----v-----------+
| automation/  | |  scenarios/    | |   terminal/     |
| go_critical  | |  base          | |   app           |
|              | |  startup_to_   | |   display       |
|              | |    power       | |   gauges        |
|              | |  xenon_        | |   event_log     |
|              | |    transient   | |   input_handler |
|              | |  emergency_    | |                 |
|              | |    shutdown    | |                 |
+--------------+ +----------------+ +-----------------+
          |               |               |
          +---------------+---------------+
                          |
                 +--------v---------+
                 |     main.py      |   Entry point, CLI parsing
                 +------------------+
```

**Key dependency rules:**
- `models/` depends only on `constants.py`
- `physics/` depends on `models/` (and `constants.py` indirectly)
- `engine/` depends on `physics/` and `models/`
- `terminal/`, `automation/`, and `scenarios/` depend on `engine/`
- `main.py` wires everything together at the top level

## Package Overview

| Package / Module | Purpose |
|-----------------|---------|
| `constants.py` | Nuclear constants: Keepin 6-group delayed neutron data, xenon/iodine nuclear data, decay heat group parameters, detector range boundaries |
| `models/` | Data layer: `ReactorParams` (all 40+ physical constants as a dataclass), `ReactorState` (15-element ODE state with pack/unpack methods) |
| `physics/` | Eight stateless physics computation modules. Each takes `ReactorParams` and state variables, returns derivatives or computed values. `ControlRodGroup` is the one stateful class (tracks rod position and SCRAM state) |
| `engine/` | ODE integration: `rk4_step` (classic 4th-order Runge-Kutta), `coupled_derivatives` (wires all physics into one 15-element derivative function), `Simulator` (owns state, rods, accumulator, and the step loop) |
| `terminal/` | Curses terminal interface: `app.py` runs the main loop at ~10 FPS, `display.py` manages screen layout and renders all regions, `gauges.py` provides drawing primitives, `event_log.py` stores timestamped messages, `input_handler.py` maps keys to simulator commands |
| `automation/` | `GoCriticalAutomaton`: a state machine that automates reactor startup by withdrawing rods in adaptive bursts |
| `scenarios/` | Three predefined missions (`StartupToPower`, `XenonTransient`, `EmergencyShutdown`) inheriting from `ScenarioDefinition`, with setup, objective checking, and status text |
| `main.py` | CLI entry point: parses `--test`, `--scenario N`, or launches sandbox mode |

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
- Decay heat groups: normalized inventories

**Rationale:** Normalized units eliminate scale factors in equations, reduce numerical conditioning issues, and make gauge displays intuitive.

### Pure Functions for Physics, Stateful Wrapper Classes

Physics computation modules (`neutronics.py`, `thermal.py`, `xenon.py`, `decay_heat.py`, `steam_generator.py`, `instruments.py`) expose pure functions that take parameters and state values, returning derivatives or computed values. They do not read or modify global state.

`ControlRodGroup` is the exception -- it is a stateful class that tracks rod position and SCRAM progress. `Simulator` is the top-level stateful class that owns the `ReactorState`, rod groups, and integration loop.

**Rationale:** Pure functions are easy to test (each module has a `__main__` self-test block), easy to reason about, and easy to compose into the coupled ODE system.

### State Vector Pattern

The reactor state is represented in two forms:

1. **`ReactorState` dataclass**: Named fields (`n`, `precursors`, `T_fuel`, `T_hot`, `T_cold`, `I_135`, `Xe_135`, `decay_groups`, `sim_time`) for readable access
2. **15-element `list[float]`**: Flat vector `[n, C1..C6, T_fuel, T_hot, T_cold, I_135, Xe_135, D1..D3]` for the ODE solver

`to_vector()` and `from_vector()` convert between the two representations. The coupled derivative function `coupled_derivatives()` takes and returns the flat vector form. `sim_time` is tracked separately (not part of the ODE state).

**Rationale:** The ODE solver needs a flat vector; the rest of the code needs named fields. The conversion methods keep both representations in sync.

### Fix Your Timestep Accumulator Pattern

The simulation loop uses a frame-rate-independent accumulator:

1. `wall_dt * time_warp` gives `sim_dt` (clamped to `MAX_FRAME_TIME` for spiral-of-death prevention)
2. `sim_dt` is added to the accumulator
3. While `accumulator >= dt`: take one RK4 step with fixed `dt` (5ms), drain `dt` from accumulator

This ensures physics runs at a fixed timestep regardless of frame rate, and time warp accelerates simulation by feeding more simulated time per wall-clock frame.

**Rationale:** Fixed-timestep integration avoids numerical instability from variable timesteps. The accumulator pattern is standard in game physics.

### Single-Threaded Design

Everything -- input polling, physics stepping, automation, scenario checking, and curses rendering -- runs on a single thread in sequence each frame. `stdscr.timeout(100)` provides non-blocking input polling at approximately 10 FPS.

**Rationale:** The `curses` library is not thread-safe. A single-threaded design eliminates race conditions, mutex complexity, and curses rendering corruption.

## Navigation

- **Previous:** [Developer Manual Index](README.md)
- **Next:** [Chapter 2: Module Reference](02-module-reference.md)

---

*SimLab Developer Manual -- Chapter 1: Architecture Overview*
