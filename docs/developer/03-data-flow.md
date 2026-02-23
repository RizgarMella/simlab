# Chapter 3: Data Flow

This chapter traces data through the three major paths in the simulator: the physics computation path (how the reactor state evolves), the rendering path (how state becomes pixels on screen), and the input path (how keyboard presses become simulator commands). It also documents the persistence data flow and the alarm frame integration.

## Overview

The simulator has three distinct data flow paths that converge in the main loop:

1. **Physics computation path:** `ReactorParams` + `ReactorState` -> physics modules -> derivatives -> RK4 -> updated `ReactorState`
2. **Rendering path:** `Simulator` state -> `render_frame` -> curses windows -> screen
3. **Input path:** keyboard -> `handle_input` -> `Simulator`/rod/automation commands

All three paths execute sequentially on a single thread each frame. There is no concurrent access to shared state. In addition, two observer paths run after the physics tick:

4. **Alarm evaluation path:** `Simulator` state -> `ReactorSnapshot` -> `AlarmSystem.evaluate()` -> alarm transitions -> event log
5. **Scoring path:** `Simulator` state -> `ScenarioScorer.update()` -> metric accumulation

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

### Step 3: Boron Auxiliary State Update (Pre-RK4)

```
if boron_rate != 0.0:
    boron_ppm += boron_rate * dt
    boron_ppm = clamp(0.0, boron_ppm, boron_max_ppm)
```

Boron concentration is auxiliary state -- it is NOT part of the 17-element ODE vector. It changes on minute timescales (10 ppm/min borate, 5 ppm/min dilute) and feeds into `compute_reactivity()` as a parameter. The Euler step runs before the RK4 integration so the updated boron value is used in the current tick's reactivity calculation.

### Step 4: Pressurizer Auxiliary State Update (Pre-RK4)

```
T_ave_current = (state.T_hot + state.T_cold) / 2.0
przr_pressure, przr_level = pressurizer_update(
    przr_pressure, przr_level,
    T_ave_current, T_ave_prev,
    heater_on, spray_on, dt, params,
)
T_ave_prev = T_ave_current
```

Pressurizer pressure and level are also auxiliary state. Pressure is driven by temperature changes (dp/dt = K_p_T * dT_ave/dt), heater/spray control, and a self-regulating relaxation term (tau=30s). Level is a direct function of T_ave (thermal expansion). Both are updated via Euler step pre-RK4.

### Step 5: SCRAM Rod Update (Before Physics)

```
rod1.update_scram(dt)
rod2.update_scram(dt)
```

If either rod group is scrammed, its position is updated using the gravity-driven quadratic drop model **before** the physics computation. This ensures the new rod positions are used in the reactivity calculation for this tick.

### Step 6: Adaptive Sub-stepping

```
n_sub = _compute_substeps()          # Check numerical stability
sub_dt = dt / n_sub
```

The method `_compute_substeps()` estimates the fast eigenvalue of the point kinetics equations: `|(rho - beta_total) / Lambda|`. During deep shutdown (SCRAM), this eigenvalue can be very large, requiring smaller timesteps for RK4 stability. The sub-step count is `ceil(dt * eigenvalue / 2.0)`.

At steady state or normal operation, `n_sub = 1` (no sub-stepping needed). During SCRAM with deeply negative reactivity, `n_sub` can reach 5-10.

### Step 7: RK4 Integration with `coupled_derivatives`

```
y = state.to_vector()                # 17-element flat list
t = state.sim_time

for _ in range(n_sub):
    y = rk4_step(coupled_derivatives, t, y, sub_dt, sim_context)
    y[0] = max(y[0], 1e-15)          # Clamp n to positive floor
    t += sub_dt
```

Each `rk4_step` call evaluates `coupled_derivatives` four times (k1, k2, k3, k4) to produce the O(h^4) accurate result. See the coupling diagram below for what happens inside `coupled_derivatives`.

### Step 8: State Update

```
state = ReactorState.from_vector(y, state.sim_time + dt)
accumulator -= dt
```

The updated 17-element vector is unpacked back into a `ReactorState` dataclass, and the simulation clock advances by `dt`.

---

## Coupling Diagram: Inside `coupled_derivatives`

The function `coupled_derivatives(t, y, sim_context)` in `src/simlab/engine/simulation.py` is the heart of the physics system. It computes all 17 derivatives in a specific order because some outputs feed into later computations:

```
                    +-------------------+
                    | Unpack state      |
                    | vector (17 elem)  |
                    +---+---+---+---+---+
                        |   |   |   |
          n  T_fuel T_hot T_cold Xe_135 I_135 decay_groups precursors Pm_149 Sm_149
          |    |      |     |      |      |        |           |         |      |
          |    |      +--+--+      |      |        |           |         |      |
          |    |         |         |      |        |           |         |      |
          |    |      T_ave        |      |        |           |         |      |
          |    |         |         |      |        |           |         |      |
          v    v         v         v      |        |           |    boron_ppm   |
     +----+----+---------+---------+------+--------+-----------+----+---+------+
     | compute_reactivity                                           |
     | rod1, rod2 -> rod worth                                      |
     | T_fuel -> Doppler feedback                                   |
     | T_ave -> moderator feedback                                  |
     | Xe_135 -> xenon poisoning                                    |
     | Sm_149 -> samarium poisoning                                 |
     | boron_ppm -> boron reactivity                                |
     +-------------+-----------------------------------------------+
                    |
                   rho (total)
                    |
          +---------v----------+
          | neutronics_        |
          | derivatives        |<--- n, precursors
          | (n, precursors,    |
          |  rho, params)      |
          +---+--------+-------+
              |        |
           dn/dt    dC/dt (6)
              |
          +---v--+
          |  n   |
          +--+---+
             |
+------------+----------+----------+
|            |          |          |
v            v          v          v
+----+----+ +----+------+ +-------+--------+ +----+----------+
| xenon_  | | samarium_ | | decay_         | |              |
| derivs  | | derivs    | | heat_          | |              |
| (n,     | | (n,       | | derivs         | |              |
|  I,Xe)  | |  Pm,Sm)   | | (n,D_i)        | |              |
+----+----+ +----+------+ +-------+--------+ |              |
     |           |                 |          |              |
  dI/dt        dPm/dt           dD/dt (3)     |              |
  dXe/dt       dSm/dt             |          |              |
                                   v          |              |
                           +-------+------+   |              |
                           | total_decay_  |   |              |
                           | heat_fraction |   |              |
                           +-------+------+   |              |
                                   |          |              |
                                Q_decay       |              |
                                   |          |              |
                                   |    +-----v--------+     |
                                   |    | sg_heat_     |     |
                                   |    | removal      |     |
                                   |    | (T_hot,      |     |
                                   |    |  T_secondary)|     |
                                   |    +-----+--------+     |
                                   |          |              |
                                   |        Q_sg             |
                                   |          |              |
                                   v          v              |
                           +-------+----------+-------+     |
                           | thermal_derivatives      |     |
                           | (n, T_fuel, T_hot,       |     |
                           |  T_cold, Q_sg, Q_decay)  |     |
                           +---+--------+--------+---+     |
                               |        |        |          |
                            dTf/dt   dTh/dt   dTc/dt       |
                               |        |        |          |
                               +--------+--------+----------+
                                                  |
                                       +----------v-----------+
                                       | Pack derivatives     |
                                       | into 17-element      |
                                       | vector               |
                                       +----------------------+

Output: [dn/dt, dC1..dC6, dTf/dt, dTh/dt, dTc/dt, dI/dt, dXe/dt, dD1..dD3, dPm/dt, dSm/dt]
```

### Key Coupling Paths

The physics modules are not independent -- they couple through shared variables:

| Source | Feeds Into | Coupling Variable |
|--------|-----------|-------------------|
| `n` (neutron population) | `xenon_derivatives` | Fission rate drives I-135/Xe-135 production |
| `n` (neutron population) | `samarium_derivatives` | Fission rate drives Pm-149/Sm-149 production |
| `n` (neutron population) | `decay_heat_derivatives` | Fission rate drives decay heat accumulation |
| `Xe_135` | `compute_reactivity` | Xenon poisoning reduces reactivity |
| `Sm_149` | `compute_reactivity` | Samarium poisoning reduces reactivity (power-independent equilibrium) |
| `boron_ppm` (auxiliary) | `compute_reactivity` | Boron reactivity: `boron_worth_coeff * boron_ppm` |
| `decay_groups` -> `total_decay_heat_fraction` | `thermal_derivatives` | Decay heat `Q_decay` adds to fuel node heat source |
| `T_fuel` | `compute_reactivity` | Doppler feedback (negative, stabilizing) |
| `T_ave` (from `T_hot`, `T_cold`) | `compute_reactivity` | Moderator feedback (negative, stabilizing) |
| `T_ave` (from `T_hot`, `T_cold`) | `pressurizer_update` | Temperature-driven pressure and level changes |
| `rod1.position`, `rod2.position` | `compute_reactivity` | Rod worth (S-curve integral) |
| `T_hot` | `sg_heat_removal` | Hot leg temp drives SG heat transfer |
| `Q_sg` (from SG) | `thermal_derivatives` | Cold leg cooling term |

This coupling creates the self-regulating behavior of the reactor. For example:
- Power increases -> fuel temp rises -> Doppler feedback inserts negative reactivity -> power self-limits
- Power decreases -> xenon builds up (from iodine decay) -> xenon adds negative reactivity -> further power decrease (xenon dead time)
- SCRAM -> rods insert -> deeply negative reactivity -> rapid power drop -> delayed neutrons sustain brief power tail
- Power increases -> T_ave rises -> pressurizer pressure increases (thermal expansion) -> may trigger HIGH PRESS alarm

---

## Persistence Data Flow

SimLab supports saving and loading the complete reactor state to/from JSON files.

### Save Flow

```
F5 keypress
  -> input_handler: save_callback()
    -> _save_action() closure in app.py
      -> persistence.save_to_file(sim)
        -> persistence.save_state(sim)
          -> Extract ~35 fields into flat dict:
             ReactorState (n, precursors, T_fuel, T_hot, T_cold,
                           I_135, Xe_135, decay_groups, Pm_149, Sm_149, sim_time)
             Rod groups (position, is_scrammed, scram_start_position, scram_elapsed)
             Auxiliary (sg_heat_fraction, time_warp, xenon_speed, samarium_speed,
                        boron_ppm, boron_rate)
             Pressurizer (przr_pressure, przr_level, heater_on, spray_on)
             Config flags (enable_boron, enable_samarium, enable_pressurizer, enable_alarms)
             Metadata (save_version=2, save_timestamp)
          -> Return flat dict
        -> Generate filename: simlab_YYYYMMDD_HHMMSS.json
        -> json.dump(data, f, indent=2)
        -> Return filepath
      -> event_log.add("STATE SAVED: <filename>")
```

**Key design decisions:**
- **Flat dict format** -- no nesting. Simple to inspect, serialize, and deserialize.
- **save_version field** -- enables forward-compatible migration.
- **Config flags included** -- restore triggers coefficient zeroing to match original physics mode.
- **Excluded state** -- ReactorParams (constants), SimContext (derived reference), accumulator (ephemeral), AutomationManager, AlarmSystem, EventLog, Scorer (transient UI state).

### Load Flow

```
--load FILE (CLI argument)
  -> main.py: parse --load, resolve filepath
    -> terminal/app.py: run(load_path=path)
      -> main_loop():
        -> persistence.load_from_file(path)
          -> json.load(f)
          -> persistence.migrate_save(data)
            -> Check save_version (default 1 if absent)
            -> v1 -> v2 migration:
               dict.setdefault("Pm_149", 0.0)
               dict.setdefault("Sm_149", 0.0)
               dict.setdefault("boron_ppm", 0.0)
               ... (14 fields total)
               data["save_version"] = 2
            -> Return migrated dict
        -> sim.restore_state(data)
          -> Reconstruct SimConfig from saved flags
          -> self.__init__(config=config)  [reinit with coefficient zeroing]
          -> Overwrite ReactorState from data
          -> Recreate rod groups from saved positions/SCRAM state
          -> Restore auxiliary state (SG, boron, pressurizer)
          -> Rebuild SimContext (prevents stale references)
        -> mode = SANDBOX (forced)
        -> scenario = None (cleared)
        -> event_log.add("STATE LOADED: <filename>")
```

**Key design decisions:**
- **Restore uses `self.__init__(config=config)`** then overwrites mutable state. This ensures coefficient zeroing is applied correctly based on the save file's config flags.
- **SimContext rebuilt** at end of `restore_state()` to prevent stale references to old rod group objects.
- **--load overrides --scenario** -- always forces sandbox mode.
- **--load passes config=None** so save file config wins entirely over CLI flags.
- **Migration chain** -- `dict.setdefault()` for v1->v2 fields preserves existing values while adding missing ones.

---

## Alarm Frame Integration

The alarm system evaluates reactor state against threshold setpoints each frame. It is a pure observer -- it takes an immutable `ReactorSnapshot` and never imports or references the simulation engine.

### Per-Frame Alarm Evaluation

```
Each frame (in app.py main_loop, step 3.5):
  1. Build ReactorSnapshot (immutable NamedTuple):
       ReactorSnapshot(
         power_pct    = sim.get_power_percent(),
         T_fuel       = sim.state.T_fuel,
         T_hot        = sim.state.T_hot,
         T_cold       = sim.state.T_cold,
         T_ave        = (T_hot + T_cold) / 2.0,
         pressure     = sim.przr_pressure,
         level        = sim.przr_level,
         xenon_worth_pcm = to_pcm(sim.get_xenon_worth()),
         boron_ppm    = sim.boron_ppm,
         total_rho_pcm = to_pcm(sim.get_reactivity_breakdown()["total"]),
       )

  2. Record previous alarm states for transition detection:
       prev_active = {id(a): a.status for a in alarm_system.alarms}

  3. Evaluate all alarms against snapshot:
       alarm_system.evaluate(snapshot, sim.state.sim_time)

       For each alarm definition:
         - HIGH alarm: CLEAR -> ACTIVE when value >= setpoint
                       ACTIVE/ACKNOWLEDGED -> CLEAR when value < setpoint - deadband
         - LOW alarm:  CLEAR -> ACTIVE when value <= setpoint
                       ACTIVE/ACKNOWLEDGED -> CLEAR when value > setpoint + deadband

  4. Diff transitions from previous state:
       For each alarm where status changed:
         CLEAR -> ACTIVE:  event_log.add("ALARM: <name>")
         ACTIVE -> CLEAR:  event_log.add("CLEAR: <name>")
```

**Key design decisions:**
- **ReactorSnapshot is a NamedTuple** -- immutable by construction. The alarm system cannot accidentally mutate reactor state because the snapshot has no reference to the Simulator.
- **Hysteresis deadbands** prevent alarm chatter. A high alarm at 2350 psi with 20 psi deadband clears at 2330 psi, not at 2349 psi.
- **Transition logging** -- only state changes are logged, not every evaluation. This keeps the event log clean.
- **11 default alarms** cover power, fuel temperature, pressurizer pressure, pressurizer level, and total reactivity.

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

Calls `Simulator.step()` as described in the Physics Tick Detail above. This may run tens to thousands of RK4 ticks depending on time warp. Boron and pressurizer auxiliary state are updated inside the step loop (pre-RK4).

### 3. Step Automation

```python
auto_manager.step(sim, wall_dt, event_log)
```

The `AutomationManager` dispatches to whichever automation script is active (go-critical, power ascension, or load follow). Mutual exclusion ensures only one can be active at a time. If no script is active, this is a no-op.

### 3.5. Evaluate Alarms

```python
if alarm_system is not None:
    snapshot = ReactorSnapshot(...)  # Build immutable snapshot
    alarm_system.evaluate(snapshot, sim.state.sim_time)
    # Diff transitions -> log to event_log
```

See the Alarm Frame Integration section above for full details.

### 3.6. Update Scorer

```python
if scorer is not None:
    scorer.update(sim, wall_dt * sim.time_warp)
```

The scorer accumulates per-category metrics using `sim_time` (not wall-clock time) so scores are independent of time warp settings.

### 4. Check Scenario Objective

```python
if mode == SimMode.SCENARIO and scenario is not None:
    status = scenario.check_objective(sim)
    if status == ObjectiveStatus.SUCCESS and not mission_complete_logged:
        event_log.add(sim.state.sim_time, "*** MISSION COMPLETE ***")
        if scorer is not None:
            report = scorer.finalize(sim)
            for line in report.format_lines():
                event_log.add(sim.state.sim_time, line)
    elif status == ObjectiveStatus.FAILED and not mission_failed_logged:
        event_log.add(sim.state.sim_time, "*** MISSION FAILED ***")
        if scorer is not None:
            report = scorer.finalize(sim)
            for line in report.format_lines():
                event_log.add(sim.state.sim_time, line)
```

In scenario mode, the scenario's `check_objective()` method is called each frame. On SUCCESS or FAILED, the scorer is finalized and the performance report is written to the event log. Score reports are displayed for both outcomes (educational value).

### 5. Process Keyboard Input

```python
key = stdscr.getch()
if key != -1:
    if not handle_input(key, sim, event_log, wall_dt, auto_manager, alarm_system, save_callback=_save_action):
        break  # User pressed quit
```

`getch()` returns -1 if no key was pressed (non-blocking mode). `handle_input` looks up the key in `KEY_MAP` and dispatches the corresponding action (rod step, throttle change, boron control, pressurizer heater/spray, alarm acknowledge, automation, save, SCRAM, etc.).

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

if auto_manager.is_active:
    mode_text += f"  [AUTO: {auto_manager.active_name}]"
```

The mode text string is displayed in the header region and shows the current scenario name, objective, progress, automation status, and active automation name.

### 8. Render Display

```python
render_frame(layout, sim, event_log, mode_text, alarm_system)
```

`render_frame()` in `src/simlab/terminal/display.py` extracts all display values from the `Simulator`, calls sub-render functions for each of 8 screen regions (header, power, temperatures, rods, systems, alarms, event log, legend), and finishes with `curses.doupdate()` for an atomic screen update.

The render path reads but never modifies simulator state. It is purely a consumer of the current `Simulator` snapshot.

### Complete Frame Sequence Diagram

```
  wall_dt = perf_counter delta
       |
       v
  sim.step(wall_dt)                    Physics computation
       |                                (auxiliary state + 20-2000 RK4 ticks)
       v
  auto_manager.step(sim, wall_dt)      Automation (if active)
       |
       v
  alarm_system.evaluate(snapshot)      Alarm evaluation (pure observer)
       |
       v
  scorer.update(sim, sim_dt)           Scoring (if scenario mode)
       |
       v
  scenario.check_objective(sim)        Mission check (if scenario)
       |
       v
  key = stdscr.getch()                 Input polling
       |
       v
  handle_input(key, sim, ...)          Command dispatch (17 key bindings)
       |
       v
  layout.recreate (if KEY_RESIZE)      Resize handling
       |
       v
  build mode_text                      UI text assembly
       |
       v
  render_frame(layout, sim, ...)       Screen rendering (8 regions)
       |
       v
  curses.doupdate()                    Atomic screen update
```

---

## State Initialization Paths

The simulator supports two initialization modes, both producing a consistent `ReactorState`:

### Cold Shutdown (Default)

```
Simulator.__init__(config=config)
  -> Apply coefficient zeroing (if any features disabled)
  -> ReactorState.cold_shutdown(params)
     -> n = source * Lambda / |core_excess|      (subcritical equilibrium)
     -> C_i = beta_i * n / (Lambda * lambda_i)   (precursor equilibrium)
     -> T_fuel = T_hot = T_cold = T_cool_ref     (cold)
     -> I_135 = Xe_135 = 0                        (no prior operation)
     -> Pm_149 = Sm_149 = 0                        (no prior operation)
     -> decay_groups = [0, 0, 0]                   (no prior operation)
  -> rod1.position = 0, rod2.position = 0          (all rods in)
  -> sg_heat_fraction = 1.0                         (SG available)
  -> boron_ppm = boron_initial_ppm                  (from params, or 0 if disabled)
  -> przr_pressure = przr_pressure_ref              (2235 psi nominal)
  -> przr_level = przr_level_ref                    (60% nominal)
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
     -> Pm_149, Sm_149 = equilibrium samarium/promethium
     -> decay_groups = equilibrium decay heat
  -> Compute equilibrium boron_ppm targeting 70% rod worth
  -> Find rod1/rod2 positions for rho = 0           (rod worth balances feedback + xenon + samarium + boron)
  -> Initialize pressurizer at thermal equilibrium
```

### Restore from Save

```
Simulator.restore_state(data)
  -> Reconstruct SimConfig from saved flags
  -> self.__init__(config=config)   [reinit with coefficient zeroing]
  -> Overwrite ReactorState from save dict
  -> Recreate rod groups from saved positions
  -> Restore all auxiliary state
  -> Rebuild SimContext
```

---

## Navigation

- **Previous:** [Chapter 2: Module Reference](02-module-reference.md)
- **Next:** [Chapter 4: Adding a New Physics Model](04-extending-physics.md)

---

*SimLab Developer Manual -- Chapter 3: Data Flow*
