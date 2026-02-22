---
phase: 04-operations
plan: 02
subsystem: automation
tags: [cli, terminal-integration, key-bindings, scenario-display, go-critical]

# Dependency graph
requires:
  - phase: 04-operations
    provides: "GoCriticalAutomaton, ScenarioDefinition, SCENARIOS list, SimMode/ObjectiveStatus enums"
  - phase: 03-terminal-interface
    provides: "Curses main loop, display framework, input handler, key legend"
provides:
  - "CLI --scenario N argument for launching predefined missions"
  - "G key binding for go-critical automation start/abort"
  - "Manual rod/SCRAM interlock that aborts active automation"
  - "Scenario objective display in header row 2"
  - "Mode-aware main loop integrating automation stepping and objective checking"
  - "Complete Phase 4 feature set: sandbox + automation + 3 scenarios"
affects: []

# Tech tracking
tech-stack:
  added: []
  patterns: ["CLI argument dispatch with mode enum", "Operator interlock pattern (manual input aborts automation)"]

key-files:
  created: []
  modified:
    - src/simlab/main.py
    - src/simlab/terminal/app.py
    - src/simlab/terminal/display.py
    - src/simlab/terminal/input_handler.py

key-decisions:
  - "G key mapped to go-critical toggle; rod/SCRAM keys auto-abort active automation (operator interlock)"
  - "mode_text string built in main_loop and passed to display -- display.py stays minimal"
  - "Scenario setup called before main loop starts, replacing default cold shutdown state"

patterns-established:
  - "Operator interlock: manual input on automated subsystem triggers abort before processing manual command"
  - "Mode-text delegation: main loop builds display strings, renderer just renders"

requirements-completed: [AUTO-01, AUTO-02, AUTO-03]

# Metrics
duration: 7min
completed: 2026-02-22
---

# Phase 4 Plan 2: Terminal Integration Summary

**CLI argument parsing, G key automation control, rod/SCRAM operator interlock, and scenario status display wired into existing terminal interface**

## Performance

- **Duration:** 7 min
- **Started:** 2026-02-21T23:53:00Z
- **Completed:** 2026-02-22T00:01:00Z
- **Tasks:** 2
- **Files modified:** 4

## Accomplishments
- CLI --scenario N argument dispatches to sandbox or scenario mode with validation
- Go-critical automation fully integrated: G key toggle, per-frame stepping, automatic abort on manual rod or SCRAM input
- Scenario objectives display in header row 2 with name, objective text, and status
- Mission success/failure logged to event log with one-shot flag to prevent spam
- All three CLI modes work: default sandbox, --scenario 1/2/3, and --test

## Task Commits

Each task was committed atomically:

1. **Task 1: Wire automation, scenarios, and CLI into main loop** - `e752bdd` (feat)
2. **Task 2: Verify complete Phase 4 functionality** - checkpoint approved by user

## Files Created/Modified
- `src/simlab/main.py` - Added --scenario N CLI argument parsing with validation and error messages
- `src/simlab/terminal/app.py` - Mode-aware main loop with GoCriticalAutomaton stepping, scenario setup/check, and mode_text generation
- `src/simlab/terminal/input_handler.py` - G key binding for automation toggle, rod/SCRAM interlock that aborts active automation
- `src/simlab/terminal/display.py` - mode_text parameter in header rendering for scenario status and auto indicator

## Decisions Made
- G key mapped to go-critical automation toggle; pressing while active aborts, pressing while idle starts
- Rod keys (W/S/E/D) and SCRAM (SPACE) automatically abort active automation before processing the manual command -- operator always has immediate override
- mode_text string is built entirely in main_loop (app.py) and passed as a plain string to display.py -- keeps the renderer free of business logic
- Scenario setup() called once before the main loop begins, allowing scenarios like EmergencyShutdown to start at 100% power

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- All four phases are complete. SimLab v1 is fully functional.
- The simulator offers sandbox mode for free exploration and three predefined scenario missions
- Future work (v2) could add boron chemistry, pressurizer modeling, scenario scoring, and save/load

## Self-Check: PASSED

- [x] src/simlab/main.py exists
- [x] src/simlab/terminal/app.py exists
- [x] src/simlab/terminal/display.py exists
- [x] src/simlab/terminal/input_handler.py exists
- [x] Commit e752bdd exists in git log

---
*Phase: 04-operations*
*Completed: 2026-02-22*
