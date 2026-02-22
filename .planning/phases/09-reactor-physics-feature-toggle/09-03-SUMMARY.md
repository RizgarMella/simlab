---
phase: 09-reactor-physics-feature-toggle
plan: 03
subsystem: physics
tags: [feature-toggle, simconfig, coefficient-zeroing, cli-flags, v1-mode, boron, samarium]

# Dependency graph
requires:
  - phase: 09-reactor-physics-feature-toggle
    plan: 02
    provides: "Boron auxiliary state, operator commands, SYSTEMS display, samarium physics"
provides:
  - "SimConfig dataclass with enable_boron and enable_samarium flags"
  - "CLI flags --v1, --no-boron, --no-samarium for feature toggle"
  - "Coefficient zeroing at init: zero runtime branching in ODE hot path"
  - "v1_mode() disables all v2 physics (boron + samarium) via coefficient zeroing"
affects: [10-plant-systems, future-features]

# Tech tracking
tech-stack:
  added: []
  patterns: ["Coefficient zeroing: disable physics features by setting production/absorption coefficients to 0.0 at init", "Feature toggle via dataclass (SimConfig) threaded from CLI through app to engine"]

key-files:
  created:
    - src/simlab/config.py
  modified:
    - src/simlab/engine/simulation.py
    - src/simlab/main.py
    - src/simlab/terminal/app.py
    - src/simlab/physics/samarium.py

key-decisions:
  - "Coefficient zeroing at init, not runtime branching -- disabled features vanish through equations naturally"
  - "SimConfig dataclass with classmethod factories (v1_mode, v2_mode) for clean API"
  - "Borate/dilute guard on boron_worth_coeff==0.0 is in command handler (keypress), not ODE hot path"
  - "samarium_equilibrium returns (0.0, 0.0) when coefficients are zeroed to prevent division by zero"

patterns-established:
  - "Feature toggle pattern: SimConfig threaded CLI -> app.py -> Simulator, coefficients zeroed at __init__"
  - "Guard pattern for disabled features: check coefficient value (0.0) not config flag in command handlers"

requirements-completed: [CONF-01, CONF-02, CONF-03]

# Metrics
duration: 12min
completed: 2026-02-22
---

# Phase 9 Plan 03: SimConfig Feature Toggle with CLI Flags and Coefficient Zeroing Summary

**SimConfig dataclass with --v1/--no-boron/--no-samarium CLI flags, coefficient zeroing at init for zero runtime branching in ODE hot path**

## Performance

- **Duration:** 12 min
- **Started:** 2026-02-22T19:09:32Z
- **Completed:** 2026-02-22T19:21:31Z
- **Tasks:** 2
- **Files modified:** 5

## Accomplishments
- Created SimConfig dataclass with enable_boron and enable_samarium flags, plus v1_mode()/v2_mode() factory classmethods
- Simulator.__init__ accepts SimConfig and zeroes physics coefficients (gamma_Pm_eff, sigma_Sm_eff, sm_worth_coefficient, boron_worth_coeff) at initialization -- zero runtime branching in coupled_derivatives() or compute_reactivity()
- CLI flags --v1, --no-boron, --no-samarium parsed in main() and threaded through app.py to Simulator
- All Phase 1 and Phase 2 test scenarios pass in both v2 (default) and v1 modes without regression
- v1 mode verified: Pm_149 and Sm_149 remain 0.0 throughout simulation, samarium worth = 0 pcm, boron worth = 0 pcm

## Task Commits

Each task was committed atomically:

1. **Task 1: Create SimConfig and implement coefficient zeroing** - `c593672` (feat)
2. **Task 2: Add CLI flags and thread config through app** - `c697cde` (feat)

## Files Created/Modified
- `src/simlab/config.py` - SimConfig dataclass with enable_boron, enable_samarium flags and v1_mode/v2_mode classmethods
- `src/simlab/engine/simulation.py` - Simulator.__init__ accepts SimConfig, applies coefficient zeroing at init, borate/dilute no-ops when boron disabled
- `src/simlab/main.py` - CLI flag parsing (--v1, --no-boron, --no-samarium), config threaded to run_tests and app.run
- `src/simlab/terminal/app.py` - run() and main_loop() accept SimConfig, pass to Simulator constructor
- `src/simlab/physics/samarium.py` - samarium_equilibrium returns (0.0, 0.0) when coefficients are zeroed (prevents division by zero)

## Decisions Made
- Coefficient zeroing at init rather than runtime branching: setting gamma_Pm_eff=0, sigma_Sm_eff=0, sm_worth_coefficient=0, boron_worth_coeff=0 causes all samarium/boron terms to vanish naturally through the equations. Zero `if` checks in the ODE integration loop.
- SimConfig uses a dataclass with classmethod factories for clean ergonomics: `SimConfig.v1_mode()` vs `SimConfig(enable_boron=False, enable_samarium=False)`.
- Borate/dilute guard checks `boron_worth_coeff == 0.0` (the zeroed coefficient) rather than `config.enable_boron`. This keeps the guard in the command handler (called on keypress only) rather than needing config reference in those methods.
- `run_tests()` accepts optional config parameter so `--test --v1` runs the full test suite with v1 physics for backward compatibility testing.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed samarium_equilibrium division by zero when coefficients zeroed**
- **Found during:** Task 2 (CLI flags and app threading)
- **Issue:** samarium_equilibrium() divides by sigma_Sm_eff which is 0.0 when samarium is disabled via coefficient zeroing, causing ZeroDivisionError in initialize_at_power()
- **Fix:** Added early return (0.0, 0.0) when gamma_Pm_eff or sigma_Sm_eff is 0.0
- **Files modified:** src/simlab/physics/samarium.py
- **Verification:** `python -m simlab --test --v1` passes all scenarios including initialize_at_power calls
- **Committed in:** c697cde (Task 2 commit)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Essential fix for coefficient zeroing to work correctly with equilibrium initialization. No scope creep.

## Issues Encountered
None beyond the auto-fixed deviation above.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Feature toggle system complete: --v1 for full v1 compatibility, --no-boron/--no-samarium for granular control
- All v2 physics (samarium, boron, xenon) fully integrated and toggleable
- Phase 09 (Reactor Physics and Feature Toggle) is complete
- Ready for Phase 10 (Plant Systems) or any future physics extensions

## Self-Check: PASSED

All 5 source files exist. Both task commits (c593672, c697cde) verified in git log. SUMMARY.md created.

---
*Phase: 09-reactor-physics-feature-toggle*
*Completed: 2026-02-22*
