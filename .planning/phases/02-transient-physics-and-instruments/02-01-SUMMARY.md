---
phase: 02-transient-physics-and-instruments
plan: 01
subsystem: physics
tags: [xenon-135, iodine-135, decay-heat, neutron-detectors, ode-state-vector, magic-xenon-scaler]

# Dependency graph
requires:
  - phase: 01-01
    provides: "RK4 integrator, ReactorState, ReactorParams, constants"
  - phase: 01-04
    provides: "Simulator class, coupled_derivatives, SimContext"
provides:
  - "Xenon/Iodine ODE derivatives with magic time scaler, equilibrium, reactivity worth"
  - "Decay heat 3-group ODE derivatives, total power fraction, equilibrium"
  - "Source/Intermediate/Power range detector readings with overlap bands"
  - "Extended constants: Xe/I nuclear data, decay heat group coefficients, detector range boundaries"
  - "Extended ReactorParams: xenon, decay heat, and detector parameter fields"
  - "Extended ReactorState: 15-element state vector (I_135, Xe_135, 3 decay groups)"
affects: [02-02-integration, 03-terminal-interface]

# Tech tracking
tech-stack:
  added: []
  patterns: [normalized-xenon-calibration, magic-time-scaler-all-rates, multi-exponential-decay-heat, stateless-detector-model]

key-files:
  created:
    - src/simlab/physics/xenon.py
    - src/simlab/physics/decay_heat.py
    - src/simlab/physics/instruments.py
  modified:
    - src/simlab/constants.py
    - src/simlab/models/parameters.py
    - src/simlab/models/reactor_state.py
    - src/simlab/physics/__init__.py

key-decisions:
  - "Xenon normalization: gamma_I_eff = lambda_I so I_eq=1.0 at n=1.0, sigma_eff derived to make Xe_eq=1.0 -- clean mapping rho_xenon = -0.025 * Xe_135"
  - "Magic time scaler applies to ALL rate constants (production AND removal) to preserve equilibrium at any speed factor -- avoids Pitfall 2 from research"
  - "Detector ranges use simple threshold/overlap model: SOURCE active if n<=5e-4, INTERMEDIATE if 1e-5<=n<=0.5, POWER if n>=0.01 -- no gaps across full operating range"

patterns-established:
  - "Normalized xenon/iodine calibration: Xe_eq=1.0, I_eq=1.0 at n=1.0 with linear rho mapping"
  - "Magic xenon scaler pattern: multiply ALL rate constants by speed factor to compress transient timescale"
  - "Decay heat ODE group pattern: dD_i/dt = alpha_i*n - lambda_i*D_i with equilibrium D_eq = alpha_i*n/lambda_i"
  - "Stateless detector model: pure mapping functions n -> reading, no ODE state"
  - "__main__ self-test pattern for standalone physics module verification"

requirements-completed: [XENO-01, XENO-02, DHEAT-01, DHEAT-02, NEUT-04]

# Metrics
duration: 5min
completed: 2026-02-21
---

# Phase 2 Plan 01: Transient Physics Data Foundation Summary

**Xenon/Iodine coupled ODEs with 60x magic time scaler (equilibrium -2500 pcm), 3-group decay heat model (~7% at full power), and overlapping SR/IR/PR neutron detector instrumentation -- all as standalone physics modules with 15-element extended state vector**

## Performance

- **Duration:** 5 min
- **Started:** 2026-02-21T20:30:17Z
- **Completed:** 2026-02-21T20:36:11Z
- **Tasks:** 2
- **Files modified:** 7

## Accomplishments
- Extended state vector from 10 to 15 elements (I_135, Xe_135, 3 decay heat groups) without changing existing y[0:10] indices
- Xenon/Iodine physics with magic time scaler: equilibrium Xe_135=1.0 at n=1.0, rho_xenon=-2500 pcm, speed-independent equilibrium verified at 1x/10x/60x/360x
- Decay heat 3-group model: total ~6.9% at full power equilibrium, proper post-shutdown decay with short-lived group decaying faster than long-lived
- Neutron detector instrumentation: three overlapping ranges with no gaps from 1e-8 to 1.2, correct transitions at overlap boundaries
- All modules include __main__ self-test blocks validating physics behavior
- Steady-state initialization properly sets xenon/iodine and decay heat at equilibrium for any power level

## Task Commits

Each task was committed atomically:

1. **Task 1: Add Phase 2 constants, parameters, and state fields** - `9545d25` (feat)
2. **Task 2: Create xenon, decay heat, and instrument physics modules** - `65db615` (feat)

## Files Created/Modified
- `src/simlab/constants.py` - Added xenon/iodine nuclear data, decay heat 3-group parameters, detector range boundaries
- `src/simlab/models/parameters.py` - Added xenon fields (gamma_I_eff, sigma_eff, xe_worth_coefficient, xenon_speed), decay heat fields (n_decay_groups, dh_alpha, dh_lambda), detector fields (sr/ir/pr boundaries)
- `src/simlab/models/reactor_state.py` - Extended with I_135, Xe_135, decay_groups fields; 15-element to_vector/from_vector; equilibrium initialization in steady_state
- `src/simlab/physics/xenon.py` - xenon_derivatives (with magic scaler), xenon_equilibrium, xenon_reactivity, self-test
- `src/simlab/physics/decay_heat.py` - decay_heat_derivatives, total_decay_heat_fraction, decay_heat_equilibrium, self-test
- `src/simlab/physics/instruments.py` - source_range_reading, intermediate_range_reading, power_range_reading, active_detector_ranges, self-test
- `src/simlab/physics/__init__.py` - Updated docstring to include new modules

## Decisions Made
- Xenon normalization calibrated so gamma_I_eff = lambda_I (making I_eq=1.0 at n=1.0) and sigma_eff = gamma_I_eff + gamma_Xe_eff - lambda_Xe (making Xe_eq=1.0 at n=1.0). This gives a clean linear mapping: rho_xenon = -0.025 * Xe_135.
- Magic time scaler multiplies ALL rate constants (production AND removal) by xenon_speed. This is critical: scaling only decay constants would shift equilibrium concentrations (Pitfall 2 from research). With all rates scaled, equilibrium is preserved at any speed.
- Detector ranges use simple threshold comparisons rather than a state machine. SOURCE active when n<=sr_upper, INTERMEDIATE when ir_lower<=n<=ir_upper, POWER when n>=pr_lower. Overlap bands provide continuous coverage.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

- **Engine main.py crashes with expanded state vector:** The Phase 1 `coupled_derivatives` function produces a 10-element derivative vector but the state vector is now 15 elements, causing an `IndexError` in the RK4 integrator's vector addition. This is expected -- Plan 02-02 (Integration) will wire the new physics into coupled_derivatives. No fix needed in this plan.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Three standalone physics modules ready for integration into coupled_derivatives (Plan 02-02)
- Extended state vector and parameters ready for the integration wiring
- All modules self-tested in isolation; Plan 02-02 will wire xenon reactivity into compute_reactivity, decay heat into thermal energy balance, and expand coupled_derivatives to produce 15-element derivatives
- Detector instrumentation ready for Phase 3 terminal UI display

## Self-Check: PASSED

All 8 files verified on disk. Both task commits (9545d25, 65db615) verified in git log.

---
*Phase: 02-transient-physics-and-instruments*
*Completed: 2026-02-21*
