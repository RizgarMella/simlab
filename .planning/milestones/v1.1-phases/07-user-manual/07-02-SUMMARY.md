---
phase: 07-user-manual
plan: 02
subsystem: documentation
tags: [markdown, user-manual, walkthroughs, troubleshooting, reactor-scenarios]

# Dependency graph
requires:
  - phase: 07-user-manual plan 01
    provides: Installation, controls, display, and modes chapters (cross-referenced)
provides:
  - Scenario 1 (Startup to Power) step-by-step walkthrough
  - Scenario 2 (Xenon Transient) step-by-step walkthrough with xenon physics background
  - Scenario 3 (Emergency Shutdown) step-by-step walkthrough with decay heat explanation
  - Troubleshooting section with 17 problem/solution entries across 4 categories
affects: []

# Tech tracking
tech-stack:
  added: []
  patterns: [mission-briefing-table, numbered-procedure-walkthroughs, problem-cause-solution-format]

key-files:
  created:
    - docs/user/05-startup-to-power.md
    - docs/user/06-xenon-transient.md
    - docs/user/07-emergency-shutdown.md
    - docs/user/08-troubleshooting.md
  modified: []

key-decisions:
  - "All numerical values sourced directly from scenario source code (45-55% band, 30s/60s timers, 110%/5% failure, 1200 C fuel limit, 300s SCRAM limit, T_ave < 200 C)"
  - "Troubleshooting organized into 4 categories: terminal (4), installation (3), simulation (7), scenario (3)"
  - "Xenon Transient chapter includes physics background section explaining iodine-xenon dynamics"
  - "Emergency Shutdown chapter includes decay heat persistence table with three time constant groups"

patterns-established:
  - "Mission briefing table at top of each scenario walkthrough"
  - "What You Will Learn section before procedures"
  - "Tips and Common Failure Modes sections after procedures"

requirements-completed: [USER-06, USER-07, USER-08, USER-10]

# Metrics
duration: 4min
completed: 2026-02-22
---

# Phase 7 Plan 2: Scenario Walkthroughs and Troubleshooting Summary

**Three scenario walkthroughs (Startup to Power, Xenon Transient, Emergency Shutdown) with 10/10/8-step procedures plus 17-entry troubleshooting guide**

## Performance

- **Duration:** 4 min
- **Started:** 2026-02-22T08:41:13Z
- **Completed:** 2026-02-22T08:45:28Z
- **Tasks:** 2
- **Files created:** 4

## Accomplishments

- Complete step-by-step walkthrough for Scenario 1 (cold shutdown to 50% power) with both manual and automated approaches
- Complete step-by-step walkthrough for Scenario 2 (xenon transient management during power reduction) with physics background
- Complete step-by-step walkthrough for Scenario 3 (SCRAM and cooldown to safe temperature) with decay heat explanation
- Comprehensive troubleshooting section covering 17 common issues across terminal, installation, simulation, and scenario categories

## Task Commits

Each task was committed atomically:

1. **Task 1: Write Scenario 1 and Scenario 2 walkthroughs** - `4bb166b` (feat)
2. **Task 2: Write Scenario 3 walkthrough and troubleshooting** - `7cec12a` (feat)

## Files Created/Modified

- `docs/user/05-startup-to-power.md` - Scenario 1: Startup to Power walkthrough (10-step procedure, mission briefing, tips, expected gauge readings)
- `docs/user/06-xenon-transient.md` - Scenario 2: Xenon Transient walkthrough (10-step procedure, xenon physics background, common failure modes)
- `docs/user/07-emergency-shutdown.md` - Scenario 3: Emergency Shutdown walkthrough (8-step procedure, SCRAM behavior, decay heat table)
- `docs/user/08-troubleshooting.md` - Troubleshooting guide (17 entries: 4 terminal, 3 installation, 7 simulation, 3 scenario)

## Decisions Made

- All numerical values (power bands, stability timers, failure thresholds, temperatures) sourced directly from scenario Python source files for accuracy
- Xenon Transient chapter includes a dedicated background section explaining iodine-xenon dynamics because understanding the physics is essential to completing the scenario
- Emergency Shutdown includes a decay heat table with three time constant groups (fast/medium/slow) to explain why T_ave stays elevated
- Troubleshooting organized with horizontal rule separators between entries for readability

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- All 4 walkthrough and troubleshooting chapters complete with navigation links
- Cross-references to controls (02-controls.md) and installation (01-installation.md) chapters are in place
- Ready for Plan 07-01 to create the foundational chapters that these walkthroughs link to

## Self-Check: PASSED

All 4 created files verified on disk. Both task commits (4bb166b, 7cec12a) verified in git log.

---
*Phase: 07-user-manual*
*Completed: 2026-02-22*
