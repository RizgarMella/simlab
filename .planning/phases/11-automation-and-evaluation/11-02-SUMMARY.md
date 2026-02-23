---
phase: 11-automation-and-evaluation
plan: 02
subsystem: scenarios
tags: [scoring, evaluation, metrics, observer-pattern, dataclass]

# Dependency graph
requires:
  - phase: 04-operations
    provides: scenario framework (ScenarioDefinition, check_objective, setup)
provides:
  - ScenarioScorer base class with update()/finalize() observer interface
  - ScoreReport with weighted total and 80-column format_lines()
  - ScoreEntry NamedTuple for per-category results
  - StartupScorer with time-to-critical, power control, stability categories
  - XenonScorer with power excursion, rod manipulation, stability categories
  - EmergencyScorer with SCRAM response, cooldown rate, fuel temp margin categories
  - create_scorer() method on ScenarioDefinition base class
affects: [11-03-terminal-integration, scoring-display, scenario-completion]

# Tech tracking
tech-stack:
  added: []
  patterns: [read-only observer scoring, linear interpolation score curves, per-scenario dataclass scorers]

key-files:
  created:
    - src/simlab/scenarios/scoring.py
  modified:
    - src/simlab/scenarios/base.py
    - src/simlab/scenarios/__init__.py
    - src/simlab/scenarios/startup_to_power.py
    - src/simlab/scenarios/xenon_transient.py
    - src/simlab/scenarios/emergency_shutdown.py

key-decisions:
  - "Scorers are dataclass subclasses of ScenarioScorer (regular class base for inheritance convenience)"
  - "_linear_score helper as module-level function in each scenario file for locality"
  - "XenonScorer tracks rod2 position changes as proxy for manipulation effort"
  - "EmergencyScorer tracks is_scrammed from rod1 for SCRAM detection"

patterns-established:
  - "Read-only observer scoring: scorers read sim.state but never write"
  - "Linear interpolation score curves: _linear_score(value, best, worst) clamped 0-100"
  - "Per-scenario scorer lifecycle: create_scorer() on setup, update() each frame, finalize() on completion"

requirements-completed: [EVAL-01, EVAL-02, EVAL-03]

# Metrics
duration: 9min
completed: 2026-02-23
---

# Phase 11 Plan 02: Scenario Scoring Summary

**Scoring framework with per-scenario scorers (3 categories each) using read-only observer pattern and sim_time-based linear interpolation**

## Performance

- **Duration:** 9 min
- **Started:** 2026-02-23T11:50:09Z
- **Completed:** 2026-02-23T11:59:14Z
- **Tasks:** 2
- **Files modified:** 6

## Accomplishments
- Created ScenarioScorer base class, ScoreReport dataclass, and ScoreEntry NamedTuple in new scoring.py module
- Implemented StartupScorer (time-to-critical, power control, stability), XenonScorer (power excursion, rod manipulation, stability), and EmergencyScorer (SCRAM response, cooldown rate, fuel temp margin)
- All scoring uses sim_time exclusively (warp-independent) and follows pure observer pattern (no state mutations)
- Integrated create_scorer() into ScenarioDefinition base class with per-scenario overrides

## Task Commits

Each task was committed atomically:

1. **Task 1: Create scoring framework and add create_scorer() to ScenarioDefinition** - `43ebc0a` (feat)
2. **Task 2: Implement per-scenario scorers for all three missions** - `d3614f0` (feat)

## Files Created/Modified
- `src/simlab/scenarios/scoring.py` - ScenarioScorer base class, ScoreReport dataclass with weighted total and format_lines(), ScoreEntry NamedTuple, self-test
- `src/simlab/scenarios/base.py` - Added create_scorer() method to ScenarioDefinition, imported ScenarioScorer
- `src/simlab/scenarios/__init__.py` - Exported ScenarioScorer, ScoreReport, ScoreEntry in __all__
- `src/simlab/scenarios/startup_to_power.py` - Added StartupScorer dataclass with 3 scoring categories and create_scorer() override
- `src/simlab/scenarios/xenon_transient.py` - Added XenonScorer dataclass with 3 scoring categories and create_scorer() override
- `src/simlab/scenarios/emergency_shutdown.py` - Added EmergencyScorer dataclass with 3 scoring categories and create_scorer() override

## Decisions Made
- Scorers are dataclass subclasses inheriting from ScenarioScorer (regular class base for inheritance convenience, consistent with ScenarioDefinition pattern)
- Each scorer's _linear_score helper is a module-level function in the same file for locality (not a shared utility, to keep each scorer self-contained)
- XenonScorer uses rod2 position change counting as a proxy for rod manipulation effort (comparing position each frame)
- EmergencyScorer detects SCRAM via rod1.is_scrammed (existing property) rather than tracking rod position
- Min power tracking in XenonScorer starts after 10s to avoid penalizing the intentional initial power reduction

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed self-test line count assertion**
- **Found during:** Task 1 (scoring framework)
- **Issue:** Self-test asserted 5 lines for format_lines() but actual count is 6 (header + 3 entries + total + separator)
- **Fix:** Changed assertion from 5 to 6
- **Files modified:** src/simlab/scenarios/scoring.py
- **Verification:** Self-test passes with correct count
- **Committed in:** 43ebc0a (Task 1 commit)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Trivial test correction. No scope creep.

## Issues Encountered
None

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Scoring framework complete and ready for terminal integration (Plan 03)
- create_scorer() on each scenario returns working scorer with update()/finalize() lifecycle
- ScoreReport.format_lines() produces 80-column-compatible output for event log display
- All physics verification tests pass (no regressions)

## Self-Check: PASSED

- All 7 files verified present on disk
- Commits 43ebc0a and a28c5ef verified in git log
- Scoring self-test passes
- Scenario base self-test passes (no regressions)
- All physics verification tests pass (simlab --test)

---
*Phase: 11-automation-and-evaluation*
*Completed: 2026-02-23*
