---
phase: 11-automation-and-evaluation
plan: 01
subsystem: automation
tags: [state-machine, dataclass, mutual-exclusion, reactor-control, automation]

# Dependency graph
requires:
  - phase: 04-operations
    provides: "GoCriticalAutomaton pattern (state machine, start/abort/step/is_active interface)"
  - phase: 10-plant-systems-and-monitoring
    provides: "Simulator with pressurizer, alarms, and feature toggle"
provides:
  - "PowerAscensionAutomaton state machine for automated power ramp-up"
  - "LoadFollowAutomaton state machine for automated load tracking"
  - "AutomationManager with mutual exclusion and unified abort"
  - "Package exports for all automation classes"
affects: [11-02, 11-03, 12-persistence, 13-documentation-update]

# Tech tracking
tech-stack:
  added: []
  patterns: ["AutomationManager mutual exclusion (abort-before-start)", "Proportional control with adaptive rod stepping", "Deadband control for load follow stability"]

key-files:
  created:
    - "src/simlab/automation/power_ascension.py"
    - "src/simlab/automation/load_follow.py"
    - "src/simlab/automation/manager.py"
  modified:
    - "src/simlab/automation/__init__.py"

key-decisions:
  - "Duck-typed interface (no base class) -- all three automatons share start/abort/step/is_active by convention"
  - "Load follow uses COMPLETE phase after 15s stability (not indefinite tracking)"
  - "Power ascension uses two-phase approach: RAMPING (coarse) then STABILIZING (fine control)"

patterns-established:
  - "AutomationManager abort-before-start: every start_*() calls abort() first for mutual exclusion"
  - "abort_if_active() for manual interlock: rod/scram keys should call this before processing"
  - "sim_dt = wall_dt * sim.time_warp for automation rod stepping (scales with time warp)"

requirements-completed: [AUTO-01, AUTO-02, AUTO-03, AUTO-04]

# Metrics
duration: 6min
completed: 2026-02-23
---

# Phase 11 Plan 01: AutomationManager and Automation Scripts Summary

**AutomationManager with mutual exclusion wrapping three automation state machines (go-critical, power ascension, load follow) using proportional control and adaptive rod stepping**

## Performance

- **Duration:** 6 min
- **Started:** 2026-02-23T11:50:05Z
- **Completed:** 2026-02-23T11:55:50Z
- **Tasks:** 2
- **Files modified:** 4

## Accomplishments
- PowerAscensionAutomaton ramps reactor to target power using rods and throttle with adaptive control (RAMPING -> STABILIZING -> COMPLETE)
- LoadFollowAutomaton tracks target power with proportional control, deadband, and stability detection (TRACKING -> COMPLETE)
- AutomationManager enforces mutual exclusion (only one script active) with unified abort mechanism
- All automation scripts follow duck-typed interface matching GoCriticalAutomaton: start(), abort(), step(), is_active

## Task Commits

Each task was committed atomically:

1. **Task 1: Create PowerAscensionAutomaton and LoadFollowAutomaton state machines** - `24a0f36` (feat)
2. **Task 2: Create AutomationManager with mutual exclusion and update package exports** - `77722ec` (feat)

## Files Created/Modified
- `src/simlab/automation/power_ascension.py` - PowerAscensionAutomaton state machine with IDLE/RAMPING/STABILIZING/COMPLETE/ABORTED phases
- `src/simlab/automation/load_follow.py` - LoadFollowAutomaton state machine with IDLE/TRACKING/COMPLETE/ABORTED phases
- `src/simlab/automation/manager.py` - AutomationManager with mutual exclusion, abort semantics, and unified step dispatch
- `src/simlab/automation/__init__.py` - Updated exports for all automation classes

## Decisions Made
- Used duck-typed interface (no base class/Protocol) -- all three automatons share start/abort/step/is_active by convention, matching existing GoCriticalAutomaton
- Load follow completes after 15s stability (not indefinite tracking) -- operator can re-initiate if needed
- Power ascension uses two-phase approach: RAMPING for coarse adjustment (rod1+rod2+throttle), STABILIZING for fine rod2-only control
- Load follow uses only rod2 (regulating rods) with a 0.5% control deadband to avoid hunting

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- All three automation scripts ready for terminal integration (Plan 11-03)
- Scoring framework (Plan 11-02) is independent and can proceed in parallel
- AutomationManager.abort_if_active() ready for manual interlock wiring in input_handler.py
- All existing tests pass with no regressions

## Self-Check: PASSED

- All 5 files verified present on disk
- Commit 24a0f36 (Task 1) verified in git log
- Commit 77722ec (Task 2) verified in git log
- All self-tests pass (power_ascension, load_follow, manager)
- Import check passes: `from simlab.automation import AutomationManager`
- Existing `python -m simlab --test` passes with no regressions

---
*Phase: 11-automation-and-evaluation*
*Completed: 2026-02-23*
