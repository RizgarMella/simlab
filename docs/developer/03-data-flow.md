# Chapter 3: Data Flow

This chapter traces data through the three major paths in the simulator: the physics computation path (how the reactor state evolves), the rendering path (how state becomes pixels on screen), and the input path (how keyboard presses become simulator commands).

## Overview

The simulator has three distinct data flow paths that converge in the main loop:

1. **Physics computation path:** `ReactorParams` + `ReactorState` -> physics modules -> derivatives -> RK4 -> updated `ReactorState`
2. **Rendering path:** `Simulator` state -> `render_frame` -> curses windows -> screen
3. **Input path:** keyboard -> `handle_input` -> `Simulator`/rod/automation commands

All three paths execute sequentially on a single thread each frame. There is no concurrent access to shared state.

---

## Physics Tick Detail

This section walks through exactly what happens during one call to `Simulator.step(wall_dt)` in `src/simlab/engine/simulation.py`.

### Step 1: Time Warp and Accumulator

```
sim_dt = wall_dt * time_warp        # Scale wall-clock time
sim_dt = min(sim_dt, MAX_FRAME_TIME) # Clamp to 0.25s (spiral-of-death prevention)
accumulator += sim_dt                # Add to accumulator
```

The accumulator ensures physics always runs at fixed `dt` (5ms) regardless of frame rate. At `time_warp=1` and 10 FPS, each frame adds ~0.1s to the accumulator, producing ~20 physics ticks per frame. At `time_warp=100`, each frame adds ~10s, producing ~2000 ticks per frame.

### Step 2: Fixed-Timestep Drain Loop

```
while accumulator >= dt:             # dt = 0.005s (5ms)
    ... one physics tick ...
    accumulator -= dt
```

Each iteration of this loop is one physics tick at exactly `dt` seconds of simulation time.

### Step 3: SCRAM Rod Update (Before Physics)

```
rod1.update_scram(dt)
rod2.update_scram(dt)
```

If either rod group is scrammed, its position is updated using the gravity-driven quadratic drop model **before** the physics computation. This ensures the new rod positions are used in the reactivity calculation for this tick.

### Step 4: Adaptive Sub-stepping

```
n_sub = _compute_substeps()          # Check numerical stability
sub_dt = dt / n_sub
```

The method `_compute_substeps()` estimates the fast eigenvalue of the point kinetics equations: `|(rho - beta_total) / Lambda|`. During deep shutdown (SCRAM), this eigenvalue can be very large, requiring smaller timesteps for RK4 stability. The sub-step count is `ceil(dt * eigenvalue / 2.0)`.

At steady state or normal operation, `n_sub = 1` (no sub-stepping needed). During SCRAM with deeply negative reactivity, `n_sub` can reach 5-10.

### Step 5: RK4 Integration with `coupled_derivatives`

```
y = state.to_vector()                # 15-element flat list
t = state.sim_time

for _ in range(n_sub):
    y = rk4_step(coupled_derivatives, t, y, sub_dt, sim_context)
    y[0] = max(y[0], 1e-15)          # Clamp n to positive floor
    t += sub_dt
```

Each `rk4_step` call evaluates `coupled_derivatives` four times (k1, k2, k3, k4) to produce the O(h^4) accurate result. See the coupling diagram below for what happens inside `coupled_derivatives`.

### Step 6: State Update

```
state = ReactorState.from_vector(y, state.sim_time + dt)
accumulator -= dt
```

The updated 15-element vector is unpacked back into a `ReactorState` dataclass, and the simulation clock advances by `dt`.

---

## Coupling Diagram: Inside `coupled_derivatives`

The function `coupled_derivatives(t, y, sim_context)` in `src/simlab/engine/simulation.py` is the heart of the physics system. It computes all 15 derivatives in a specific order because some outputs feed into later computations:

```
                    +-------------------+
                    | Unpack state      |
                    | vector (15 elem)  |
                    +---+---+---+---+---+
                        |   |   |   |
              n  T_fuel T_hot T_cold Xe_135 I_135 decay_groups precursors
              |    |      |     |      |      |        |           |
              |    |      |     |      |      |        |           |
              |    |      +--+--+      |      |        |           |
              |    |         |         |      |        |           |
              |    |      T_ave        |      |        |           |
              |    |         |         |      |        |           |
              v    v         v         v      |        |           |
         +----+----+---------+---------+      |        |           |
         | compute_reactivity          |      |        |           |
         | rod1, rod2 -> rod worth     |      |        |           |
         | T_fuel -> Doppler feedback  |      |        |           |
         | T_ave -> moderator feedback |      |        |           |
         | Xe_135 -> xenon poisoning   |      |        |           |
         +-------------+--+-----------+      |        |           |
                        |                     |        |           |
                       rho (total)            |        |           |
                        |                     |        |           |
              +---------v----------+          |        |           |
              | neutronics_        |          |        |           |
              | derivatives        |<---------+--------+-----------+
              | (n, precursors,    |          |        |       n, precursors
              |  rho, params)      |          |        |
              +---+--------+-------+          |        |
                  |        |                  |        |
               dn/dt    dC/dt (6)             |        |
                  |                            |        |
              +---v--+                         |        |
              |  n   |                         |        |
              +--+---+                         |        |
                 |                              |        |
    +------------+-------------+               |        |
    |            |             |               |        |
    v            v             v               |        |
+---+----+ +----+------+ +----+----------+    |        |
| xenon_ | | decay_    | |              |    |        |
| derivs | | heat_     | |              |    |        |
| (n,    | | derivs    | |              |    |        |
|  I,Xe) | | (n,D_i)   | |              |    |        |
+---+----+ +----+------+ |              |    |        |
    |            |         |              |    |        |
 dI/dt        dD/dt (3)   |              |    |        |
 dXe/dt          |         |              |    |        |
                 v         |              |    |        |
         +-------+------+  |              |    |        |
         | total_decay_  |  |              |    |        |
         | heat_fraction |  |              |    |        |
         +-------+------+  |              |    |        |
                 |          |              |    |        |
              Q_decay       |              |    |        |
                 |          |              |    |        |
                 |    +-----v--------+     |    |        |
                 |    | sg_heat_     |     |    |        |
                 |    | removal      |     |    |        |
                 |    | (T_hot,      |     |    |        |
                 |    |  T_secondary)|     |    |        |
                 |    +-----+--------+     |    |        |
                 |          |              |    |        |
                 |        Q_sg             |    |        |
                 |          |              |    |        |
                 v          v              |    |        |
         +-------+----------+-------+     |    |        |
         | thermal_derivatives      |     |    |        |
         | (n, T_fuel, T_hot,       |     |    |        |
         |  T_cold, Q_sg, Q_decay)  |     |    |        |
         +---+--------+--------+---+     |    |        |
             |        |        |          |    |        |
          dTf/dt   dTh/dt   dTc/dt       |    |        |
             |        |        |          |    |        |
             +--------+--------+----------+----+--------+
                               |
                    +----------v-----------+
                    | Pack derivatives     |
                    | into 15-element      |
                    | vector               |
                    +----------------------+

Output: [dn/dt, dC1..dC6, dTf/dt, dTh/dt, dTc/dt, dI/dt, dXe/dt, dD1..dD3]
```

### Key Coupling Paths

The physics modules are not independent -- they couple through shared variables:

| Source | Feeds Into | Coupling Variable |
|--------|-----------|-------------------|
| `n` (neutron population) | `xenon_derivatives` | Fission rate drives I-135/Xe-135 production |
| `n` (neutron population) | `decay_heat_derivatives` | Fission rate drives decay heat accumulation |
| `Xe_135` | `compute_reactivity` | Xenon poisoning reduces reactivity |
| `decay_groups` -> `total_decay_heat_fraction` | `thermal_derivatives` | Decay heat `Q_decay` adds to fuel node heat source |
| `T_fuel` | `compute_reactivity` | Doppler feedback (negative, stabilizing) |
| `T_ave` (from `T_hot`, `T_cold`) | `compute_reactivity` | Moderator feedback (negative, stabilizing) |
| `rod1.position`, `rod2.position` | `compute_reactivity` | Rod worth (S-curve integral) |
| `T_hot` | `sg_heat_removal` | Hot leg temp drives SG heat transfer |
| `Q_sg` (from SG) | `thermal_derivatives` | Cold leg cooling term |

This coupling creates the self-regulating behavior of the reactor. For example:
- Power increases -> fuel temp rises -> Doppler feedback inserts negative reactivity -> power self-limits
- Power decreases -> xenon builds up (from iodine decay) -> xenon adds negative reactivity -> further power decrease (xenon dead time)
- SCRAM -> rods insert -> deeply negative reactivity -> rapid power drop -> delayed neutrons sustain brief power tail

---

## Frame Loop Detail

This section walks through one iteration of `main_loop` in `src/simlab/terminal/app.py`.

### 1. Measure Wall-Clock Delta

```python
now = time.perf_counter()
wall_dt = now - prev_time
prev_time = now
```

`perf_counter()` provides high-resolution monotonic timing. `wall_dt` is typically ~0.1s (100ms) at the 10 FPS frame rate set by `stdscr.timeout(100)`.

### 2. Advance Physics

```python
sim.step(wall_dt)
```

Calls `Simulator.step()` as described in the Physics Tick Detail above. This may run tens to thousands of RK4 ticks depending on time warp.

### 3. Step Go-Critical Automation

```python
if go_critical.is_active:
    go_critical.step(sim, wall_dt, event_log)
```

If the operator has activated the go-critical automation (G key), the `GoCriticalAutomaton` state machine advances one step. During `WITHDRAWING`, it calls `sim.rod1.step_out()` (rate-limited). During `PAUSE_MONITOR`, it counts down a pause timer and adapts burst size based on reactivity.

### 4. Check Scenario Objective

```python
if mode == SimMode.SCENARIO and scenario is not None:
    status = scenario.check_objective(sim)
    if status == ObjectiveStatus.SUCCESS and not mission_complete_logged:
        event_log.add(sim.state.sim_time, "*** MISSION COMPLETE ***")
    elif status == ObjectiveStatus.FAILED and not mission_failed_logged:
        event_log.add(sim.state.sim_time, "*** MISSION FAILED ***")
```

In scenario mode, the scenario's `check_objective()` method is called each frame. It reads simulator state (power, temperatures, rod positions, SCRAM status) and returns `IN_PROGRESS`, `SUCCESS`, or `FAILED`.

### 5. Process Keyboard Input

```python
key = stdscr.getch()
if key != -1:
    if not handle_input(key, sim, event_log, wall_dt, go_critical):
        break  # User pressed quit
```

`getch()` returns -1 if no key was pressed (non-blocking mode). `handle_input` looks up the key in `KEY_MAP` and dispatches the corresponding action (rod step, throttle change, SCRAM, etc.).

### 6. Handle Terminal Resize

```python
if key == curses.KEY_RESIZE:
    stdscr.clear()
    layout.recreate(stdscr)
```

On terminal resize, all curses windows are destroyed and recreated with the new dimensions. If the terminal becomes too small, a `TerminalTooSmall` exception is caught and the frame is skipped.

### 7. Build Mode Text

```python
mode_text = ""
if mode == SimMode.SCENARIO and scenario is not None:
    mode_text = f"SCENARIO: {scenario.name}  |  {scenario.objective_text}"
    status_text = scenario.get_status_text()
    if status_text:
        mode_text += f"  |  {status_text}"

if go_critical.is_active:
    mode_text += "  [AUTO: GO CRITICAL]"
```

The mode text string is displayed in the header region and shows the current scenario name, objective, progress, and automation status.

### 8. Render Display

```python
render_frame(layout, sim, event_log, mode_text)
```

`render_frame()` in `src/simlab/terminal/display.py` extracts all display values from the `Simulator`, calls sub-render functions for each screen region (header, power, temperatures, rods, steam/xenon, event log, legend), and finishes with `curses.doupdate()` for an atomic screen update.

The render path reads but never modifies simulator state. It is purely a consumer of the current `Simulator` snapshot.

### Complete Frame Sequence Diagram

```
  wall_dt = perf_counter delta
       |
       v
  sim.step(wall_dt)                    Physics computation
       |                                (may run 20-2000 RK4 ticks)
       v
  go_critical.step(sim, wall_dt)       Automation (if active)
       |
       v
  scenario.check_objective(sim)        Mission check (if scenario)
       |
       v
  key = stdscr.getch()                 Input polling
       |
       v
  handle_input(key, sim, ...)          Command dispatch
       |
       v
  layout.recreate (if KEY_RESIZE)      Resize handling
       |
       v
  build mode_text                      UI text assembly
       |
       v
  render_frame(layout, sim, ...)       Screen rendering
       |
       v
  curses.doupdate()                    Atomic screen update
```

---

## State Initialization Paths

The simulator supports two initialization modes, both producing a consistent `ReactorState`:

### Cold Shutdown (Default)

```
Simulator.__init__()
  -> ReactorState.cold_shutdown(params)
     -> n = source * Lambda / |core_excess|      (subcritical equilibrium)
     -> C_i = beta_i * n / (Lambda * lambda_i)   (precursor equilibrium)
     -> T_fuel = T_hot = T_cold = T_cool_ref     (cold)
     -> I_135 = Xe_135 = 0                        (no prior operation)
     -> decay_groups = [0, 0, 0]                   (no prior operation)
  -> rod1.position = 0, rod2.position = 0          (all rods in)
  -> sg_heat_fraction = 1.0                         (SG available)
```

### Steady-State at Power

```
Simulator.initialize_at_power(power_fraction)
  -> ReactorState.steady_state(power_fraction, params)
     -> n = power_fraction
     -> C_i = equilibrium precursors
     -> T_hot = T_secondary + P / (UA_sg * sg_frac)
     -> T_cold = T_hot - P / (W * cp)
     -> T_fuel = T_ave + P / h_fc
     -> I_135, Xe_135 = equilibrium xenon/iodine
     -> decay_groups = equilibrium decay heat
  -> Find rod1/rod2 positions for rho = 0           (rod worth balances feedback + xenon)
```

---

## Navigation

- **Previous:** [Chapter 2: Module Reference](02-module-reference.md)
- **Next:** Extension Guides *(planned)*

---

*SimLab Developer Manual -- Chapter 3: Data Flow*
