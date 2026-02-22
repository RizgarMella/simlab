# Chapter 2: Module Reference

This chapter documents every source file in the SimLab codebase. Modules are presented in dependency order -- each module depends only on modules listed before it. For each module, the documentation covers its purpose, public exports (classes, functions, constants), and imports from other modules.

---

## 1. `constants.py` -- Nuclear Constants

**Purpose:** Defines all nuclear physics constants used throughout the simulator as module-level variables. This is the single source of truth for delayed neutron data, xenon/iodine nuclear data, decay heat parameters, simulation timing, and detector range boundaries.

**Source:** Keepin 6-group data (1965), OECD-NEA, ANS-5.1 standard, Westinghouse Systems Manual.

| Export | Type | Description |
|--------|------|-------------|
| `LAMBDA_I` | `list[float]` | Decay constants for 6 delayed neutron precursor groups (1/s) |
| `BETA_I` | `list[float]` | Delayed neutron fraction per group (dk/k) |
| `BETA_TOTAL` | `float` | Total delayed neutron fraction (~0.006502 dk/k) |
| `NUM_GROUPS` | `int` | Number of delayed groups (6) |
| `LAMBDA_GEN` | `float` | Prompt neutron generation time (1e-4 s, simulator-friendly) |
| `DEFAULT_DT` | `float` | Physics timestep (0.005 s = 5ms) |
| `MAX_FRAME_TIME` | `float` | Spiral-of-death clamp (0.25 s) |
| `IODINE_HALF_LIFE` | `float` | I-135 half-life (6.57 hr in seconds) |
| `LAMBDA_IODINE` | `float` | I-135 decay constant (1/s) |
| `XENON_HALF_LIFE` | `float` | Xe-135 half-life (9.14 hr in seconds) |
| `LAMBDA_XENON` | `float` | Xe-135 decay constant (1/s) |
| `GAMMA_IODINE` | `float` | I-135 cumulative fission yield (0.0639) |
| `GAMMA_XENON` | `float` | Xe-135 direct fission yield (0.0023) |
| `XENON_WORTH_FULL_POWER` | `float` | Equilibrium xenon worth at n=1.0 (0.025 dk/k) |
| `NUM_DECAY_GROUPS` | `int` | Number of decay heat groups (3) |
| `DECAY_HEAT_GROUPS` | `list[dict]` | Decay heat group parameters (alpha, lambda, name) |
| `SR_LOWER`, `SR_UPPER` | `float` | Source range boundaries (1e-8 to 5e-4) |
| `SR_CPS_AT_SOURCE`, `SR_CPS_AT_UPPER` | `float` | Source range CPS limits (0.5 to 5e5) |
| `IR_LOWER`, `IR_UPPER` | `float` | Intermediate range boundaries (1e-5 to 0.5) |
| `PR_LOWER`, `PR_UPPER` | `float` | Power range boundaries (0.01 to 1.2) |

**Imports:** None (leaf module).

---

## 2. `models/parameters.py` -- ReactorParams Dataclass

**Purpose:** Defines the `ReactorParams` dataclass containing all 40+ physical constants and tuning parameters for the reactor model. Default values represent a typical 3400 MWt PWR training simulator. All fields are mutable to allow scenario customization.

| Export | Type | Description |
|--------|------|-------------|
| `ReactorParams` | `dataclass` | Complete parameter set for the PWR simulator |

**Key `ReactorParams` fields** (organized by category):

| Category | Fields | Description |
|----------|--------|-------------|
| Power | `rated_power` | 3400 MW thermal rated power (W) |
| Neutronics | `Lambda`, `beta_i`, `lambda_i`, `source` | Generation time, delayed neutron data, source strength |
| Feedback | `alpha_fuel`, `alpha_mod` | Temperature coefficients (dk/k per degC) |
| Reference temps | `T_fuel_ref`, `T_cool_ref` | Zero-feedback reference temperatures (degC) |
| Thermal | `fuel_heat_capacity`, `coolant_heat_capacity`, `h_fc`, `coolant_flow`, `cp_coolant` | Heat capacities, conductance, flow, specific heat |
| Steam generator | `UA_sg`, `T_secondary`, `sg_heat_fraction` | SG heat transfer coefficient, steam temp, throttle |
| Control rods | `rod_steps`, `rod_step_rate`, `scram_time`, `rod1_total_worth`, `rod2_total_worth` | Rod geometry and worth |
| Core excess | `core_excess` | Inherent subcriticality with all rods in (-0.01 dk/k) |
| Xenon | `lambda_I`, `lambda_Xe`, `gamma_I_eff`, `gamma_Xe_eff`, `sigma_eff`, `xe_worth_coefficient`, `xenon_speed` | Xenon/iodine rate constants and magic time scaler |
| Decay heat | `n_decay_groups`, `dh_alpha`, `dh_lambda` | 3-group exponential parameters |
| Detectors | `sr_lower`, `sr_upper`, `sr_cps_at_source`, `sr_cps_at_upper`, `ir_lower`, `ir_upper`, `pr_lower`, `pr_upper` | Detector range boundaries |

**Property:**

| Name | Returns | Description |
|------|---------|-------------|
| `beta_total` | `float` | Sum of all `beta_i` values |

**Imports:** `constants.py` (BETA_I, LAMBDA_I, decay heat groups, detector constants, xenon/iodine constants).

---

## 3. `models/reactor_state.py` -- ReactorState Dataclass

**Purpose:** Defines the `ReactorState` dataclass representing the complete dynamic state of the reactor at a single point in time. Provides methods to convert between named-field form and the 15-element flat vector used by the ODE solver, plus class methods for standard initial conditions.

| Export | Type | Description |
|--------|------|-------------|
| `ReactorState` | `dataclass` | Complete dynamic state at one time point |

**Fields:**

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `n` | `float` | 0.0 | Neutron population (normalized: 0=shutdown, 1=full power) |
| `precursors` | `list[float]` | [0.0]*6 | Delayed neutron precursor concentrations (6 groups) |
| `T_fuel` | `float` | 290.0 | Lumped fuel temperature (degC) |
| `T_hot` | `float` | 290.0 | Hot leg coolant temperature (degC) |
| `T_cold` | `float` | 290.0 | Cold leg coolant temperature (degC) |
| `I_135` | `float` | 0.0 | Iodine-135 normalized concentration |
| `Xe_135` | `float` | 0.0 | Xenon-135 normalized concentration |
| `decay_groups` | `list[float]` | [0.0]*3 | Decay heat group inventories (3 groups) |
| `sim_time` | `float` | 0.0 | Simulation clock (s), not part of ODE vector |

**Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `to_vector` | `() -> list[float]` | Pack state into 15-element flat list for ODE solver |
| `from_vector` | `(cls, vec, sim_time, n_decay_groups) -> ReactorState` | Unpack flat vector back to dataclass |
| `cold_shutdown` | `(cls, params: ReactorParams) -> ReactorState` | Cold zero-power state with source-driven equilibrium |
| `steady_state` | `(cls, power_fraction, params) -> ReactorState` | Thermal/neutronic equilibrium at given power |

**Property:**

| Name | Returns | Description |
|------|---------|-------------|
| `T_ave` | `float` | Average coolant temperature: (T_hot + T_cold) / 2 |

**State vector layout:** `[n, C1..C6, T_fuel, T_hot, T_cold, I_135, Xe_135, D1..D3]` (15 elements).

**Imports:** `models/parameters.py` (ReactorParams).

---

## 4. `physics/neutronics.py` -- Point Kinetics

**Purpose:** Implements the point kinetics equations with 6 delayed neutron precursor groups and an external neutron source. Computes time derivatives of neutron population and precursor concentrations.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `neutronics_derivatives` | function | `(n, precursors, rho, params) -> (float, list[float])` | Returns (dn/dt, [dC1/dt..dC6/dt]) |
| `precursor_equilibrium` | function | `(n, params) -> list[float]` | Steady-state precursor concentrations for given n |

**Equations implemented:**
- `dn/dt = (rho - beta_total) / Lambda * n + sum(lambda_i * C_i) + S`
- `dC_i/dt = beta_i / Lambda * n - lambda_i * C_i`

**Imports:** `models/parameters.py` (ReactorParams).

---

## 5. `physics/reactivity.py` -- Reactivity Computation

**Purpose:** Computes total reactivity (dk/k) as the sum of core excess, control rod worth, Doppler feedback, moderator temperature feedback, and xenon poisoning. Called at every RK4 sub-step.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `PCM_PER_DKK` | `float` | `1e5` | Conversion factor: 1 dk/k = 100,000 pcm |
| `to_pcm` | function | `(dkk: float) -> float` | Convert dk/k to pcm |
| `compute_reactivity` | function | `(rod1, rod2, T_fuel, T_coolant, Xe_135, params) -> float` | Total reactivity from all contributions |
| `reactivity_breakdown` | function | `(rod1, rod2, T_fuel, T_coolant, Xe_135, params) -> dict[str, float]` | Individual contributions: core, rod1, rod2, doppler, moderator, xenon, total |

**Imports:** `physics/control_rods.py` (ControlRodGroup), `physics/xenon.py` (xenon_reactivity), `models/parameters.py` (ReactorParams).

---

## 6. `physics/control_rods.py` -- Control Rod Model

**Purpose:** Models two independent control rod groups with position tracking, sin-squared differential worth curves, S-curve integral worth, discrete stepping with rate limits, and gravity-driven SCRAM.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `differential_worth` | function | `(position, total_steps, total_worth) -> float` | dk/k per step at position (sin^2 bell curve) |
| `integral_worth` | function | `(position, total_steps, total_worth) -> float` | Cumulative dk/k from step 0 to position (S-curve) |
| `scram_rod_position` | function | `(t_since_trip, initial_position, scram_time) -> int` | Rod position during gravity-driven SCRAM (quadratic decay) |
| `ControlRodGroup` | class | -- | Stateful rod group with stepping, SCRAM, and worth queries |

**`ControlRodGroup` key attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Group identifier |
| `position` | `int` | Current position (0=fully inserted, total_steps=fully withdrawn) |
| `total_steps` | `int` | Full travel (228 steps) |
| `total_worth` | `float` | Total integral worth (dk/k) |
| `is_scrammed` | `bool` | Whether SCRAM is active |

**`ControlRodGroup` key methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `step_out` | `(dt: float) -> bool` | Withdraw one step (rate-limited to 72 steps/min) |
| `step_in` | `(dt: float) -> bool` | Insert one step (rate-limited) |
| `scram` | `() -> None` | Initiate emergency rod insertion |
| `update_scram` | `(dt: float) -> None` | Advance SCRAM rod drop by dt seconds |
| `reset_scram` | `() -> None` | Clear SCRAM state, keep current position |
| `get_worth` | `() -> float` | Integral worth at current position (dk/k) |
| `get_differential_worth` | `() -> float` | Differential worth at current position (dk/k per step) |

**Imports:** `math` (sin, pi).

---

## 7. `physics/thermal.py` -- Thermal-Hydraulics

**Purpose:** Implements the 3-node lumped parameter thermal-hydraulic model computing temperature derivatives for fuel, hot leg, and cold leg. The model tracks heat generation from fission and decay heat, fuel-to-coolant transfer, flow transport, and SG heat removal.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `thermal_derivatives` | function | `(n, T_fuel, T_hot, T_cold, sg_removal, decay_heat_power, params) -> (float, float, float)` | Returns (dTf/dt, dTh/dt, dTc/dt) in degC/s |

**Equations:**
- Fuel: `dTf/dt = (Q_fission + Q_decay - h_fc * (T_fuel - T_ave)) / C_fuel`
- Hot leg: `dTh/dt = (W * cp * (T_cold - T_hot) + Q_fc) / (C_coolant / 2)`
- Cold leg: `dTc/dt = (W * cp * (T_hot - T_cold) - Q_sg) / (C_coolant / 2)`

**Imports:** `models/parameters.py` (ReactorParams), `physics/steam_generator.py` (sg_heat_removal).

---

## 8. `physics/steam_generator.py` -- SG Heat Removal

**Purpose:** Computes primary-to-secondary heat transfer across the steam generator tubes using a simple lumped-parameter model. No reverse heat flow is modeled.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `sg_heat_removal` | function | `(T_hot, T_secondary, UA_sg, heat_fraction) -> float` | Heat removal rate in watts (always >= 0) |

**Model:** `Q_sg = UA_sg * heat_fraction * max(0, T_hot - T_secondary)`

**Imports:** None (leaf module).

---

## 9. `physics/xenon.py` -- Xenon/Iodine Dynamics

**Purpose:** Implements the normalized Bateman equations for the I-135 to Xe-135 decay chain with a "magic time scaler" that compresses real ~24-hour xenon transients into minutes for interactive play.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `xenon_derivatives` | function | `(n, I_135, Xe_135, params, xenon_speed) -> (float, float)` | Returns (dI/dt, dXe/dt) with time scaling |
| `xenon_equilibrium` | function | `(n, params) -> (float, float)` | Equilibrium (I_eq, Xe_eq) at given power |
| `xenon_reactivity` | function | `(Xe_135, params) -> float` | Xenon reactivity: `-xe_worth_coefficient * Xe_135` |

**Magic time scaler:** All rate constants (production AND removal) are multiplied by `xenon_speed`, preserving equilibrium while compressing transient timescales.

**Imports:** `models/parameters.py` (ReactorParams).

---

## 10. `physics/decay_heat.py` -- Decay Heat

**Purpose:** Implements a 3-group multi-exponential decay heat model based on ANS-5.1 derived parameters. Groups represent short-lived (~20s), medium-lived (~30min), and long-lived (~10hr) fission products.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `decay_heat_derivatives` | function | `(n, decay_groups, params) -> list[float]` | Returns [dD1/dt, dD2/dt, dD3/dt] |
| `total_decay_heat_fraction` | function | `(decay_groups, params) -> float` | Total decay heat as fraction of rated power |
| `decay_heat_equilibrium` | function | `(n, params) -> list[float]` | Equilibrium group inventories at steady power |

**Model:** `dD_i/dt = alpha_i * n - lambda_i * D_i`. Total fraction: `f = sum(lambda_i * D_i)`.

**Imports:** `models/parameters.py` (ReactorParams).

---

## 11. `physics/instruments.py` -- Detector Readings

**Purpose:** Maps the neutron population to three overlapping detector range readings covering 10+ decades from startup to full power. These are stateless mapping functions with no ODE state.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `source_range_reading` | function | `(n, params) -> float` | Source range in CPS (linear proportional to n) |
| `intermediate_range_reading` | function | `(n, params) -> float` | Intermediate range in decades (log10 of n) |
| `power_range_reading` | function | `(n, params) -> float` | Power range in percent of rated (n * 100) |
| `active_detector_ranges` | function | `(n, params) -> list[str]` | List of active range names: "SOURCE", "INTERMEDIATE", "POWER" |

**Range overlap bands:** SR/IR overlap at 1e-5 to 5e-4, IR/PR overlap at 0.01 to 0.5.

**Imports:** `math` (log10), `models/parameters.py` (ReactorParams).

---

## 12. `engine/integrator.py` -- RK4 Solver

**Purpose:** Implements a classic 4th-order Runge-Kutta single-step integrator operating on plain Python lists. Provides vector math helpers for list-based arithmetic.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `vadd` | function | `(a, b) -> list[float]` | Element-wise vector addition |
| `vscale` | function | `(v, s) -> list[float]` | Scalar multiplication of a vector |
| `vzero` | function | `(n: int) -> list[float]` | Create zero vector of length n |
| `rk4_step` | function | `(f, t, y, dt, params) -> list[float]` | Single RK4 step: y_new at t+dt |

**RK4 formula:** `y_new = y + dt/6 * (k1 + 2*k2 + 2*k3 + k4)` where k1..k4 are derivative evaluations at progressively advanced positions.

**Imports:** `typing` (Any, Callable).

---

## 13. `engine/simulation.py` -- Coupled ODE System and Simulator

**Purpose:** Wires all physics modules into a single 15-element ODE system integrated by RK4. The `Simulator` class owns the reactor state, control rods, and integration loop. Implements the Fix Your Timestep accumulator pattern for frame-rate-independent physics.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `SimContext` | `dataclass` | -- | Context object holding params, rods, SG fraction, xenon speed |
| `coupled_derivatives` | function | `(t, y, sim_context) -> list[float]` | Full 15-element derivative vector |
| `Simulator` | class | -- | Main simulation engine |

**`SimContext` attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `params` | `ReactorParams` | Physical constants |
| `rod1` | `ControlRodGroup` | Shutdown rods |
| `rod2` | `ControlRodGroup` | Regulating rods |
| `sg_heat_fraction` | `float` | SG throttle (0.0 to 1.0) |
| `xenon_speed` | `float` | Magic xenon time scaler |

**`coupled_derivatives` steps:**
1. Unpack 15-element state vector
2. Compute reactivity (rods + feedback + xenon)
3. Compute neutronics derivatives (dn/dt, dC/dt)
4. Compute xenon/iodine derivatives (dI/dt, dXe/dt)
5. Compute decay heat derivatives (dD/dt)
6. Compute total decay heat power for thermal balance
7. Compute SG heat removal
8. Compute thermal derivatives (dTf/dt, dTh/dt, dTc/dt)
9. Pack into 15-element derivative vector

**`Simulator` key attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `state` | `ReactorState` | Current reactor state |
| `rod1` | `ControlRodGroup` | Group 1 (shutdown, 8000 pcm) |
| `rod2` | `ControlRodGroup` | Group 2 (regulating, 1000 pcm) |
| `params` | `ReactorParams` | Physical constants |
| `time_warp` | `int` | Speed multiplier (1, 10, or 100) |
| `xenon_speed` | `float` | Xenon time compression factor |
| `sg_heat_fraction` | `float` | SG throttle position |
| `running` | `bool` | Whether simulation is active |
| `dt` | `float` | Fixed physics timestep (5ms) |
| `accumulator` | `float` | Accumulated sim time awaiting integration |

**`Simulator` key methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(params=None)` | Initialize at cold shutdown |
| `step` | `(wall_dt: float) -> None` | Advance simulation by wall_dt using accumulator pattern |
| `scram` | `() -> None` | Trigger emergency SCRAM on both rod groups |
| `set_time_warp` | `(factor: int) -> None` | Set speed multiplier (1, 10, 100) |
| `get_power_percent` | `() -> float` | Current power as percentage |
| `get_reactivity_breakdown` | `() -> dict[str, float]` | All reactivity contributions in dk/k |
| `initialize_at_power` | `(power_fraction: float) -> None` | Reset to steady-state at given power with rods positioned for rho=0 |
| `set_xenon_speed` | `(factor: float) -> None` | Set xenon time compression |
| `get_xenon_worth` | `() -> float` | Current xenon reactivity (dk/k) |
| `get_decay_heat_fraction` | `() -> float` | Current decay heat fraction of rated power |

**Imports:** `constants.py` (DEFAULT_DT, MAX_FRAME_TIME), `engine/integrator.py` (rk4_step), `models/parameters.py` (ReactorParams), `models/reactor_state.py` (ReactorState), `physics/control_rods.py` (ControlRodGroup, integral_worth), `physics/decay_heat.py`, `physics/neutronics.py`, `physics/reactivity.py`, `physics/steam_generator.py`, `physics/thermal.py`, `physics/xenon.py`.

---

## 14. `terminal/gauges.py` -- Gauge Drawing Primitives

**Purpose:** Provides reusable curses gauge drawing functions for the reactor display: horizontal bar gauges (linear and log-scale), numeric value displays, color pair management, and simulation time formatting.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `NORMAL` | `int` | `1` | Color pair: green (normal operating) |
| `WARNING` | `int` | `2` | Color pair: yellow (approaching limit) |
| `ALARM` | `int` | `3` | Color pair: red (at/beyond limit) |
| `HEADER` | `int` | `4` | Color pair: cyan (section headers) |
| `DEFAULT` | `int` | `5` | Color pair: white (general text) |
| `LABEL_WIDTH` | `int` | `12` | Fixed label width for alignment |
| `init_colors` | function | `() -> None` | Initialize curses color pairs |
| `status_color` | function | `(value, warn_threshold, alarm_threshold) -> int` | Return curses attribute for threshold-based coloring |
| `draw_bar` | function | `(win, row, col, label, value, max_val, width, color_pair, suffix)` | Draw linear horizontal bar gauge |
| `draw_log_bar` | function | `(win, row, col, label, value, log_min, log_max, width, color_pair, suffix)` | Draw log-scale horizontal bar gauge |
| `draw_value` | function | `(win, row, col, label, value, fmt, color_pair)` | Draw numeric value with label |
| `format_sim_time` | function | `(sim_time: float) -> str` | Format seconds as HH:MM:SS |

**Imports:** `curses`, `math`.

---

## 15. `terminal/event_log.py` -- Event Log

**Purpose:** Scrolling event log with a fixed-size circular buffer (deque). Stores timestamped event messages and renders the most recent events into a curses window.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `EventLog` | class | -- | Circular buffer event log with curses rendering |

**`EventLog` key interface:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(max_events: int = 50)` | Create log with fixed capacity |
| `add` | `(sim_time: float, message: str) -> None` | Add timestamped event |
| `render` | `(win: curses.window) -> None` | Render recent events into curses window |

**Attribute:** `events: deque[str]` -- formatted event strings ("HH:MM:SS  message").

**Imports:** `curses`, `collections.deque`, `terminal/gauges.py` (format_sim_time).

---

## 16. `terminal/display.py` -- Display Layout and Rendering

**Purpose:** Manages curses windows for each screen region and renders the complete reactor state. The display has a retro 1970s mainframe aesthetic with uppercase headers, color for status indication, and bold/reverse for critical values.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `MIN_HEIGHT` | `int` | `24` | Minimum terminal height |
| `MIN_WIDTH` | `int` | `80` | Minimum terminal width |
| `TerminalTooSmall` | exception | -- | Raised when terminal is below minimum |
| `DisplayLayout` | class | -- | Window manager for all screen regions |
| `render_frame` | function | `(layout, sim, event_log, mode_text)` | Full-frame render from Simulator state |

**Screen regions (top to bottom):**

| Region | Height | Contents |
|--------|--------|----------|
| Header | 3 rows | Title, clock, time warp, mode/scenario text |
| Power | 4 rows | Log-scale power gauge, detector range readout |
| Temperatures | 5 rows | T_fuel, T_hot, T_cold bar gauges, T_ave, steam temp |
| Rods | 4 rows | Group 1 and Group 2 position gauges with step counts |
| Steam/Xenon | 4 rows | Throttle gauge, xenon worth, decay heat |
| Event Log | variable | Scrolling timestamped messages (fills remaining space) |
| Key Legend | 2 rows | Key bindings strip at bottom |

**`DisplayLayout` attributes:** `header_win`, `power_win`, `temp_win`, `rod_win`, `steam_xenon_win`, `event_win`, `legend_win` (all `curses.window`).

**`DisplayLayout` methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(stdscr)` | Create windows from terminal dimensions |
| `recreate` | `(stdscr)` | Handle terminal resize by recreating windows |

**`render_frame` sequence:** Extracts all display values from `Simulator`, calls sub-render functions for each region, finishes with `curses.doupdate()` for atomic screen update.

**Imports:** `curses`, `engine/simulation.py` (Simulator), `physics/instruments.py`, `physics/reactivity.py` (to_pcm), `terminal/event_log.py` (EventLog), `terminal/gauges.py` (color constants, draw functions, format_sim_time), `terminal/input_handler.py` (format_key_legend).

---

## 17. `terminal/input_handler.py` -- Keyboard Input

**Purpose:** Maps keyboard keys to simulator commands (rod control, throttle, SCRAM, time warp, go-critical automation) and dispatches actions through the Simulator API. Logs operator actions to the event log.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `KEY_MAP` | `dict[int, tuple[str, str]]` | -- | Maps key codes to (display_label, action_name) tuples |
| `handle_input` | function | `(key, sim, event_log, wall_dt, go_critical) -> bool` | Process keypress, return False to quit |
| `format_key_legend` | function | `() -> str` | Compact key bindings string for display |

**Key bindings:**

| Key | Action | Description |
|-----|--------|-------------|
| W/S | `rod1_out`/`rod1_in` | Rod Group 1 raise/lower |
| E/D | `rod2_out`/`rod2_in` | Rod Group 2 raise/lower |
| R/F | `throttle_up`/`throttle_down` | Throttle open/close (5% steps) |
| T | `time_warp` | Cycle: 1x -> 10x -> 100x -> 1x |
| G | `go_critical` | Toggle go-critical automation |
| SPACE | `scram` | Emergency SCRAM |
| Q | `quit` | Exit simulator |

**Operator interlock:** Manual rod keys (W/S/E/D) and SCRAM (SPACE) abort any active go-critical automation before processing the command.

**Imports:** `engine/simulation.py` (Simulator), `terminal/event_log.py` (EventLog), `automation/go_critical.py` (GoCriticalAutomaton, TYPE_CHECKING only).

---

## 18. `terminal/app.py` -- Main Curses Loop

**Purpose:** Wires together the Simulator, DisplayLayout, EventLog, InputHandler, GoCriticalAutomaton, and Scenario system into a single-threaded real-time loop running at ~10 FPS.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `main_loop` | function | `(stdscr, mode, scenario) -> None` | Main curses application loop |
| `run` | function | `(mode, scenario) -> None` | Entry point: launches `curses.wrapper(main_loop)` |

**Frame sequence in `main_loop`:**
1. Measure wall-clock delta (`time.perf_counter`)
2. Advance physics (`sim.step(wall_dt)`)
3. Step go-critical automation (if active)
4. Check scenario objective (if scenario mode)
5. Process keyboard input (`stdscr.getch` -> `handle_input`)
6. Handle terminal resize (`KEY_RESIZE` -> `layout.recreate`)
7. Build `mode_text` string for header display
8. Render display (`render_frame`)

**Supports two modes:**
- `SimMode.SANDBOX` -- Manual control with go-critical automation available
- `SimMode.SCENARIO` -- Mission mode with initial conditions and win/lose checking

**Imports:** `curses`, `sys`, `time`, `functools.partial`, `automation/go_critical.py`, `engine/simulation.py`, `scenarios/base.py`, `terminal/display.py`, `terminal/event_log.py`, `terminal/gauges.py` (init_colors), `terminal/input_handler.py`.

---

## 19. `automation/go_critical.py` -- Go-Critical State Machine

**Purpose:** Automates the reactor startup procedure by withdrawing control rod Group 1 in adaptive bursts while monitoring reactivity for criticality detection. The automaton runs single-threaded (curses-safe) and uses only the public Simulator API.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `GoCriticalPhase` | `Enum` | -- | States: IDLE, WITHDRAWING, PAUSE_MONITOR, CRITICAL, ABORTED |
| `GoCriticalAutomaton` | `dataclass` | -- | Automated go-critical state machine |

**`GoCriticalPhase` values:**

| State | Description |
|-------|-------------|
| `IDLE` | Waiting for activation |
| `WITHDRAWING` | Pulling Group 1 rods out in bursts |
| `PAUSE_MONITOR` | Pausing between bursts to observe response |
| `CRITICAL` | Criticality achieved (|rho| < tolerance, n > threshold) |
| `ABORTED` | Operator interrupted or rods fully withdrawn without criticality |

**`GoCriticalAutomaton` key attributes:**

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `phase` | `GoCriticalPhase` | IDLE | Current state |
| `burst_size` | `int` | 15 | Steps per burst (adapts: 15 -> 5 -> 1) |
| `pause_duration` | `float` | 3.0 | Sim-seconds between bursts |
| `criticality_tolerance` | `float` | 5e-4 | |rho| threshold (~50 pcm) |
| `min_n_for_critical` | `float` | 1e-6 | Minimum n to declare criticality |

**`GoCriticalAutomaton` key methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `start` | `(event_log, sim_time) -> None` | Activate automation, transition to WITHDRAWING |
| `abort` | `(event_log, sim_time) -> None` | Abort if active |
| `step` | `(sim, wall_dt, event_log) -> None` | Advance one frame (phase-dependent) |
| `is_active` | property -> `bool` | True if WITHDRAWING or PAUSE_MONITOR |

**Burst adaptation:** After each pause, reads reactivity. If |rho| < 200 pcm: burst_size=1. If < 1000 pcm: burst_size=5. Otherwise: burst_size=15.

**Imports:** `dataclasses`, `enum`, `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 20. `scenarios/base.py` -- Scenario Framework

**Purpose:** Defines the `ScenarioDefinition` base class, `ObjectiveStatus` enum, and `SimMode` enum. All predefined scenarios inherit from `ScenarioDefinition`.

| Export | Type | Description |
|--------|------|-------------|
| `ObjectiveStatus` | `Enum` | IN_PROGRESS, SUCCESS, FAILED |
| `SimMode` | `Enum` | SANDBOX, SCENARIO |
| `ScenarioDefinition` | class | Base class for scenario definitions |

**`ScenarioDefinition` interface:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(name, description, objective_text)` | Display strings |
| `setup` | `(sim: Simulator) -> None` | Configure initial conditions |
| `check_objective` | `(sim: Simulator) -> ObjectiveStatus` | Check win/lose each frame |
| `get_status_text` | `() -> str` | Current status for UI display |

**Imports:** `enum`, `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 21. `scenarios/startup_to_power.py` -- Scenario 1: Startup to Power

**Purpose:** Cold shutdown to 50% power. The operator withdraws rods, achieves criticality, increases power to 45-55%, and holds stable for 30 sim-seconds.

| Export | Type | Description |
|--------|------|-------------|
| `StartupToPower` | class | Inherits `ScenarioDefinition` |

**Initial conditions:** Cold shutdown (default `Simulator()`), throttle closed (`sg_heat_fraction=0.0`), `xenon_speed=60`.

**Success:** Power between 45-55% for 30 continuous sim-seconds.

**Imports:** `scenarios/base.py` (ObjectiveStatus, ScenarioDefinition), `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 22. `scenarios/xenon_transient.py` -- Scenario 2: Xenon Transient

**Purpose:** Reduce power from 100% to 50% and maintain despite xenon buildup. The operator manages the xenon transient caused by power reduction.

| Export | Type | Description |
|--------|------|-------------|
| `XenonTransient` | class | Inherits `ScenarioDefinition` |

**Initial conditions:** 100% power with equilibrium xenon (`initialize_at_power(1.0)`), throttle open, `xenon_speed=120`.

**Success:** Power between 45-55% for 60 continuous sim-seconds.
**Failure:** Power exceeds 110% or drops below 5%.

**Imports:** `scenarios/base.py` (ObjectiveStatus, ScenarioDefinition), `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 23. `scenarios/emergency_shutdown.py` -- Scenario 3: Emergency Shutdown

**Purpose:** SCRAM the reactor and cool down to safe temperature. The operator performs an emergency shutdown from full power.

| Export | Type | Description |
|--------|------|-------------|
| `EmergencyShutdown` | class | Inherits `ScenarioDefinition` |

**Initial conditions:** 100% power with equilibrium xenon (`initialize_at_power(1.0)`), throttle open.

**Success:** T_ave < 200 degC, reactor scrammed, n < 0.01.
**Failure:** T_fuel > 1200 degC, or SCRAM not initiated within 300 sim-seconds.

**Imports:** `scenarios/base.py` (ObjectiveStatus, ScenarioDefinition), `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 24. `main.py` -- Entry Point

**Purpose:** CLI entry point for SimLab. Parses command-line arguments and dispatches to the appropriate mode: sandbox, scenario, or test harness.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `run_tests` | function | `() -> None` | Run Phase 1 & 2 physics test scenarios with assertions |
| `main` | function | `() -> None` | CLI dispatch: `--test`, `--scenario N`, or sandbox |

**CLI arguments:**
- No arguments: launch sandbox mode via `terminal/app.py:run()`
- `--scenario N`: launch scenario N (1-3) via `run(mode=SimMode.SCENARIO, scenario=SCENARIOS[n-1])`
- `--test`: run `run_tests()` which executes 7 validation scenarios

**`run_tests` scenarios:**
1. Cold startup (subcritical multiplication)
2. Power operation with feedback
3. Reactor trip (SCRAM)
4. Time warp demo (100x acceleration)
5. Xenon transient after SCRAM
6. Decay heat persistence
7. Detector range transitions
8. Xenon speed independence

**Imports:** `sys`, and lazy imports of `engine/simulation.py`, `physics/` modules, `terminal/app.py`, `scenarios/`.

---

## Navigation

- **Previous:** [Chapter 1: Architecture Overview](01-architecture.md)
- **Next:** [Chapter 3: Data Flow](03-data-flow.md)

---

*SimLab Developer Manual -- Chapter 2: Module Reference*
