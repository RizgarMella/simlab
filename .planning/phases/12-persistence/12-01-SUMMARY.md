---
phase: 12-persistence
plan: 01
subsystem: engine
tags: [json, persistence, save-load, version-migration, serialization]

# Dependency graph
requires:
  - phase: 09-reactor-physics-feature-toggle
    provides: SimConfig, coefficient zeroing pattern
  - phase: 10-plant-systems-and-monitoring
    provides: Pressurizer auxiliary state, alarm system
provides:
  - save_state() extracting all 35 mutable Simulator fields to flat dict
  - save_to_file() writing timestamped JSON saves
  - load_from_file() with version migration from v1 saves
  - Simulator.restore_state() rebuilding complete reactor state from save dict
affects: [12-persistence]

# Tech tracking
tech-stack:
  added: []
  patterns: [explicit-state-extraction, restore-by-reconstruction, version-migration-with-setdefault]

key-files:
  created:
    - src/simlab/persistence.py
  modified:
    - src/simlab/engine/simulation.py

key-decisions:
  - "Flat dict format with 35 fields -- no nesting, simple to migrate and inspect"
  - "Re-init via self.__init__(config=config) before restoring state ensures coefficient zeroing is correctly applied on load"
  - "SimContext rebuilt at end of restore_state() to prevent stale references (Pitfall 2 prevention)"

patterns-established:
  - "Explicit state extraction: manually list every mutable field rather than generic serialization"
  - "Restore by reconstruction: re-init with config, then overwrite mutable state"
  - "Version migration chain: setdefault() for missing fields, save_version field for dispatch"

requirements-completed: [PERS-01, PERS-02, PERS-03]

# Metrics
duration: 2min
completed: 2026-02-23
---

# Phase 12 Plan 01: Core Persistence Summary

**JSON save/load with 35-field state extraction, version migration from v1 saves, and Simulator restore with coefficient zeroing**

## Performance

- **Duration:** 2 min
- **Started:** 2026-02-23T12:34:53Z
- **Completed:** 2026-02-23T12:37:20Z
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments
- Created persistence.py with save_state capturing all 35 mutable fields from Simulator, ReactorState, ControlRodGroups, auxiliary state, and SimConfig
- Implemented save_to_file with timestamped JSON output and load_from_file with automatic version migration
- Added restore_state method to Simulator that re-initializes with saved config (triggering coefficient zeroing), rebuilds rod groups with SCRAM state, restores all auxiliary state, and rebuilds SimContext
- Version migration handles v1 saves missing samarium, boron, pressurizer, and alarm fields

## Task Commits

Each task was committed atomically:

1. **Task 1: Create persistence.py with save_state, save_to_file, load_from_file, and migrate_save** - `9b0eac4` (feat)
2. **Task 2: Add restore_state method to Simulator** - `3c86b2f` (feat)

## Files Created/Modified
- `src/simlab/persistence.py` - Save/load/migrate functions for complete simulation state serialization
- `src/simlab/engine/simulation.py` - Added restore_state() method to Simulator class

## Decisions Made
- Flat dict format with 35 fields rather than nested sections -- simpler to migrate and inspect in JSON
- Re-init via self.__init__(config=config) before restoring state ensures coefficient zeroing pattern (CONF-03) is correctly applied on every load
- SimContext rebuilt at end of restore_state() to prevent stale rod/boron references (Pitfall 2 from research)
- _T_ave_prev recomputed from restored T_hot/T_cold rather than saved (it's derived state)
- accumulator reset to 0.0 on restore for clean simulation restart

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Persistence core is complete with save_state/load_from_file/restore_state
- Ready for Plan 02 to wire F5 save keybind and --load CLI flag into terminal app
- save_to_file returns filepath for UI feedback (event log message)

## Self-Check: PASSED

- FOUND: src/simlab/persistence.py
- FOUND: src/simlab/engine/simulation.py (restore_state method)
- FOUND: .planning/phases/12-persistence/12-01-SUMMARY.md
- FOUND: commit 9b0eac4 (Task 1)
- FOUND: commit 3c86b2f (Task 2)
- FOUND: all 4 public functions (save_state, save_to_file, load_from_file, migrate_save)
- FOUND: Simulator.restore_state method

---
*Phase: 12-persistence*
*Completed: 2026-02-23*
