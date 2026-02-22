---
phase: 09-reactor-physics-feature-toggle
plan: 01
subsystem: physics
tags: [samarium, promethium, bateman-equations, ode-vector, fission-products, reactivity]

# Dependency graph
requires:
  - phase: 02-transient-physics
    provides: "15-element ODE vector with xenon/iodine Bateman equations and decay heat"
provides:
  - "17-element ODE state vector with Pm-149 (y[15]) and Sm-149 (y[16])"
  - "physics/samarium.py module with samarium_derivatives, samarium_equilibrium, samarium_reactivity"
  - "Samarium reactivity (~-700 pcm) in compute_reactivity() and reactivity_breakdown()"
  - "boron_worth_coeff placeholder (0.0) on ReactorParams for Plan 02"
  - "samarium_speed and boron_ppm on SimContext for Plan 02"
  - "get_samarium_worth() and set_samarium_speed() on Simulator"
affects: [09-02-boron-reactivity, 09-03-feature-toggle, 10-plant-systems]

# Tech tracking
tech-stack:
  added: []
  patterns: ["ODE vector extension by append (existing indices unchanged)", "Magic time scaler for samarium (360x default)"]

key-files:
  created:
    - src/simlab/physics/samarium.py
  modified:
    - src/simlab/constants.py
    - src/simlab/models/parameters.py
    - src/simlab/models/reactor_state.py
    - src/simlab/physics/reactivity.py
    - src/simlab/engine/simulation.py

key-decisions:
  - "Sm-149 modeled as STABLE isotope with no radioactive decay term -- removal by neutron absorption only"
  - "samarium_speed default 360x compresses 500hr equilibrium to ~1.4hr interactive timescale"
  - "Default parameter values with backward-compatible function signatures (Sm_149=0.0, boron_ppm=0.0) ensure zero breaking changes"
  - "boron_worth_coeff placeholder set to 0.0 so boron has no effect until Plan 02"

patterns-established:
  - "ODE vector extension: append new elements at end (y[15], y[16]), never insert mid-vector"
  - "New reactivity terms added as keyword args with defaults to preserve backward compatibility"
  - "Samarium physics mirrors xenon.py structure exactly for consistency"

requirements-completed: [PHYS-04, PHYS-05, PHYS-06, PHYS-07]

# Metrics
duration: 8min
completed: 2026-02-22
---

# Phase 9 Plan 01: Samarium-149 Physics Module and ODE Vector Expansion Summary

**Sm-149/Pm-149 Bateman equations with 17-element ODE vector, samarium reactivity (-700 pcm equilibrium), and magic time scaler (360x)**

## Performance

- **Duration:** 8 min
- **Started:** 2026-02-22T18:48:45Z
- **Completed:** 2026-02-22T18:56:56Z
- **Tasks:** 2
- **Files modified:** 6

## Accomplishments
- Created samarium.py physics module with derivatives, equilibrium, and reactivity functions mirroring xenon.py
- Expanded ODE state vector from 15 to 17 elements (y[15]=Pm_149, y[16]=Sm_149) with zero index disruption
- Samarium reactivity (-700 pcm at equilibrium) integrated into compute_reactivity() and reactivity_breakdown()
- Simulator initializes at equilibrium with samarium balanced by rod position (total rho < 13 pcm at 100%)
- All 7 samarium self-tests pass including power-independence (PHYS-05) and post-shutdown buildup (PHYS-06)
- All Phase 1 and Phase 2 test scenarios pass without regression

## Task Commits

Each task was committed atomically:

1. **Task 1: Create samarium.py physics module and add nuclear constants** - `cfd5316` (feat)
2. **Task 2: Expand ODE vector to 17 elements and integrate samarium into reactor** - `fe237ea` (feat)

## Files Created/Modified
- `src/simlab/physics/samarium.py` - Samarium-149/Promethium-149 Bateman equation derivatives, equilibrium, reactivity, and 7 self-tests
- `src/simlab/constants.py` - Pm-149 nuclear data (half-life 53.08hr, decay constant) and Sm-149 equilibrium worth (700 pcm)
- `src/simlab/models/parameters.py` - Samarium parameters (lambda_Pm, gamma_Pm_eff, sigma_Sm_eff, sm_worth_coefficient, samarium_speed) and boron_worth_coeff placeholder
- `src/simlab/models/reactor_state.py` - Pm_149 and Sm_149 fields, 17-element to_vector/from_vector, steady_state with samarium equilibrium
- `src/simlab/physics/reactivity.py` - Sm_149 and boron_ppm params on compute_reactivity/reactivity_breakdown, samarium and boron keys in breakdown dict
- `src/simlab/engine/simulation.py` - 17-element coupled_derivatives, SimContext with samarium_speed/boron_ppm, initialize_at_power with samarium term, get_samarium_worth/set_samarium_speed methods

## Decisions Made
- Sm-149 modeled as stable isotope: no radioactive decay term in dSm/dt equation (removal only by neutron absorption). This is physically correct and the key difference from xenon.
- Normalization calibration: gamma_Pm_eff = sigma_Sm_eff = lambda_Pm ensures Pm_eq = Sm_eq = 1.0 at n=1.0, matching the xenon normalization pattern.
- samarium_speed defaults to 360x (vs xenon 60x) because samarium equilibrium timescale (~500hr) is much longer than xenon (~11hr).
- boron_worth_coeff = 0.0 placeholder means boron has zero effect on reactivity until Plan 02 sets the actual value. This avoids breaking changes.
- New parameters added with defaults (Sm_149=0.0, boron_ppm=0.0) so all existing call sites continue working unchanged.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- 17-element ODE vector is stable and all existing scenarios pass
- boron_worth_coeff placeholder ready for Plan 02 to set actual value (-1.0e-4 dk/k per ppm)
- SimContext.boron_ppm field ready for Plan 02 boron rate commands
- samarium_speed and boron_ppm wired through the full integration path (SimContext -> coupled_derivatives -> compute_reactivity)

## Self-Check: PASSED

All 6 source files exist. Both task commits (cfd5316, fe237ea) verified in git log. SUMMARY.md created.

---
*Phase: 09-reactor-physics-feature-toggle*
*Completed: 2026-02-22*
