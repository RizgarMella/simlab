---
phase: 01-reactor-physics-engine
plan: 01
subsystem: engine
tags: [rk4, ode-integrator, point-kinetics, dataclass, reactor-state, delayed-neutrons]

# Dependency graph
requires: []
provides:
  - "RK4 ODE integrator (rk4_step, vadd, vscale, vzero)"
  - "ReactorState dataclass with 10-element vector serialization"
  - "ReactorParams dataclass with all PWR physical constants"
  - "Keepin 6-group delayed neutron constants"
  - "Project directory structure (engine/, physics/, models/)"
affects: [01-02, 01-03, 01-04]

# Tech tracking
tech-stack:
  added: [python-3.10, dataclasses]
  patterns: [flat-state-vector, rk4-integration, list-vector-math]

key-files:
  created:
    - src/simlab/__init__.py
    - src/simlab/constants.py
    - src/simlab/engine/__init__.py
    - src/simlab/engine/integrator.py
    - src/simlab/physics/__init__.py
    - src/simlab/models/__init__.py
    - src/simlab/models/parameters.py
    - src/simlab/models/reactor_state.py
  modified: []

key-decisions:
  - "Pure Python lists for vector math instead of numpy -- 10-element vectors make list comprehensions adequate"
  - "Lambda = 1e-4 s (simulator-friendly) to allow 5ms timestep with RK4 stability"
  - "Normalized neutron population (0=shutdown, 1=full power) to avoid large number scaling"

patterns-established:
  - "State vector layout: [n, C1..C6, T_fuel, T_hot, T_cold] -- 10 elements, sim_time excluded"
  - "to_vector/from_vector for ODE solver interface"
  - "cold_shutdown/steady_state class methods for scenario initialization"
  - "Units convention: dk/k for reactivity, degC for temperature, W for power"

requirements-completed: [ENGN-01, ENGN-02]

# Metrics
duration: 3min
completed: 2026-02-21
---

# Phase 1 Plan 01: Foundation Summary

**RK4 integrator with O(h^4) accuracy, ReactorState/ReactorParams dataclasses, and Keepin 6-group delayed neutron constants for PWR point kinetics**

## Performance

- **Duration:** 3 min
- **Started:** 2026-02-21T19:31:44Z
- **Completed:** 2026-02-21T19:35:01Z
- **Tasks:** 2
- **Files modified:** 8

## Accomplishments
- Project directory structure matching research document layout (engine/, physics/, models/)
- Keepin 6-group delayed neutron data (BETA_TOTAL=0.006502) with full documentation
- ReactorParams with all PWR physical constants (power, neutronics, thermal, SG, rods)
- ReactorState with cold_shutdown, steady_state, and vector round-trip serialization
- RK4 integrator achieving 4e-15 error on exponential decay test (well under 1e-12 threshold)

## Task Commits

Each task was committed atomically:

1. **Task 1: Create project skeleton with constants, parameters, and reactor state** - `a830c83` (feat)
2. **Task 2: Implement RK4 integrator with vector math helpers** - `4c79512` (feat)

## Files Created/Modified
- `src/simlab/__init__.py` - Package root with version
- `src/simlab/constants.py` - Keepin 6-group data, LAMBDA_GEN, timing constants
- `src/simlab/engine/__init__.py` - Engine package
- `src/simlab/engine/integrator.py` - RK4 solver with vadd, vscale, vzero helpers
- `src/simlab/physics/__init__.py` - Physics package
- `src/simlab/models/__init__.py` - Models package
- `src/simlab/models/parameters.py` - ReactorParams dataclass with all PWR constants
- `src/simlab/models/reactor_state.py` - ReactorState with to_vector/from_vector, cold_shutdown, steady_state

## Decisions Made
- Pure Python lists for all vector math (no numpy) -- state vector is only 10 elements, list comprehensions are clean and dependency-free
- Lambda = 1e-4 s chosen as simulator-friendly prompt neutron generation time, allowing dt=5ms with RK4 stability
- Neutron population normalized to rated power (n=1.0 at full power) to avoid large number scaling
- sg_heat_fraction field added to ReactorParams for programmatic SG control before Phase 3 throttle UI

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- All data structures ready for control rod module (Plan 02)
- RK4 integrator ready for coupled ODE system (Plan 03-04)
- Constants and parameters importable from any module in the project
- Steady-state initialization verified with physically reasonable temperatures (T_fuel=630, T_hot=307, T_cold=273 at full power)

## Self-Check: PASSED

All 8 created files verified on disk. Both task commits (a830c83, 4c79512) verified in git log.

---
*Phase: 01-reactor-physics-engine*
*Completed: 2026-02-21*
