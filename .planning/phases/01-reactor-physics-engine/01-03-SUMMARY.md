---
phase: 01-reactor-physics-engine
plan: 03
subsystem: engine
tags: [point-kinetics, thermal-hydraulics, steam-generator, ode-derivatives, energy-balance]

# Dependency graph
requires:
  - phase: 01-01
    provides: "ReactorParams, ReactorState, RK4 integrator, Keepin 6-group constants"
provides:
  - "neutronics_derivatives: point kinetics with 6 delayed groups + source"
  - "precursor_equilibrium: steady-state precursor initialization"
  - "thermal_derivatives: 3-node fuel/hot-leg/cold-leg energy balance"
  - "sg_heat_removal: lumped steam generator heat transfer model"
affects: [01-04]

# Tech tracking
tech-stack:
  added: []
  patterns: [3-node-lumped-thermal, point-kinetics-6group, normalized-neutron-source]

key-files:
  created:
    - src/simlab/physics/neutronics.py
    - src/simlab/physics/thermal.py
    - src/simlab/physics/steam_generator.py
  modified:
    - src/simlab/models/reactor_state.py

key-decisions:
  - "Neutron source normalized to fractional power: S = source / rated_power for unit consistency with n"
  - "SG determines T_hot at equilibrium: T_hot = T_secondary + P/UA_sg (fixes steady_state initialization)"
  - "Thermal model does NOT compute feedback reactivity; coupling is through reactivity module (Plan 02)"

patterns-established:
  - "Derivative functions take pre-computed inputs (e.g., sg_removal) rather than computing them internally"
  - "Steady-state temperatures derived from simultaneous SG + flow transport + fuel-to-coolant balance"
  - "No clamping inside derivative functions; clamping happens after ODE step"

requirements-completed: [NEUT-01, NEUT-02, THML-01, THML-02, THML-03, THML-04, THML-05, STEM-01]

# Metrics
duration: 4min
completed: 2026-02-21
---

# Phase 1 Plan 03: Physics Derivatives Summary

**Point kinetics with 6 delayed precursor groups, 3-node thermal-hydraulic energy balance, and lumped steam generator heat removal for coupled ODE integration**

## Performance

- **Duration:** 4 min
- **Started:** 2026-02-21T19:37:47Z
- **Completed:** 2026-02-21T19:41:29Z
- **Tasks:** 2
- **Files modified:** 4

## Accomplishments
- Point kinetics derivatives matching textbook equations: dn/dt with 6 delayed groups, external source, and precursor equilibrium function
- 3-node lumped thermal model (fuel, hot leg, cold leg) with flow transport and fuel-to-coolant heat transfer
- Steam generator heat removal proportional to primary-secondary temperature difference with controllable heat_fraction
- Fixed ReactorState.steady_state() to satisfy all thermal balance equations simultaneously (SG + flow + fuel constraints)

## Task Commits

Each task was committed atomically:

1. **Task 1: Implement point kinetics neutronics derivatives** - `bfb7342` (feat)
2. **Task 2: Implement thermal-hydraulics and steam generator derivatives** - `a3a5491` (feat)

## Files Created/Modified
- `src/simlab/physics/neutronics.py` - Point kinetics derivatives (dn/dt + 6 dCi/dt) with source term and precursor equilibrium
- `src/simlab/physics/thermal.py` - 3-node thermal-hydraulic derivatives (dTf/dt, dTh/dt, dTc/dt)
- `src/simlab/physics/steam_generator.py` - Lumped SG heat removal: Q = UA * fraction * (T_hot - T_secondary)
- `src/simlab/models/reactor_state.py` - Fixed steady_state() to properly solve coupled thermal equilibrium

## Decisions Made
- Neutron source normalized to fractional power units (S = source/rated_power) for dimensional consistency with n
- thermal_derivatives takes pre-computed sg_removal rather than calling sg_heat_removal internally, keeping the derivative function pure
- Thermal module documents that temperature feedback (Doppler, MTC) is handled by the reactivity module, not computed here

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed ReactorState.steady_state() thermal equilibrium**
- **Found during:** Task 2 (Thermal derivatives verification)
- **Issue:** steady_state() set T_cool_avg = T_cool_ref regardless of power, which doesn't satisfy the SG heat balance equation. At full power, Q_sg = 2.36e9 W but the cold leg equation required Q_sg = P = 3.4e9 W, producing a 104 degC/s residual derivative.
- **Fix:** Derived T_hot from SG balance (T_hot = T_secondary + P/UA_sg), then T_cold from flow balance, giving consistent equilibrium where all three derivatives are zero to machine precision.
- **Files modified:** src/simlab/models/reactor_state.py
- **Verification:** All thermal derivatives at equilibrium < 1e-13 degC/s. Neutronics test also re-verified passing.
- **Committed in:** a3a5491 (Task 2 commit)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Essential fix for physical correctness. Steady-state temperatures now satisfy all energy balance equations simultaneously. No scope creep.

## Issues Encountered

None beyond the deviation documented above.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- All derivative functions ready for the coupled ODE integrator (Plan 04)
- neutronics_derivatives returns (dn_dt, dC_dt) compatible with RK4 integrator's flat vector format
- thermal_derivatives returns (dTf_dt, dTh_dt, dTc_dt) for the temperature portion of the state vector
- sg_heat_removal called by the ODE coupling function before thermal_derivatives
- Equilibrium temperatures at full power: T_fuel=650.8, T_hot=328.0, T_cold=293.7 degC

## Self-Check: PASSED

All 4 files verified on disk. Both task commits (bfb7342, a3a5491) verified in git log.

---
*Phase: 01-reactor-physics-engine*
*Completed: 2026-02-21*
