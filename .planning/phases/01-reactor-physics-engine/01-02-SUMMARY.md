---
phase: 01-reactor-physics-engine
plan: 02
subsystem: physics
tags: [control-rods, reactivity, rod-worth, scram, temperature-feedback, doppler, mtc]

# Dependency graph
requires:
  - phase: 01-01
    provides: "ReactorParams dataclass with rod constants (rod_steps, total_worth, scram_time, alpha_fuel, alpha_mod)"
provides:
  - "ControlRodGroup class with position tracking, stepping, and SCRAM"
  - "Bell-shaped differential worth and S-curve integral worth functions"
  - "Gravity-driven SCRAM position model"
  - "compute_reactivity summing rod worth + Doppler + MTC feedback"
  - "reactivity_breakdown diagnostic dict"
  - "PCM unit conversion helper"
affects: [01-03, 01-04]

# Tech tracking
tech-stack:
  added: []
  patterns: [sin2-worth-curve, quadratic-scram-model, rate-limited-stepping, reactivity-summation]

key-files:
  created:
    - src/simlab/physics/control_rods.py
    - src/simlab/physics/reactivity.py
  modified: []

key-decisions:
  - "sin^2(pi*x) differential worth shape with analytical S-curve integral -- exact endpoints (0 and total_worth) with no numerical integration"
  - "Step rate enforced via time accumulator pattern rather than time-of-last-step, allowing fractional accumulation across multiple calls"
  - "Quadratic gravity model for SCRAM: (1 - t/scram_time)^2 gives fast initial drop with deceleration"

patterns-established:
  - "Pure functions for physics calculations (differential_worth, integral_worth, scram_rod_position) with stateful wrapper class"
  - "Self-test __main__ blocks with assertion verification in each physics module"
  - "Reactivity breakdown dict pattern for diagnostics and future UI display"

requirements-completed: [RODS-01, RODS-02, RODS-03, RODS-04, NEUT-03]

# Metrics
duration: 2min
completed: 2026-02-21
---

# Phase 1 Plan 02: Control Rods & Reactivity Summary

**Two-group control rod model with sin^2 worth curves, 72-step/min rate limiting, quadratic SCRAM, and reactivity summation combining rod worth with Doppler/MTC temperature feedback**

## Performance

- **Duration:** 2 min
- **Started:** 2026-02-21T19:37:43Z
- **Completed:** 2026-02-21T19:39:59Z
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments
- Control rod groups with bell-shaped differential worth peaking at midplane and S-curve integral worth exact at both endpoints (0 and total_worth)
- Discrete stepping at 72 steps/min with time-accumulator rate enforcement preventing faster-than-physical rod motion
- Gravity-driven SCRAM model dropping rods from any position to fully inserted in 2.5 seconds
- Reactivity summation combining rod1 + rod2 + Doppler + moderator temperature feedback with correct stabilizing (negative) feedback signs
- Diagnostic breakdown dict and pcm conversion helper ready for future UI panels

## Task Commits

Each task was committed atomically:

1. **Task 1: Implement control rod model with groups, worth curves, stepping, and SCRAM** - `88660c7` (feat)
2. **Task 2: Implement reactivity summation module** - `f6cc737` (feat)

## Files Created/Modified
- `src/simlab/physics/control_rods.py` - ControlRodGroup class, differential/integral worth functions, SCRAM model, self-test
- `src/simlab/physics/reactivity.py` - compute_reactivity, reactivity_breakdown, to_pcm helper, self-test

## Decisions Made
- sin^2(pi*x) shape for differential worth with analytical integral (x - sin(2*pi*x)/(2*pi)) -- gives exact endpoint values without numerical accumulation error
- Time-accumulator pattern for step rate enforcement: accumulates dt across calls, steps when threshold reached, subtracts interval -- handles variable-rate calling without drift
- Quadratic SCRAM model (1-t/T)^2 chosen over exponential decay for more physically realistic gravity-driven rod drop (fast start, deceleration near seat)

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Control rod groups ready for integration into coupled ODE system (Plan 03)
- compute_reactivity ready to be called from the point kinetics derivative function at each RK4 sub-step
- Reactivity breakdown available for the reactor display panel (Phase 3)
- Xenon reactivity term placeholder in place for Phase 2 integration

## Self-Check: PASSED

All 2 created files verified on disk. Both task commits (88660c7, f6cc737) verified in git log.

---
*Phase: 01-reactor-physics-engine*
*Completed: 2026-02-21*
