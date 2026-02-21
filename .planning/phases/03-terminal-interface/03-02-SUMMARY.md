---
phase: 03-terminal-interface
plan: 02
subsystem: ui
tags: [curses, keyboard-input, main-loop, controls, event-log, terminal]

# Dependency graph
requires:
  - phase: 03-terminal-interface
    provides: "DisplayLayout, render_frame, EventLog, gauge primitives from Plan 01"
  - phase: 01-reactor-physics-engine
    provides: "Simulator with rod groups, scram, time warp, sg_heat_fraction"
provides:
  - "Keyboard input handler mapping W/S/E/D/R/F/T/SPACE/Q to simulator commands"
  - "Main curses loop at ~10 FPS with non-blocking input and physics stepping"
  - "Entry point dispatching to terminal app (default) or test harness (--test)"
  - "python -m simlab module execution via __main__.py"
affects: [03-03 startup scenarios]

# Tech tracking
tech-stack:
  added: []
  patterns: [single-threaded curses loop with timeout-based frame pacing, key-to-action dispatch via dict mapping]

key-files:
  created:
    - src/simlab/terminal/input_handler.py
    - src/simlab/terminal/app.py
    - src/simlab/__main__.py
  modified:
    - src/simlab/terminal/display.py
    - src/simlab/main.py

key-decisions:
  - "Key bindings: W/S rod1, E/D rod2, R/F throttle, T warp, SPACE scram, Q quit -- left-hand ergonomic layout"
  - "Throttle closed at startup (sg_heat_fraction=0.0) -- operator must manually open"
  - "Rod movement logged only on actual position change to avoid event log spam from key repeat"
  - "Test harness preserved as run_tests() function accessible via --test flag"
  - "Added __main__.py to enable python -m simlab module execution"

patterns-established:
  - "Key dispatch pattern: KEY_MAP dict maps ord(key) to (label, action_name) tuples"
  - "Caps-lock tolerance: both upper and lowercase letter keys handled"
  - "Frame loop: measure wall_dt, step physics, process input, handle resize, render"

requirements-completed: [CTRL-01, CTRL-02, CTRL-03, CTRL-04, CTRL-05, STEM-02]

# Metrics
duration: 5min
completed: 2026-02-21
---

# Phase 3 Plan 02: Keyboard Controls and Main Loop Summary

**Keyboard input handler dispatching rod/throttle/SCRAM/warp commands to Simulator, curses main loop at ~10 FPS, and entry point launching interactive terminal by default**

## Performance

- **Duration:** 5 min
- **Started:** 2026-02-21T23:01:23Z
- **Completed:** 2026-02-21T23:05:58Z
- **Tasks:** 2
- **Files modified:** 5

## Accomplishments
- Keyboard input handler mapping 9 base keys (17 with uppercase variants) to Simulator commands with event logging
- Main curses loop running at ~10 FPS via stdscr.timeout(100) with wall-clock delta measurement, physics stepping, input processing, and display rendering
- Entry point updated to launch terminal app by default, with --test flag preserving all Phase 1/2 test scenarios
- Display legend now shows actual key bindings instead of placeholder text

## Task Commits

Each task was committed atomically:

1. **Task 1: Create input handler with key mapping and event logging** - `553c0f6` (feat)
2. **Task 2: Create main app loop and update entry point** - `e311314` (feat)

## Files Created/Modified
- `src/simlab/terminal/input_handler.py` - Key mapping dict, handle_input dispatcher, format_key_legend (198 lines)
- `src/simlab/terminal/app.py` - Main curses loop with run() entry point, frame timing, resize handling (103 lines)
- `src/simlab/__main__.py` - Module execution support for python -m simlab
- `src/simlab/terminal/display.py` - _render_legend updated to use format_key_legend from input_handler
- `src/simlab/main.py` - Dispatches to terminal app (default) or run_tests() (--test flag)

## Decisions Made
- Key bindings use W/S/E/D/R/F/T/SPACE/Q layout for left-hand ergonomic operation
- Simulator starts at cold shutdown with throttle closed (sg_heat_fraction=0.0) so operator must manually open it
- Rod movement events are logged only when the position actually changes, avoiding event log spam from held keys
- Both upper and lowercase letter keys are accepted for caps-lock tolerance
- Created __main__.py for proper python -m simlab support (was missing from project)
- Test harness content preserved inline in main.py as run_tests() function rather than separate module

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Created __main__.py for module execution**
- **Found during:** Task 2 (entry point update)
- **Issue:** No __main__.py existed, so python -m simlab would fail
- **Fix:** Created src/simlab/__main__.py importing and calling main()
- **Files modified:** src/simlab/__main__.py
- **Verification:** python -m simlab --test runs successfully
- **Committed in:** e311314 (Task 2 commit)

---

**Total deviations:** 1 auto-fixed (1 blocking)
**Impact on plan:** Required for python -m simlab to work. No scope creep.

## Issues Encountered
None.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Terminal interface is fully interactive with live gauges, keyboard controls, and event log
- Plan 03 will add startup scenarios (hot startup, approach to criticality) as pre-configured initial conditions
- All 6 control requirements (CTRL-01 through CTRL-05, STEM-02) are implemented and wired to physics

## Self-Check: PASSED

- FOUND: src/simlab/terminal/input_handler.py
- FOUND: src/simlab/terminal/app.py
- FOUND: src/simlab/__main__.py
- FOUND: src/simlab/terminal/display.py (modified)
- FOUND: src/simlab/main.py (modified)
- FOUND: commit 553c0f6 (Task 1)
- FOUND: commit e311314 (Task 2)

---
*Phase: 03-terminal-interface*
*Completed: 2026-02-21*
