# Chapter 2: Module Reference

This chapter documents every source file in the SimLab codebase. Modules are presented in dependency order -- each module depends only on modules listed before it. For each module, the documentation covers its purpose, public exports (classes, functions, constants), and imports from other modules.

The v2.0 codebase contains 42 source files across 8 packages. Ten new modules were added in v2.0 (config, samarium, pressurizer, monitoring/alarms, automation/manager, automation/power_ascension, automation/load_follow, scenarios/scoring, persistence) and several existing modules were updated.

---

## 1. `constants.py` -- Nuclear Constants

**Purpose:** Defines all nuclear physics constants used throughout the simulator as module-level variables. This is the single source of truth for delayed neutron data, xenon/iodine nuclear data, samarium/promethium nuclear data, decay heat parameters, simulation timing, and detector range boundaries.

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
| `PM149_HALF_LIFE` | `float` | Pm-149 half-life (53.08 hr in seconds) |
| `LAMBDA_PM149` | `float` | Pm-149 decay constant (~3.63e-6 /s) |
| `SM149_WORTH_FULL_POWER` | `float` | Equilibrium Sm-149 worth (0.007 dk/k = 700 pcm) |
| `NUM_DECAY_GROUPS` | `int` | Number of decay heat groups (3) |
| `DECAY_HEAT_GROUPS` | `list[dict]` | Decay heat group parameters (alpha, lambda, name) |
| `SR_LOWER`, `SR_UPPER` | `float` | Source range boundaries (1e-8 to 5e-4) |
| `SR_CPS_AT_SOURCE`, `SR_CPS_AT_UPPER` | `float` | Source range CPS limits (0.5 to 5e5) |
| `IR_LOWER`, `IR_UPPER` | `float` | Intermediate range boundaries (1e-5 to 0.5) |
| `PR_LOWER`, `PR_UPPER` | `float` | Power range boundaries (0.01 to 1.2) |

**v2.0 additions:** Pm-149/Sm-149 nuclear data constants (`PM149_HALF_LIFE`, `LAMBDA_PM149`, `SM149_WORTH_FULL_POWER`).

**Imports:** None (leaf module).

---

## 2. `config.py` -- SimConfig Feature Toggle

**Purpose:** Defines the `SimConfig` dataclass that controls which v2 physics features are active. Feature toggling uses coefficient zeroing at initialization time -- disabled features have their physics coefficients set to 0.0, producing zero runtime overhead in the ODE integration hot path.

| Export | Type | Description |
|--------|------|-------------|
| `SimConfig` | `dataclass` | Feature toggle configuration with 4 boolean flags |

**Key Attributes:**

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `enable_boron` | `bool` | `True` | Enable boron concentration control and reactivity |
| `enable_samarium` | `bool` | `True` | Enable Pm-149/Sm-149 fission product dynamics |
| `enable_pressurizer` | `bool` | `True` | Enable pressurizer pressure/level tracking |
| `enable_alarms` | `bool` | `True` | Enable alarm/annunciator monitoring system |

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `v1_mode` | `(cls) -> SimConfig` | All v2 features disabled (all flags False) |
| `v2_mode` | `(cls) -> SimConfig` | All features enabled (default constructor) |

**Imports:** None (leaf module -- no simlab imports).

---

## 3. `models/parameters.py` -- ReactorParams Dataclass

**Purpose:** Defines the `ReactorParams` dataclass containing all 50+ physical constants and tuning parameters for the reactor model. Default values represent a typical 3400 MWt PWR training simulator. All fields are mutable to allow scenario customization.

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
| Samarium | `lambda_Pm`, `gamma_Pm_eff`, `sigma_Sm_eff`, `sm_worth_coefficient` | Pm-149/Sm-149 rate constants and worth coefficient |
| Boron | `boron_worth_coeff`, `borate_rate`, `dilute_rate`, `boron_max_ppm`, `boron_initial_ppm` | Boron reactivity, flow rates, concentration limits |
| Pressurizer | `przr_pressure_ref`, `przr_K_p_T`, `przr_heater_rate`, `przr_spray_rate`, `przr_tau`, `przr_level_ref`, `przr_K_level`, `przr_T_ave_ref`, `przr_pressure_min/max`, `przr_level_min/max` | Pressurizer model parameters |
| Decay heat | `n_decay_groups`, `dh_alpha`, `dh_lambda` | 3-group exponential parameters |
| Detectors | `sr_lower`, `sr_upper`, `sr_cps_at_source`, `sr_cps_at_upper`, `ir_lower`, `ir_upper`, `pr_lower`, `pr_upper` | Detector range boundaries |

**v2.0 additions:** Samarium parameters (`lambda_Pm`, `gamma_Pm_eff`, `sigma_Sm_eff`, `sm_worth_coefficient`), boron parameters (`boron_worth_coeff`, `borate_rate`, `dilute_rate`, `boron_max_ppm`, `boron_initial_ppm`), pressurizer parameters (all `przr_*` fields).

**Property:**

| Name | Returns | Description |
|------|---------|-------------|
| `beta_total` | `float` | Sum of all `beta_i` values |

**Imports:** `constants.py` (BETA_I, LAMBDA_I, LAMBDA_PM149, SM149_WORTH_FULL_POWER, decay heat groups, detector constants, xenon/iodine constants).

---

## 4. `models/reactor_state.py` -- ReactorState Dataclass

**Purpose:** Defines the `ReactorState` dataclass representing the complete dynamic state of the reactor at a single point in time. Provides methods to convert between named-field form and the 17-element flat vector used by the ODE solver, plus class methods for standard initial conditions.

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
| `Pm_149` | `float` | 0.0 | Promethium-149 normalized concentration |
| `Sm_149` | `float` | 0.0 | Samarium-149 normalized concentration |
| `sim_time` | `float` | 0.0 | Simulation clock (s), not part of ODE vector |

**Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `to_vector` | `() -> list[float]` | Pack state into 17-element flat list for ODE solver |
| `from_vector` | `(cls, vec, sim_time, n_decay_groups) -> ReactorState` | Unpack flat vector back to dataclass |
| `cold_shutdown` | `(cls, params: ReactorParams) -> ReactorState` | Cold zero-power state with source-driven equilibrium |
| `steady_state` | `(cls, power_fraction, params) -> ReactorState` | Thermal/neutronic equilibrium at given power |

**Property:**

| Name | Returns | Description |
|------|---------|-------------|
| `T_ave` | `float` | Average coolant temperature: (T_hot + T_cold) / 2 |

**State vector layout:** `[n, C1..C6, T_fuel, T_hot, T_cold, I_135, Xe_135, D1..D3, Pm_149, Sm_149]` (17 elements).

**v2.0 changes:** State vector expanded from 15 to 17 elements. New fields `Pm_149` and `Sm_149` appended at indices y[15] and y[16]. Existing indices unchanged. `cold_shutdown()` initializes both to 0.0. `steady_state()` computes equilibrium samarium/promethium.

**Imports:** `models/parameters.py` (ReactorParams), `physics/samarium.py` (samarium_equilibrium).

---

## 5. `physics/neutronics.py` -- Point Kinetics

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

## 6. `physics/reactivity.py` -- Reactivity Computation

**Purpose:** Computes total reactivity (dk/k) as the sum of core excess, control rod worth, Doppler feedback, moderator temperature feedback, xenon poisoning, samarium poisoning, and boron worth. Called at every RK4 sub-step.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `PCM_PER_DKK` | `float` | `1e5` | Conversion factor: 1 dk/k = 100,000 pcm |
| `to_pcm` | function | `(dkk: float) -> float` | Convert dk/k to pcm |
| `compute_reactivity` | function | `(rod1, rod2, T_fuel, T_coolant, Xe_135, params, Sm_149=0.0, boron_ppm=0.0) -> float` | Total reactivity from all contributions |
| `reactivity_breakdown` | function | `(rod1, rod2, T_fuel, T_coolant, Xe_135, params, Sm_149=0.0, boron_ppm=0.0) -> dict[str, float]` | Individual contributions: core, rod1, rod2, doppler, moderator, xenon, samarium, boron, total |

**v2.0 changes:** `compute_reactivity()` and `reactivity_breakdown()` extended with keyword arguments `Sm_149` and `boron_ppm` (both default 0.0 for backward compatibility). Breakdown dict includes new `samarium` and `boron` keys.

**Imports:** `physics/control_rods.py` (ControlRodGroup), `physics/samarium.py` (samarium_reactivity), `physics/xenon.py` (xenon_reactivity), `models/parameters.py` (ReactorParams).

---

## 7. `physics/control_rods.py` -- Control Rod Model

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

## 8. `physics/thermal.py` -- Thermal-Hydraulics

**Purpose:** Implements the 3-node lumped parameter thermal-hydraulic model computing temperature derivatives for fuel, hot leg, and cold leg. The model tracks heat generation from fission and decay heat, fuel-to-coolant transfer, flow transport, and SG heat removal.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `thermal_derivatives` | function | `(n, T_fuel, T_hot, T_cold, sg_removal, decay_heat_power, params) -> (float, float, float)` | Returns (dTf/dt, dTh/dt, dTc/dt) in degC/s |

**Imports:** `models/parameters.py` (ReactorParams), `physics/steam_generator.py` (sg_heat_removal).

---

## 9. `physics/steam_generator.py` -- SG Heat Removal

**Purpose:** Computes primary-to-secondary heat transfer across the steam generator tubes using a simple lumped-parameter model. No reverse heat flow is modeled.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `sg_heat_removal` | function | `(T_hot, T_secondary, UA_sg, heat_fraction) -> float` | Heat removal rate in watts (always >= 0) |

**Imports:** None (leaf module).

---

## 10. `physics/xenon.py` -- Xenon/Iodine Dynamics

**Purpose:** Implements the normalized Bateman equations for the I-135 to Xe-135 decay chain with a "magic time scaler" that compresses real ~24-hour xenon transients into minutes for interactive play.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `xenon_derivatives` | function | `(n, I_135, Xe_135, params, xenon_speed) -> (float, float)` | Returns (dI/dt, dXe/dt) with time scaling |
| `xenon_equilibrium` | function | `(n, params) -> (float, float)` | Equilibrium (I_eq, Xe_eq) at given power |
| `xenon_reactivity` | function | `(Xe_135, params) -> float` | Xenon reactivity: `-xe_worth_coefficient * Xe_135` |

**Imports:** `models/parameters.py` (ReactorParams).

---

## 11. `physics/samarium.py` -- Samarium-149/Promethium-149 Dynamics

**Purpose:** Implements the normalized Bateman equations for the Pm-149 -> Sm-149 decay chain with a magic time scaler that compresses the real ~500-hour samarium equilibrium timescale into minutes for interactive play. Critical difference from xenon: Samarium-149 is a STABLE isotope with no radioactive decay term. Removal is only by neutron absorption. After shutdown, samarium builds monotonically from Pm-149 decay and never decreases.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `samarium_derivatives` | function | `(n, Pm_149, Sm_149, params, samarium_speed=360.0) -> tuple[float, float]` | Returns (dPm/dt, dSm/dt) with time scaling |
| `samarium_equilibrium` | function | `(n, params) -> tuple[float, float]` | Equilibrium (Pm_eq, Sm_eq); Sm_eq is power-independent |
| `samarium_reactivity` | function | `(Sm_149, params) -> float` | Samarium reactivity: `-sm_worth_coefficient * Sm_149` |

**Key physics:**
- `dPm/dt = gamma_Pm_eff * speed * n - lambda_Pm * speed * Pm`
- `dSm/dt = lambda_Pm * speed * Pm - sigma_Sm_eff * speed * n * Sm` (no decay term!)
- Equilibrium: `Sm_eq = gamma_Pm_eff / sigma_Sm_eff = 1.0` (power-independent)
- Returns `(0.0, 0.0)` for equilibrium when coefficients are zeroed (feature disabled)

**Imports:** `models/parameters.py` (ReactorParams).

---

## 12. `physics/pressurizer.py` -- Pressurizer Pressure and Level

**Purpose:** Implements a simplified pressurizer model as auxiliary state outside the RK4 integration loop. Pressure follows a first-order model driven by average coolant temperature changes, heater/spray control, and a self-regulating relaxation term. Level is a direct function of T_ave (thermal expansion).

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `pressurizer_update` | function | `(pressure, level, T_ave, T_ave_prev, heater_on, spray_on, dt, params) -> tuple[float, float]` | Returns (new_pressure, new_level) after one Euler step |

**Pressure model:**
- `dp/dt = K_p_T * dT_ave/dt + heater_rate * heater - spray_rate * spray - (P - P_ref) / tau`

**Level model:**
- `level = level_ref + K_level * (T_ave - T_ave_ref)` (instantaneous thermal expansion)

**Imports:** `models/parameters.py` (ReactorParams).

---

## 13. `physics/decay_heat.py` -- Decay Heat

**Purpose:** Implements a 3-group multi-exponential decay heat model based on ANS-5.1 derived parameters. Groups represent short-lived (~20s), medium-lived (~30min), and long-lived (~10hr) fission products.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `decay_heat_derivatives` | function | `(n, decay_groups, params) -> list[float]` | Returns [dD1/dt, dD2/dt, dD3/dt] |
| `total_decay_heat_fraction` | function | `(decay_groups, params) -> float` | Total decay heat as fraction of rated power |
| `decay_heat_equilibrium` | function | `(n, params) -> list[float]` | Equilibrium group inventories at steady power |

**Imports:** `models/parameters.py` (ReactorParams).

---

## 14. `physics/instruments.py` -- Detector Readings

**Purpose:** Maps the neutron population to three overlapping detector range readings covering 10+ decades from startup to full power. These are stateless mapping functions with no ODE state.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `source_range_reading` | function | `(n, params) -> float` | Source range in CPS (linear proportional to n) |
| `intermediate_range_reading` | function | `(n, params) -> float` | Intermediate range in decades (log10 of n) |
| `power_range_reading` | function | `(n, params) -> float` | Power range in percent of rated (n * 100) |
| `active_detector_ranges` | function | `(n, params) -> list[str]` | List of active range names: "SOURCE", "INTERMEDIATE", "POWER" |

**Imports:** `math` (log10), `models/parameters.py` (ReactorParams).

---

## 15. `engine/integrator.py` -- RK4 Solver

**Purpose:** Implements a classic 4th-order Runge-Kutta single-step integrator operating on plain Python lists. Provides vector math helpers for list-based arithmetic.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `vadd` | function | `(a, b) -> list[float]` | Element-wise vector addition |
| `vscale` | function | `(v, s) -> list[float]` | Scalar multiplication of a vector |
| `vzero` | function | `(n: int) -> list[float]` | Create zero vector of length n |
| `rk4_step` | function | `(f, t, y, dt, params) -> list[float]` | Single RK4 step: y_new at t+dt |

**Imports:** `typing` (Any, Callable).

---

## 16. `engine/simulation.py` -- Coupled ODE System and Simulator

**Purpose:** Wires all physics modules into a single 17-element ODE system integrated by RK4. The `Simulator` class owns the reactor state, control rods, boron and pressurizer auxiliary state, and integration loop. Implements the Fix Your Timestep accumulator pattern for frame-rate-independent physics. Applies SimConfig coefficient zeroing at initialization.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `SimContext` | `dataclass` | -- | Context object holding params, rods, SG fraction, xenon/samarium speed, boron_ppm |
| `coupled_derivatives` | function | `(t, y, sim_context) -> list[float]` | Full 17-element derivative vector |
| `Simulator` | class | -- | Main simulation engine |

**`SimContext` attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `params` | `ReactorParams` | Physical constants |
| `rod1` | `ControlRodGroup` | Shutdown rods |
| `rod2` | `ControlRodGroup` | Regulating rods |
| `sg_heat_fraction` | `float` | SG throttle (0.0 to 1.0) |
| `xenon_speed` | `float` | Magic xenon time scaler |
| `samarium_speed` | `float` | Magic samarium time scaler |
| `boron_ppm` | `float` | Current boron concentration (ppm) |

**`coupled_derivatives` steps:**
1. Unpack 17-element state vector
2. Compute reactivity (rods + feedback + xenon + samarium + boron)
3. Compute neutronics derivatives (dn/dt, dC/dt)
4. Compute xenon/iodine derivatives (dI/dt, dXe/dt)
5. Compute samarium/promethium derivatives (dPm/dt, dSm/dt)
6. Compute decay heat derivatives (dD/dt)
7. Compute total decay heat power for thermal balance
8. Compute SG heat removal
9. Compute thermal derivatives (dTf/dt, dTh/dt, dTc/dt)
10. Pack into 17-element derivative vector

**`Simulator` key attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `state` | `ReactorState` | Current reactor state (17-element ODE + sim_time) |
| `rod1` | `ControlRodGroup` | Group 1 (shutdown, 8000 pcm) |
| `rod2` | `ControlRodGroup` | Group 2 (regulating, 1000 pcm) |
| `params` | `ReactorParams` | Physical constants |
| `config` | `SimConfig` | Feature toggle configuration |
| `time_warp` | `int` | Speed multiplier (1, 10, or 100) |
| `xenon_speed` | `float` | Xenon time compression factor |
| `samarium_speed` | `float` | Samarium time compression factor |
| `sg_heat_fraction` | `float` | SG throttle position |
| `boron_ppm` | `float` | Current boron concentration (ppm) |
| `boron_rate` | `float` | Boron change rate (ppm/s), positive=borate |
| `przr_pressure` | `float` | Pressurizer pressure (psi) |
| `przr_level` | `float` | Pressurizer level (%) |
| `heater_on` | `bool` | Pressurizer heaters energized |
| `spray_on` | `bool` | Pressurizer spray active |
| `running` | `bool` | Whether simulation is active |
| `dt` | `float` | Fixed physics timestep (5ms) |
| `accumulator` | `float` | Accumulated sim time awaiting integration |

**`Simulator` key methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(params=None, config=None)` | Initialize at cold shutdown with coefficient zeroing |
| `step` | `(wall_dt: float) -> None` | Advance simulation with accumulator pattern (includes boron/pressurizer pre-RK4) |
| `scram` | `() -> None` | Trigger emergency SCRAM on both rod groups |
| `set_time_warp` | `(factor: int) -> None` | Set speed multiplier (1, 10, 100) |
| `get_power_percent` | `() -> float` | Current power as percentage |
| `get_reactivity_breakdown` | `() -> dict[str, float]` | All reactivity contributions in dk/k (includes samarium, boron) |
| `initialize_at_power` | `(power_fraction: float) -> None` | Reset to steady-state with equilibrium boron, samarium, pressurizer |
| `set_xenon_speed` | `(factor: float) -> None` | Set xenon time compression |
| `set_samarium_speed` | `(factor: float) -> None` | Set samarium time compression |
| `get_xenon_worth` | `() -> float` | Current xenon reactivity (dk/k) |
| `get_samarium_worth` | `() -> float` | Current samarium reactivity (dk/k) |
| `get_boron_worth` | `() -> float` | Current boron reactivity (dk/k) |
| `get_decay_heat_fraction` | `() -> float` | Current decay heat fraction of rated power |
| `borate` | `() -> None` | Start adding boron (positive ppm/s) |
| `dilute` | `() -> None` | Start removing boron (negative ppm/s) |
| `stop_boron` | `() -> None` | Stop boron concentration change |
| `toggle_heaters` | `() -> bool` | Toggle pressurizer heaters, returns new state |
| `toggle_spray` | `() -> bool` | Toggle pressurizer spray, returns new state |
| `restore_state` | `(data: dict) -> None` | Restore from save dict (reinit + overwrite) |

**v2.0 changes:** 17-element ODE system (was 15). SimConfig coefficient zeroing. Boron auxiliary state (pre-RK4 Euler). Pressurizer auxiliary state (pre-RK4). `restore_state()` for persistence. Samarium/boron reactivity in `compute_reactivity()`. SimContext extended with `samarium_speed`, `boron_ppm`.

**Imports:** `config.py` (SimConfig), `constants.py` (DEFAULT_DT, MAX_FRAME_TIME), `engine/integrator.py` (rk4_step), `models/parameters.py` (ReactorParams), `models/reactor_state.py` (ReactorState), `physics/control_rods.py` (ControlRodGroup, integral_worth), `physics/decay_heat.py`, `physics/neutronics.py`, `physics/pressurizer.py` (pressurizer_update), `physics/reactivity.py`, `physics/samarium.py`, `physics/steam_generator.py`, `physics/thermal.py`, `physics/xenon.py`.

---

## 17. `terminal/gauges.py` -- Gauge Drawing Primitives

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

## 18. `terminal/event_log.py` -- Event Log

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

## 19. `terminal/display.py` -- Display Layout and Rendering

**Purpose:** Manages curses windows for each screen region and renders the complete reactor state. The display has a retro 1970s mainframe aesthetic with uppercase headers, color for status indication, and bold/reverse for critical values.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `MIN_HEIGHT` | `int` | `32` | Minimum terminal height (was 24 in v1) |
| `MIN_WIDTH` | `int` | `80` | Minimum terminal width |
| `TerminalTooSmall` | exception | -- | Raised when terminal is below minimum |
| `DisplayLayout` | class | -- | Window manager for all screen regions |
| `render_frame` | function | `(layout, sim, event_log, mode_text, alarm_system=None)` | Full-frame render from Simulator state |

**Screen regions (top to bottom):**

| Region | Height | Contents |
|--------|--------|----------|
| Header | 3 rows | Title, clock, time warp, mode/scenario text |
| Power | 4 rows | Log-scale power gauge, detector range readout |
| Temperatures | 5 rows | T_fuel, T_hot, T_cold bar gauges, T_ave, steam temp |
| Rods | 4 rows | Group 1 and Group 2 position gauges with step counts |
| Systems | 9 rows | Throttle, xenon worth, decay heat, boron PPM+worth, samarium worth, pressurizer pressure+heater, pressurizer level+spray |
| Alarms | 4 rows | Active alarm annunciator panel (header + 3 alarm slots) |
| Event Log | variable | Scrolling timestamped messages (fills remaining space) |
| Key Legend | 2 rows | Two-row key bindings strip |

**v2.0 changes:** `MIN_HEIGHT` increased from 24 to 32. `SYSTEMS_H` increased from 4 to 9 (added boron, samarium, pressurizer pressure/level rows). New `ALARMS_H=4` region for alarm annunciator panel. Key legend expanded to 2 rows. `render_frame()` gains `alarm_system` parameter. `_render_systems()` renders 7 data rows. `_render_alarms()` shows up to 3 active alarms with severity colors.

**Imports:** `curses`, `engine/simulation.py` (Simulator), `physics/instruments.py`, `physics/reactivity.py` (to_pcm), `terminal/event_log.py` (EventLog), `terminal/input_handler.py` (format_key_legend), `terminal/gauges.py` (color constants, draw functions, format_sim_time).

---

## 20. `terminal/input_handler.py` -- Keyboard Input

**Purpose:** Maps keyboard keys to simulator commands (rod control, throttle, boron, pressurizer heaters/spray, alarm acknowledge, SCRAM, time warp, automation scripts, save state) and dispatches actions through the Simulator API. Logs operator actions to the event log.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `KEY_MAP` | `dict[int, tuple[str, str]]` | -- | Maps key codes to (display_label, action_name) tuples |
| `handle_input` | function | `(key, sim, event_log, wall_dt, auto_manager=None, alarm_system=None, save_callback=None) -> bool` | Process keypress, return False to quit |
| `format_key_legend` | function | `() -> list[str]` | Two-row compact key bindings list for display |

**Key bindings (17 bindings):**

| Key | Action | Description |
|-----|--------|-------------|
| W/S | `rod1_out`/`rod1_in` | Rod Group 1 raise/lower |
| E/D | `rod2_out`/`rod2_in` | Rod Group 2 raise/lower |
| R/F | `throttle_up`/`throttle_down` | Throttle open/close (5% steps) |
| A/Z | `borate`/`dilute` | Start boron add/remove (continuous) |
| X | `stop_boron` | Stop boron change |
| H | `toggle_heaters` | Toggle pressurizer heaters |
| J | `toggle_spray` | Toggle pressurizer spray |
| K | `ack_alarms` | Acknowledge all active alarms |
| T | `time_warp` | Cycle: 1x -> 10x -> 100x -> 1x |
| G | `go_critical` | Toggle go-critical automation (start/abort) |
| P | `power_ascension` | Power ascension to 50% (start/abort) |
| L | `load_follow` | Load follow to 75% (start/abort) |
| F5 | `save_state` | Save reactor state to timestamped JSON file |
| SPACE | `scram` | Emergency SCRAM |
| Q | `quit` | Exit simulator |

**v2.0 changes:** Expanded from 7 to 17 key bindings. Added boron (A/Z/X), pressurizer (H/J), alarm acknowledge (K), power ascension (P), load follow (L), save (F5). `handle_input()` gains `auto_manager`, `alarm_system`, `save_callback` parameters. `format_key_legend()` returns `list[str]` (two rows) instead of single string. Manual rod/SCRAM keys call `auto_manager.abort_if_active()` (operator interlock).

**Imports:** `curses`, `engine/simulation.py` (Simulator), `terminal/event_log.py` (EventLog), `automation/manager.py` (AutomationManager, TYPE_CHECKING), `monitoring/alarms.py` (AlarmSystem, TYPE_CHECKING).

---

## 21. `terminal/app.py` -- Main Curses Loop

**Purpose:** Wires together the Simulator, DisplayLayout, EventLog, InputHandler, AutomationManager, AlarmSystem, Scenario system, and ScenarioScorer into a single-threaded real-time loop running at ~10 FPS.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `run` | function | `(mode=SANDBOX, scenario=None, config=None, load_path=None) -> None` | Entry point: launches `curses.wrapper(main_loop)` |

**Frame sequence in `main_loop`:**
1. Measure wall-clock delta (`time.perf_counter`)
2. Advance physics (`sim.step(wall_dt)`)
3. Step automation (`auto_manager.step(sim, wall_dt, event_log)`)
3.5. Evaluate alarms (build `ReactorSnapshot`, `alarm_system.evaluate()`, diff transitions)
3.6. Update scorer (`scorer.update(sim, sim_dt)`)
4. Check scenario objective (if scenario mode) -- finalize scorer on completion
5. Process keyboard input (`stdscr.getch` -> `handle_input`)
6. Handle terminal resize (`KEY_RESIZE` -> `layout.recreate`)
7. Build `mode_text` string for header display
8. Render display (`render_frame`)

**v2.0 changes:** `AutomationManager` replaces standalone `GoCriticalAutomaton`. `AlarmSystem` created and evaluated each frame (pure observer). `ScenarioScorer` created by scenario and updated each frame. `load_path` parameter for state restoration. Score report displayed on both SUCCESS and FAILED. Alarm transition logging to event log. `run()` gains `config` and `load_path` parameters.

**Imports:** `curses`, `json`, `sys`, `time`, `functools.partial`, `pathlib.Path`, `automation/manager.py` (AutomationManager), `config.py` (SimConfig), `engine/simulation.py` (Simulator), `monitoring/alarms.py` (AlarmStatus, AlarmSystem, DEFAULT_ALARMS, ReactorSnapshot), `physics/reactivity.py` (to_pcm), `scenarios/base.py` (ObjectiveStatus, ScenarioDefinition, SimMode), `scenarios/scoring.py` (ScenarioScorer), `terminal/display.py`, `terminal/event_log.py`, `terminal/gauges.py`, `terminal/input_handler.py`.

---

## 22. `monitoring/__init__.py` -- Monitoring Package

**Purpose:** Package marker for the monitoring subsystem. Contains a brief docstring.

**Imports:** None.

---

## 23. `monitoring/alarms.py` -- Alarm System

**Purpose:** Alarm annunciator system with configurable threshold monitoring. Evaluates reactor state snapshots against setpoint thresholds with hysteresis deadbands to prevent alarm chatter. The system is a pure observer -- it takes an immutable `ReactorSnapshot` and never imports or references the simulation engine.

| Export | Type | Description |
|--------|------|-------------|
| `AlarmSeverity` | `Enum` | Visual severity: WARNING (yellow), ALARM (red) |
| `AlarmStatus` | `Enum` | Lifecycle: CLEAR, ACTIVE, ACKNOWLEDGED |
| `ReactorSnapshot` | `NamedTuple` | Immutable snapshot of reactor state for alarm evaluation |
| `AlarmDefinition` | `dataclass` | Static alarm point definition (name, parameter, setpoint, severity, deadband, high) |
| `AlarmState` | `dataclass` | Runtime state of a single alarm point |
| `AlarmSystem` | class | Threshold alarm evaluator with hysteresis deadbands |
| `DEFAULT_ALARMS` | `list[AlarmDefinition]` | 11 default alarm setpoints covering power, fuel temp, pressure, level, reactivity |

**`ReactorSnapshot` fields:**

| Field | Type | Description |
|-------|------|-------------|
| `power_pct` | `float` | Reactor power % |
| `T_fuel` | `float` | Fuel temperature degC |
| `T_hot` | `float` | Hot leg temperature degC |
| `T_cold` | `float` | Cold leg temperature degC |
| `T_ave` | `float` | Average coolant temperature degC |
| `pressure` | `float` | Pressurizer pressure psi |
| `level` | `float` | Pressurizer level % |
| `xenon_worth_pcm` | `float` | Xenon reactivity pcm |
| `boron_ppm` | `float` | Boron concentration ppm |
| `total_rho_pcm` | `float` | Total reactivity pcm |

**`AlarmSystem` key methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(definitions: list[AlarmDefinition])` | Create evaluator with alarm point list |
| `evaluate` | `(snapshot: ReactorSnapshot, sim_time: float) -> None` | Evaluate all alarms against snapshot |
| `acknowledge_all` | `() -> int` | Acknowledge all ACTIVE alarms, return count |
| `active_alarms` | `() -> list[AlarmState]` | Return all non-CLEAR alarms (ACTIVE + ACKNOWLEDGED) |
| `active_count` | `() -> int` | Return count of ACTIVE (unacknowledged) alarms only |

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `alarms` | `list[AlarmState]` | Runtime state for each alarm point |

**Imports:** None from simlab (standalone module). Uses `dataclasses`, `enum`, `typing`.

---

## 24. `automation/go_critical.py` -- Go-Critical State Machine

**Purpose:** Automates the reactor startup procedure by withdrawing control rod Group 1 in adaptive bursts while monitoring reactivity for criticality detection. The automaton runs single-threaded (curses-safe) and uses only the public Simulator API.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `GoCriticalPhase` | `Enum` | -- | States: IDLE, WITHDRAWING, PAUSE_MONITOR, CRITICAL, ABORTED |
| `GoCriticalAutomaton` | `dataclass` | -- | Automated go-critical state machine |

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

**Imports:** `dataclasses`, `enum`, `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 25. `automation/power_ascension.py` -- Power Ascension State Machine

**Purpose:** Automates reactor power ramp-up by progressively withdrawing control rods and adjusting steam generator throttle to reach a target power level. Uses proportional control with adaptive rod stepping.

| Export | Type | Description |
|--------|------|-------------|
| `PowerAscensionPhase` | `Enum` | States: IDLE, RAMPING, STABILIZING, COMPLETE, ABORTED |
| `PowerAscensionAutomaton` | `dataclass` | Power ascension state machine |

**`PowerAscensionAutomaton` key attributes:**

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `phase` | `PowerAscensionPhase` | IDLE | Current automaton state |
| `target_power` | `float` | 0.5 | Target power as fraction (0.0 to 1.0) |
| `stable_time` | `float` | 0.0 | Accumulated sim-time within tolerance (s) |
| `stability_threshold` | `float` | 10.0 | Sim-seconds at target to declare complete |
| `power_tolerance` | `float` | 0.02 | Fraction band around target (+/- 2%) |
| `throttle_step` | `float` | 0.02 | Throttle adjustment per frame |

**`PowerAscensionAutomaton` key methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `start` | `(target_power: float, event_log, sim_time) -> None` | Activate with target power |
| `abort` | `(event_log, sim_time) -> None` | Abort if RAMPING or STABILIZING |
| `step` | `(sim, wall_dt, event_log) -> None` | Advance one frame |
| `is_active` | property -> `bool` | True if RAMPING or STABILIZING |

**Control strategy:** RAMPING phase uses coarse rod1+rod2 withdrawal plus throttle for large errors, fine rod2-only for small errors. Transitions to STABILIZING when within tolerance. STABILIZING uses rod2-only fine adjustment; reverts to RAMPING if error exceeds tolerance. Completes after `stability_threshold` seconds within tolerance.

**Imports:** `dataclasses`, `enum`, `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 26. `automation/load_follow.py` -- Load Follow State Machine

**Purpose:** Automates load following by adjusting regulating rods (rod2 only) and steam generator throttle to track a target power level. Uses proportional control with a 0.5% deadband to avoid hunting.

| Export | Type | Description |
|--------|------|-------------|
| `LoadFollowPhase` | `Enum` | States: IDLE, TRACKING, COMPLETE, ABORTED |
| `LoadFollowAutomaton` | `dataclass` | Load follow state machine |

**`LoadFollowAutomaton` key attributes:**

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `phase` | `LoadFollowPhase` | IDLE | Current automaton state |
| `target_power` | `float` | 0.5 | Target power as fraction (0.0 to 1.0) |
| `stable_time` | `float` | 0.0 | Accumulated sim-time within tolerance (s) |
| `stability_threshold` | `float` | 15.0 | Sim-seconds at target to declare complete |
| `power_tolerance` | `float` | 0.03 | Fraction band around target (+/- 3%) |
| `control_deadband` | `float` | 0.005 | Fraction deadband -- no rod adjustment within 0.5% |
| `throttle_step` | `float` | 0.01 | Throttle adjustment per frame (small for smooth tracking) |

**`LoadFollowAutomaton` key methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `start` | `(target_power: float, event_log, sim_time) -> None` | Activate with target power |
| `abort` | `(event_log, sim_time) -> None` | Abort if TRACKING |
| `step` | `(sim, wall_dt, event_log) -> None` | Advance one frame |
| `is_active` | property -> `bool` | True if TRACKING |

**Control strategy:** Rod2-only with 0.5% deadband. No rod adjustment when within deadband (prevents hunting). Throttle tracks target fraction smoothly. Completes after 15 sim-seconds of stability within 3% tolerance.

**Imports:** `dataclasses`, `enum`, `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 27. `automation/manager.py` -- AutomationManager

**Purpose:** Owns all three automation scripts (go-critical, power ascension, load follow) and enforces the constraint that only one can be active at a time. Starting a new script automatically aborts any currently active script (abort-before-start mutual exclusion).

| Export | Type | Description |
|--------|------|-------------|
| `AutomationManager` | `dataclass` | Mutual exclusion manager for all automation scripts |

**`AutomationManager` key attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `go_critical` | `GoCriticalAutomaton` | Go-critical startup automaton |
| `power_ascension` | `PowerAscensionAutomaton` | Power ascension ramp automaton |
| `load_follow` | `LoadFollowAutomaton` | Load-follow tracking automaton |

**`AutomationManager` key methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `start_go_critical` | `(event_log, sim_time) -> None` | Start go-critical, aborting any active script |
| `start_power_ascension` | `(target: float, event_log, sim_time) -> None` | Start power ascension, aborting any active script |
| `start_load_follow` | `(target: float, event_log, sim_time) -> None` | Start load follow, aborting any active script |
| `abort` | `(event_log, sim_time) -> None` | Abort all scripts unconditionally |
| `abort_if_active` | `(event_log, sim_time) -> None` | Abort only if something is running (manual interlock) |
| `step` | `(sim, wall_dt, event_log) -> None` | Dispatch to whichever script is active |
| `is_active` | property -> `bool` | True if any script is running |
| `active_name` | property -> `str` | Name of active script ("GO CRITICAL", "POWER ASCENSION", "LOAD FOLLOW", or "") |

**Imports:** `automation/go_critical.py` (GoCriticalAutomaton), `automation/power_ascension.py` (PowerAscensionAutomaton), `automation/load_follow.py` (LoadFollowAutomaton), `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 28. `scenarios/base.py` -- Scenario Framework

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
| `create_scorer` | `() -> ScenarioScorer | None` | Create scorer for this scenario (base returns None) |

**Imports:** `enum`, `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 29. `scenarios/scoring.py` -- Scenario Scoring Framework

**Purpose:** Provides the `ScenarioScorer` base class and supporting types for evaluating operator performance during scenario execution. The scoring system uses the read-only observer pattern: scorers read reactor state each frame but never modify it. All timing uses sim_time exclusively.

| Export | Type | Description |
|--------|------|-------------|
| `ScoreEntry` | `NamedTuple` | Single scoring category result (category, score, weight, detail) |
| `ScoreReport` | `dataclass` | Collection of ScoreEntry results with weighted total and format_lines() |
| `ScenarioScorer` | class | Base class for per-scenario scoring |

**`ScoreEntry` fields:**

| Field | Type | Description |
|-------|------|-------------|
| `category` | `str` | Category name (e.g., "TIME TO CRITICAL") |
| `score` | `float` | Score value from 0 to 100 |
| `weight` | `float` | Category weight from 0.0 to 1.0 |
| `detail` | `str` | Human-readable explanation (e.g., "145s", "MAX 52.3%") |

**`ScoreReport` key methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `total` | property -> `float` | Weighted average score (0-100) |
| `format_lines` | `() -> list[str]` | Format report for 80-column event log display |

**`ScenarioScorer` key methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `update` | `(sim: Simulator, dt: float) -> None` | Called each frame with current state and elapsed sim dt |
| `finalize` | `(sim: Simulator) -> ScoreReport` | Produce final score report on scenario completion |

**Imports:** `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 30. `scenarios/startup_to_power.py` -- Scenario 1: Startup to Power

**Purpose:** Cold shutdown to 50% power. The operator withdraws rods, achieves criticality, increases power to 45-55%, and holds stable for 30 sim-seconds.

| Export | Type | Description |
|--------|------|-------------|
| `StartupToPower` | class | Inherits `ScenarioDefinition` |

**Imports:** `scenarios/base.py` (ObjectiveStatus, ScenarioDefinition), `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 31. `scenarios/xenon_transient.py` -- Scenario 2: Xenon Transient

**Purpose:** Reduce power from 100% to 50% and maintain despite xenon buildup. The operator manages the xenon transient caused by power reduction.

| Export | Type | Description |
|--------|------|-------------|
| `XenonTransient` | class | Inherits `ScenarioDefinition` |

**Imports:** `scenarios/base.py` (ObjectiveStatus, ScenarioDefinition), `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 32. `scenarios/emergency_shutdown.py` -- Scenario 3: Emergency Shutdown

**Purpose:** SCRAM the reactor and cool down to safe temperature. The operator performs an emergency shutdown from full power.

| Export | Type | Description |
|--------|------|-------------|
| `EmergencyShutdown` | class | Inherits `ScenarioDefinition` |

**Imports:** `scenarios/base.py` (ObjectiveStatus, ScenarioDefinition), `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 33. `persistence.py` -- Save/Load Reactor State

**Purpose:** Save and load simulation state to/from JSON files. Provides four public functions for persistence. The save format is a flat JSON dict with ~35 fields and a `save_version` field for forward compatibility. Version migration handles v1 saves by inserting defaults for missing v2 fields.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `save_state` | function | `(sim: Simulator) -> dict` | Extract all mutable state into flat dict (~35 fields) |
| `save_to_file` | function | `(sim: Simulator, directory=None) -> Path` | Write save dict to timestamped JSON file |
| `load_from_file` | function | `(filepath: Path) -> dict` | Read JSON and apply version migration |
| `migrate_save` | function | `(data: dict) -> dict` | Fill missing v2 fields with sensible defaults |

**Save format fields (save_version=2):**
- Metadata: `save_version`, `save_timestamp`
- ReactorState: `n`, `precursors`, `T_fuel`, `T_hot`, `T_cold`, `I_135`, `Xe_135`, `decay_groups`, `Pm_149`, `Sm_149`, `sim_time`
- Rod groups: `rod1_position`, `rod1_is_scrammed`, `rod1_scram_start_position`, `rod1_scram_elapsed`, `rod2_*` (same)
- Auxiliary: `sg_heat_fraction`, `time_warp`, `xenon_speed`, `samarium_speed`, `boron_ppm`, `boron_rate`
- Pressurizer: `przr_pressure`, `przr_level`, `heater_on`, `spray_on`
- Config: `enable_boron`, `enable_samarium`, `enable_pressurizer`, `enable_alarms`

**v1 -> v2 migration:** `migrate_save()` uses `dict.setdefault()` to add all missing v2 fields (samarium, boron, pressurizer, alarm config, speed scalers) with sensible defaults.

**Imports:** `config.py` (SimConfig, via TYPE_CHECKING), `engine/simulation.py` (Simulator, TYPE_CHECKING only).

---

## 34. `main.py` -- Entry Point

**Purpose:** CLI entry point for SimLab. Parses command-line arguments and dispatches to the appropriate mode: sandbox, scenario, test harness, or load from save file.

| Export | Type | Signature | Description |
|--------|------|-----------|-------------|
| `run_tests` | function | `(config=None) -> None` | Run physics validation test scenarios with assertions |
| `main` | function | `() -> None` | CLI dispatch: `--test`, `--scenario N`, `--load FILE`, `--v1`, or sandbox |

**CLI arguments:**
- No arguments: launch sandbox mode with all v2 features via `terminal/app.py:run()`
- `--v1`: launch with all v2 features disabled (SimConfig.v1_mode())
- `--no-boron`: disable boron control
- `--no-samarium`: disable samarium dynamics
- `--no-pressurizer`: disable pressurizer tracking
- `--no-alarms`: disable alarm monitoring
- `--scenario N`: launch scenario N (1-3) via `run(mode=SimMode.SCENARIO, scenario=SCENARIOS[n-1])`
- `--load FILE`: load saved state and resume in sandbox mode
- `--test`: run `run_tests()` which executes physics validation scenarios

**v2.0 changes:** Added SimConfig CLI flags (`--v1`, `--no-boron`, `--no-samarium`, `--no-pressurizer`, `--no-alarms`). Added `--load FILE` for persistence. `run_tests()` accepts optional `config` parameter. Flags can be combined (e.g., `--scenario 1 --v1`).

**Imports:** `sys`, and lazy imports of `config.py`, `engine/simulation.py`, `physics/` modules, `terminal/app.py`, `scenarios/`, `persistence.py`.

---

## Navigation

- **Previous:** [Chapter 1: Architecture Overview](01-architecture.md)
- **Next:** [Chapter 3: Data Flow](03-data-flow.md)

---

*SimLab Developer Manual -- Chapter 2: Module Reference*
