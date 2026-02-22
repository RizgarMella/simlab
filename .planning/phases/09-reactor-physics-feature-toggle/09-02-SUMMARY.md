---
phase: 09-reactor-physics-feature-toggle
plan: 02
subsystem: physics
tags: [boron, reactivity-control, ppm, boration, dilution, terminal-display]

# Dependency graph
requires:
  - phase: 09-reactor-physics-feature-toggle
    plan: 01
    provides: "17-element ODE vector, boron_worth_coeff placeholder, SimContext.boron_ppm, samarium physics"
provides:
  - "Boron auxiliary state (boron_ppm, boron_rate) on Simulator with pre-RK4 integration"
  - "Operator commands: borate(), dilute(), stop_boron(), get_boron_worth()"
  - "Boron reactivity (-10 pcm/ppm) wired through all reactivity calculations"
  - "A/Z/X key bindings for boron control in terminal interface"
  - "SYSTEMS display region with boron PPM+worth and samarium worth rows"
affects: [09-03-feature-toggle, 10-plant-systems]

# Tech tracking
tech-stack:
  added: []
  patterns: ["Auxiliary state updated pre-RK4 inside accumulator loop (not ODE-coupled)", "Boron rate model: constant ppm/s with asymmetric borate/dilute rates"]

key-files:
  created: []
  modified:
    - src/simlab/models/parameters.py
    - src/simlab/engine/simulation.py
    - src/simlab/physics/reactivity.py
    - src/simlab/terminal/input_handler.py
    - src/simlab/terminal/display.py

key-decisions:
  - "Boron is auxiliary state (pre-RK4), not ODE-coupled -- simpler, matches real-world timescale separation"
  - "Asymmetric rates: boration 10 ppm/min, dilution 5 ppm/min (safety design, dilution always slower)"
  - "boron_worth_coeff = -1.0e-4 dk/k per ppm (-10 pcm/ppm), industry-standard PWR value"
  - "SYSTEMS display region expanded from 4 to 6 rows, MIN_HEIGHT increased from 24 to 26"

patterns-established:
  - "Auxiliary state pattern: update inside accumulator loop before SCRAM/RK4, sync to SimContext"
  - "Boron operator commands follow same dispatch pattern as rod/throttle keys"

requirements-completed: [PHYS-01, PHYS-02, PHYS-03]

# Metrics
duration: 7min
completed: 2026-02-22
---

# Phase 9 Plan 02: Boron Concentration Control and Terminal Display Summary

**Boron auxiliary state with A/Z/X operator commands (-10 pcm/ppm), asymmetric borate/dilute rates, and 6-row SYSTEMS display showing boron PPM+worth and samarium worth**

## Performance

- **Duration:** 7 min
- **Started:** 2026-02-22T19:00:03Z
- **Completed:** 2026-02-22T19:06:58Z
- **Tasks:** 2
- **Files modified:** 5

## Accomplishments
- Configured boron parameters on ReactorParams: worth coefficient (-10 pcm/ppm), asymmetric rates (10/5 ppm/min), 800 ppm initial, 2000 ppm max
- Added boron_ppm auxiliary state updated pre-RK4 with clamping, plus borate/dilute/stop_boron/get_boron_worth operator methods
- Wired real boron_ppm through all reactivity paths: _compute_substeps, get_reactivity_breakdown, initialize_at_power (rod positioning accounts for -8000 pcm boron)
- Added A/Z/X key bindings with event log messages and updated key legend
- Expanded SYSTEMS display region to show boron PPM + worth (WARNING color when active) and samarium worth
- All Phase 1 and Phase 2 test scenarios pass without regression
- Reactivity self-tests verify boron at 800 ppm = -8000 pcm

## Task Commits

Each task was committed atomically:

1. **Task 1: Add boron parameters, auxiliary state, and operator commands** - `27675a9` (feat)
2. **Task 2: Add boron key bindings and update terminal display** - `9aedf60` (feat)

## Files Created/Modified
- `src/simlab/models/parameters.py` - Boron parameters: worth_coeff, borate_rate, dilute_rate, max_ppm, initial_ppm
- `src/simlab/engine/simulation.py` - Boron auxiliary state, pre-RK4 update, operator commands, initialize_at_power with boron
- `src/simlab/physics/reactivity.py` - Self-test cases for boron at 800 ppm and combined samarium+boron
- `src/simlab/terminal/input_handler.py` - A/Z/X key bindings, boron handler dispatch, updated legend
- `src/simlab/terminal/display.py` - 6-row SYSTEMS region with boron PPM+worth and samarium worth rows

## Decisions Made
- Boron as auxiliary state (not ODE-coupled): simpler implementation, correct for the timescale separation between boron changes (minutes) and neutronics (milliseconds). Updated pre-RK4 inside the accumulator loop.
- Asymmetric boration/dilution rates (10 vs 5 ppm/min): mirrors real PWR safety design where adding negative reactivity (boration) is always faster than adding positive reactivity (dilution).
- Section header renamed from "STEAM / XENON / DECAY HEAT" to "SYSTEMS" to accommodate all parameters concisely.
- MIN_HEIGHT increased from 24 to 26 to accommodate 2 additional display rows.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Boron reactivity fully integrated into physics and display
- All operator commands (rods, throttle, boron) complete for Plan 03 feature toggle
- Feature toggle (Plan 03) can now zero coefficients to disable individual physics features at init time
- SYSTEMS display region has room for future expansion if needed

## Self-Check: PASSED

All 5 modified source files exist. Both task commits (27675a9, 9aedf60) verified in git log. SUMMARY.md created.

---
*Phase: 09-reactor-physics-feature-toggle*
*Completed: 2026-02-22*
