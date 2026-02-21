---
phase: 04-operations
plan: 01
subsystem: automation
tags: [state-machine, scenarios, reactor-operations, automation]

# Dependency graph
requires:
  - phase: 01-reactor-physics-engine
    provides: "Simulator, ReactorState, ControlRodGroup, reactivity_breakdown"
  - phase: 02-transient-physics-and-instruments
    provides: "Xenon/iodine equilibrium, initialize_at_power, detector instruments"
provides:
  - "GoCriticalAutomaton state machine for automated reactor startup"
  - "ScenarioDefinition base class with ObjectiveStatus and SimMode enums"
  - "StartupToPower scenario (cold shutdown to 50% power)"
  - "XenonTransient scenario (100% to 50% with xenon management)"
  - "EmergencyShutdown scenario (SCRAM and cooldown to T_ave < 200 C)"
  - "SCENARIOS list for indexed access to all predefined missions"
affects: [04-operations]

# Tech tracking
tech-stack:
  added: []
  patterns: ["Frame-by-frame state machine automaton", "ScenarioDefinition base class with setup/check_objective/get_status_text pattern"]

key-files:
  created:
    - src/simlab/automation/__init__.py
    - src/simlab/automation/go_critical.py
    - src/simlab/scenarios/__init__.py
    - src/simlab/scenarios/base.py
    - src/simlab/scenarios/startup_to_power.py
    - src/simlab/scenarios/xenon_transient.py
    - src/simlab/scenarios/emergency_shutdown.py
  modified: []

key-decisions:
  - "Automation rod stepping uses sim_dt (wall_dt * time_warp) so automated startup scales with time warp"
  - "ScenarioDefinition is a regular class (not dataclass) for inheritance convenience"
  - "All scenario timing uses sim.state.sim_time exclusively, never wall-clock time"

patterns-established:
  - "State machine automaton: per-frame step() with phase enum and explicit transitions"
  - "Scenario definition: setup() for initial conditions, check_objective() returning ObjectiveStatus"

requirements-completed: [AUTO-01, AUTO-02, AUTO-03]

# Metrics
duration: 5min
completed: 2026-02-21
---

# Phase 4 Plan 1: Go-Critical Automation and Scenario System Summary

**Go-critical state machine with adaptive rod withdrawal bursts plus three predefined mission scenarios (startup, xenon transient, emergency shutdown) using existing Simulator APIs**

## Performance

- **Duration:** 5 min
- **Started:** 2026-02-21T23:41:37Z
- **Completed:** 2026-02-21T23:46:33Z
- **Tasks:** 2
- **Files created:** 7

## Accomplishments
- GoCriticalAutomaton state machine that advances through IDLE->WITHDRAWING->PAUSE_MONITOR->CRITICAL with adaptive burst sizing (15/5/1 steps based on reactivity proximity)
- Three scenario definitions with correct initial conditions, objective checking, and status text generation
- Self-tests demonstrate automated startup reaching criticality in ~224 sim-seconds and all 3 scenarios initializing correctly

## Task Commits

Each task was committed atomically:

1. **Task 1: Create go-critical automation state machine** - `638ab91` (feat)
2. **Task 2: Create scenario system with three predefined missions** - `a214aa9` (feat)

## Files Created/Modified
- `src/simlab/automation/__init__.py` - Package exports for GoCriticalAutomaton and GoCriticalPhase
- `src/simlab/automation/go_critical.py` - Go-critical state machine with adaptive burst withdrawal and criticality detection
- `src/simlab/scenarios/__init__.py` - Package exports for all scenarios, ObjectiveStatus, SimMode, SCENARIOS list
- `src/simlab/scenarios/base.py` - ScenarioDefinition base class, ObjectiveStatus enum, SimMode enum
- `src/simlab/scenarios/startup_to_power.py` - Cold shutdown to 50% power scenario with 30s stability check
- `src/simlab/scenarios/xenon_transient.py` - 100% to 50% power with xenon management, 60s stability, failure limits
- `src/simlab/scenarios/emergency_shutdown.py` - SCRAM and cooldown to T_ave < 200 C with fuel safety limits

## Decisions Made
- Automation passes sim_dt (wall_dt * time_warp) to rod1.step_out() so automated rod withdrawal scales with time warp -- the automation operates in sim-time rather than wall-time like a human operator
- ScenarioDefinition uses regular class inheritance rather than dataclass for cleaner subclass constructors
- All scenario timing uses sim.state.sim_time exclusively (per research Pitfall 2)

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Automation rod stepping uses sim_dt instead of wall_dt**
- **Found during:** Task 1 (go-critical automation)
- **Issue:** Plan specified `sim.rod1.step_out(wall_dt)` but at time_warp > 1, wall_dt-based rod stepping is too slow for the automation -- rods advance at wall-time rate regardless of simulation speed
- **Fix:** Pass `wall_dt * sim.time_warp` (sim_dt) to step_out so automated rod movement scales with time warp, matching how physics runs in sim-time
- **Files modified:** src/simlab/automation/go_critical.py
- **Verification:** Self-test reaches CRITICAL phase in 224 sim-seconds at time_warp=10
- **Committed in:** 638ab91 (Task 1 commit)

---

**Total deviations:** 1 auto-fixed (1 bug fix)
**Impact on plan:** Essential fix for automation to work with time warp. No scope creep.

## Issues Encountered
None beyond the deviation documented above.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Both automation and scenario packages are complete and independently testable
- Ready for Plan 02: main loop integration (key bindings, mode selection, scenario status display)
- All APIs match what Plan 02 will need: automaton.step(), scenario.setup(), scenario.check_objective()

---
*Phase: 04-operations*
*Completed: 2026-02-21*
