---
phase: 10-plant-systems-and-monitoring
plan: 01
subsystem: physics
tags: [pressurizer, auxiliary-state, feature-toggle, first-order-dynamics]

# Dependency graph
requires:
  - phase: 09-reactor-physics-feature-toggle
    provides: "SimConfig feature toggle pattern, coefficient zeroing, auxiliary state pattern (boron)"
provides:
  - "pressurizer_update() pure function with first-order pressure/level dynamics"
  - "Pressurizer auxiliary state on Simulator (przr_pressure, przr_level, heater_on, spray_on)"
  - "toggle_heaters() and toggle_spray() operator control methods"
  - "enable_pressurizer and enable_alarms flags on SimConfig"
  - "--no-pressurizer and --no-alarms CLI flags"
affects: [10-02, 10-03, terminal-display, alarm-system]

# Tech tracking
tech-stack:
  added: []
  patterns: [pressurizer-auxiliary-state, coefficient-zeroing-extended]

key-files:
  created:
    - src/simlab/physics/pressurizer.py
  modified:
    - src/simlab/models/parameters.py
    - src/simlab/engine/simulation.py
    - src/simlab/config.py
    - src/simlab/main.py

key-decisions:
  - "Pressurizer is auxiliary state outside RK4, same pattern as boron"
  - "Pressure uses PSI units (operator-familiar for PWR training)"
  - "Relaxation term with tau=30s prevents pressure runaway without steam tables"
  - "Level is direct function of T_ave (no time dynamics needed)"
  - "enable_alarms flag added proactively in SimConfig for Plan 02"

patterns-established:
  - "Pressurizer coefficient zeroing: przr_K_p_T, heater_rate, spray_rate set to 0.0 when disabled"
  - "Toggle methods return new boolean state for UI feedback"

requirements-completed: [PLNT-01, PLNT-02, PLNT-03, PLNT-04]

# Metrics
duration: 6min
completed: 2026-02-23
---

# Phase 10 Plan 01: Pressurizer Physics Summary

**First-order pressurizer pressure/level dynamics with heater/spray operator toggles, integrated as auxiliary state on Simulator with coefficient-zeroing feature toggle**

## Performance

- **Duration:** 6 min
- **Started:** 2026-02-23T10:36:14Z
- **Completed:** 2026-02-23T10:42:06Z
- **Tasks:** 2
- **Files modified:** 5

## Accomplishments
- Created pressurizer_update() pure function with temperature coupling, heater/spray rates, and relaxation term
- Integrated pressurizer as auxiliary state on Simulator with step() updates and initialize_at_power() equilibrium
- Extended SimConfig with enable_pressurizer and enable_alarms flags; v1_mode() disables all 4 v2 features
- Added --no-pressurizer and --no-alarms CLI flags; all existing physics tests pass

## Task Commits

Each task was committed atomically:

1. **Task 1: Create pressurizer physics module and add parameters** - `043f0ea` (feat)
2. **Task 2: Integrate pressurizer into Simulator and extend feature toggle** - `e60125d` (feat)

## Files Created/Modified
- `src/simlab/physics/pressurizer.py` - First-order pressure/level update function (pure, no Simulator import)
- `src/simlab/models/parameters.py` - 13 przr_* parameters added to ReactorParams (pressure, level, rates, limits)
- `src/simlab/engine/simulation.py` - Pressurizer auxiliary state, step() integration, toggle methods, init at power
- `src/simlab/config.py` - enable_pressurizer and enable_alarms flags on SimConfig, v1_mode() updated
- `src/simlab/main.py` - --no-pressurizer and --no-alarms CLI flags, updated docstring

## Decisions Made
- Used PSI for pressure units (operator-familiar for US PWR training, consistent with display convention)
- Relaxation time constant tau=30s provides visible self-regulation without steam table complexity
- Level computed as direct function of T_ave (instantaneous thermal expansion, no time dynamics)
- Added enable_alarms flag proactively to SimConfig since it is needed in Plan 02 and shares the same v1_mode() disable pattern
- T_ave_prev tracked on Simulator instance for pressure temperature-coupling derivative

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Pressurizer physics complete and integrated, ready for terminal display (Plan 02/03)
- Toggle methods ready for key binding in input_handler.py (Plan 02/03)
- enable_alarms flag pre-wired for alarm system implementation (Plan 02)
- All existing physics scenarios pass without regression

## Self-Check: PASSED

- All 5 created/modified files verified on disk
- Commit 043f0ea (Task 1) verified in git log
- Commit e60125d (Task 2) verified in git log
- All existing physics tests pass (python -m simlab --test)

---
*Phase: 10-plant-systems-and-monitoring*
*Completed: 2026-02-23*
