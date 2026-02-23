---
phase: 10-plant-systems-and-monitoring
plan: 03
subsystem: terminal-ui
tags: [display, pressurizer-gauges, alarm-panel, key-bindings, curses, observer-integration]

# Dependency graph
requires:
  - phase: 10-plant-systems-and-monitoring
    provides: "Pressurizer auxiliary state on Simulator, AlarmSystem with ReactorSnapshot"
provides:
  - "Pressurizer pressure/level bar gauges in SYSTEMS panel with heater/spray status"
  - "ALARMS annunciator panel with color-coded severity and up to 3 active alarms"
  - "H/J/K key bindings for heater toggle, spray toggle, alarm acknowledge"
  - "AlarmSystem frame-loop integration with ReactorSnapshot and event log transitions"
  - "Two-row key legend fitting 80 columns"
affects: [terminal-display, scenarios, operator-experience]

# Tech tracking
tech-stack:
  added: []
  patterns: [alarm-frame-integration, two-row-legend, pressurizer-bar-gauges]

key-files:
  created: []
  modified:
    - src/simlab/terminal/display.py
    - src/simlab/terminal/input_handler.py
    - src/simlab/terminal/app.py

key-decisions:
  - "SYSTEMS_H=9 rows (was STEAM_XENON_H=6) to accommodate pressurizer gauges"
  - "ALARMS_H=4 rows (header + 3 alarm slots with overflow indicator)"
  - "MIN_HEIGHT=32 (was 26) to fit pressurizer and alarm panels"
  - "Pressurizer bar gauges map to [min, max] range from ReactorParams"
  - "Alarm panel shows severity tag (WARN/ALARM) and status char (!/*)  "
  - "format_key_legend returns list[str] for two-row rendering"

patterns-established:
  - "Alarm frame integration: snapshot -> evaluate -> diff transitions -> event log"
  - "Pressurizer disabled guard: check przr_K_p_T == 0.0 before toggle"
  - "Legend returns list for multi-row key binding display"

requirements-completed: [ALRM-02, ALRM-04]

# Metrics
duration: 10min
completed: 2026-02-23
---

# Phase 10 Plan 03: Terminal UI Integration Summary

**Pressurizer gauges and alarm annunciator panel wired into terminal display with H/J/K operator controls and per-frame alarm evaluation loop**

## Performance

- **Duration:** 10 min
- **Started:** 2026-02-23T10:48:01Z
- **Completed:** 2026-02-23T10:58:29Z
- **Tasks:** 2
- **Files modified:** 3

## Accomplishments
- Expanded SYSTEMS panel to 9 rows with PRZR PRESS and PRZR LEVEL bar gauges showing heater/spray status indicators
- Added ALARMS annunciator panel (4 rows) with color-coded severity (yellow WARNING, red ALARM) and status indicators
- Wired AlarmSystem into app main loop: ReactorSnapshot constructed each frame, transitions posted to event log
- Added H/J/K key bindings for heater toggle, spray toggle, and alarm acknowledge with disabled-guard for v1 mode

## Task Commits

Each task was committed atomically:

1. **Task 1: Expand terminal display with pressurizer and alarms panels** - `67c0b55` (feat)
2. **Task 2: Add key bindings and wire alarm system into app main loop** - `3da8b1e` (feat)

## Files Created/Modified
- `src/simlab/terminal/display.py` - SYSTEMS_H=9, ALARMS_H=4, MIN_HEIGHT=32, _render_systems with pressurizer gauges, _render_alarms panel, render_frame with alarm_system param
- `src/simlab/terminal/input_handler.py` - H/J/K key mappings, toggle_heaters/toggle_spray/ack_alarms dispatch, two-row format_key_legend
- `src/simlab/terminal/app.py` - AlarmSystem creation, ReactorSnapshot frame evaluation, alarm transition event logging, alarm_system passed to handle_input and render_frame

## Decisions Made
- Renamed STEAM_XENON_H to SYSTEMS_H (9 rows) to accommodate pressurizer -- cleaner naming for expanded region
- MIN_HEIGHT increased from 26 to 32: row budget 3+4+5+4+9+4+2=31 leaves 1 row minimum for event log
- Pressurizer bar gauges use offset mapping (value-min)/(max-min) to show position within operating range
- Heater/spray status indicators placed at fixed column offset after bar value text
- _render_legend supports both legacy string and new list[str] return for backward compatibility
- Alarm panel shows "DISABLED" when alarm_system is None (feature toggle off) vs "ALL CLEAR" when no alarms active

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Terminal display fully integrated with all v2 features: pressurizer, alarms, boron, samarium
- All operator controls functional: H/J/K for pressurizer/alarms, existing W/S/E/D/R/F/A/Z/X/T/G/SPC/Q
- Feature toggle tested: v1 mode disables pressurizer controls and alarm system
- Ready for any future phases that extend terminal display or add new operator interactions

## Self-Check: PASSED

- All 3 modified files verified on disk
- Commit 67c0b55 (Task 1) verified in git log
- Commit 3da8b1e (Task 2) verified in git log
- All existing physics tests pass (python -m simlab --test)

---
*Phase: 10-plant-systems-and-monitoring*
*Completed: 2026-02-23*
