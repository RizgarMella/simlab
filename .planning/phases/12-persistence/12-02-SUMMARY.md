---
phase: 12-persistence
plan: 02
subsystem: terminal
tags: [persistence, cli, keybind, save-load, curses, f5]

# Dependency graph
requires:
  - phase: 12-persistence
    provides: persistence.py (save_to_file, load_from_file), Simulator.restore_state
provides:
  - "--load FILE CLI flag for resuming saved simulations"
  - "F5 keybind for saving reactor state during operation"
  - "Save/load wiring in app.py main loop with event log feedback"
affects: []

# Tech tracking
tech-stack:
  added: []
  patterns: [callback-dispatch-for-keybinds, load-on-startup-with-error-handling]

key-files:
  created: []
  modified:
    - src/simlab/main.py
    - src/simlab/terminal/input_handler.py
    - src/simlab/terminal/app.py

key-decisions:
  - "--load passes config=None so save file config wins entirely over CLI flags"
  - "F5 uses callback pattern (save_callback) to keep input_handler decoupled from persistence module"
  - "Alarm system respects loaded config (sim.config.enable_alarms) rather than CLI config when loading"
  - "--load always forces sandbox mode and clears scenario"

patterns-established:
  - "Callback dispatch: input_handler receives function callbacks rather than importing action modules directly"
  - "Load-on-startup: restore state after Simulator() creation but before event log, with error handling for FileNotFoundError and JSONDecodeError"

requirements-completed: [PERS-01, PERS-02]

# Metrics
duration: 5min
completed: 2026-02-23
---

# Phase 12 Plan 02: CLI and Terminal Save/Load Wiring Summary

**F5 save keybind and --load CLI flag wiring persistence module into terminal interface with event log feedback and error handling**

## Performance

- **Duration:** 5 min
- **Started:** 2026-02-23T12:40:54Z
- **Completed:** 2026-02-23T12:46:04Z
- **Tasks:** 2
- **Files modified:** 3

## Accomplishments
- Added --load FILE CLI flag to main.py with error handling for missing argument and file not found, always launching sandbox mode
- Mapped F5 key to save_state action via curses.KEY_F5 with callback-based dispatch pattern keeping input_handler decoupled
- Wired save/load into app.py main loop: load_from_file on startup with restore_state, save_to_file on F5 with event log confirmation
- Alarm system correctly respects loaded save file config rather than CLI config when loading saved state
- Updated key legend to show [F5]SAVE within 80-column display limit

## Task Commits

Each task was committed atomically:

1. **Task 1: Add --load CLI flag to main.py and F5 keybind to input_handler.py** - `2ca4203` (feat)
2. **Task 2: Wire save/load into app.py main loop** - `fd26889` (feat)

## Files Created/Modified
- `src/simlab/main.py` - --load FILE CLI flag parsing with error handling, passes load_path to run()
- `src/simlab/terminal/input_handler.py` - F5 key mapped to save_state, save_callback parameter on handle_input, legend updated
- `src/simlab/terminal/app.py` - load_path parameter on run()/main_loop(), load-on-startup logic, _save_action closure, alarm system config from loaded save

## Decisions Made
- --load passes no config to run() so save file config wins entirely over CLI flags (per research Open Question 3)
- F5 uses callback pattern (save_callback closure) rather than importing persistence in input_handler -- keeps modules decoupled
- Alarm system override: when load_path is not None, alarm system creation uses sim.config.enable_alarms from the restored state
- --load always forces SimMode.SANDBOX and clears scenario (per research Open Question 2)

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Phase 12 (Persistence) is now complete: core persistence (Plan 01) + CLI/terminal wiring (Plan 02)
- Operators can press F5 to save, use --load to resume, with full round-trip verified
- Ready for Phase 13 or milestone completion

## Self-Check: PASSED

- FOUND: src/simlab/main.py
- FOUND: src/simlab/terminal/input_handler.py
- FOUND: src/simlab/terminal/app.py
- FOUND: .planning/phases/12-persistence/12-02-SUMMARY.md
- FOUND: commit 2ca4203 (Task 1)
- FOUND: commit fd26889 (Task 2)

---
*Phase: 12-persistence*
*Completed: 2026-02-23*
