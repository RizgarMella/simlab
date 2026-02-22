---
phase: 08-lesson-plans-student-sheets
plan: 02
subsystem: docs
tags: [markdown, xenon, lesson-plan, student-sheet, nuclear-physics]

# Dependency graph
requires:
  - phase: 05-theory-manual
    provides: Xenon-iodine theory chapter with Bateman equations and normalized formulation
  - phase: 07-user-manual
    provides: Xenon transient scenario walkthrough and controls reference
provides:
  - Instructor lesson plan for Experiment 2 (Xenon Transient and Power Recovery)
  - Student lab sheet for Experiment 2 with time-series data collection and rod compensation log
affects: [08-03-PLAN]

# Tech tracking
tech-stack:
  added: []
  patterns: [lesson-plan-structure, student-sheet-structure]

key-files:
  created:
    - docs/lessons/lesson-02-xenon-transient.md
    - docs/lessons/student-02-xenon-transient.md
  modified: []

key-decisions:
  - "All xenon parameters sourced directly from constants.py and parameters.py (half-lives, fission yields, equilibrium worth, xenon speed)"
  - "Student data tables designed for time-series xenon tracking with rod compensation log capturing operator actions during transient"
  - "Cross-references to theory manual xenon-iodine chapter and user manual controls reference"

patterns-established:
  - "Lesson plan structure: 9 sections (summary, objectives, theory, expected results, discussion, difficulties, rubric, navigation)"
  - "Student sheet structure: 8 sections (info, pre-lab, procedure, data tables, analysis, post-lab, navigation)"

requirements-completed: [LSSN-02, STUD-02]

# Metrics
duration: 4min
completed: 2026-02-22
---

# Phase 08 Plan 02: Xenon Transient Lesson Plan and Student Sheet Summary

**Instructor lesson plan and student lab sheet for Experiment 2 covering xenon-iodine transient dynamics, rod compensation technique, and time-series data collection during a 120x-accelerated xenon transient**

## Performance

- **Duration:** 4 min
- **Started:** 2026-02-22T09:22:27Z
- **Completed:** 2026-02-22T09:26:49Z
- **Tasks:** 2
- **Files created:** 2

## Accomplishments

- Instructor lesson plan with 6 learning objectives covering Xe-135/I-135 chain, transient mechanism, rod compensation, and failure modes
- Theory background section with all nuclear parameters verified against source code (I-135 t_half=6.57hr, Xe-135 t_half=9.14hr, gamma_I=0.0639, gamma_Xe=0.0023, xe_worth=-2500pcm, xenon_speed=120x)
- Student lab sheet with 6 pre-lab questions, 10-step procedure, 4 data tables (including 12-row time series and 15-row rod compensation log), 7 analysis questions, and 3 post-lab discussion prompts
- All scenario parameters verified against xenon_transient.py (45-55% band, 60s stability, >110%/<5% failure thresholds)

## Task Commits

Each task was committed atomically:

1. **Task 1: Create instructor lesson plan for Experiment 2** - `35c98f1` (feat)
2. **Task 2: Create student lab sheet for Experiment 2** - `f307d23` (feat)

## Files Created/Modified

- `docs/lessons/lesson-02-xenon-transient.md` - Instructor lesson plan with theory background, expected results, 6 discussion prompts, 5 common difficulties, and 3-level rubric
- `docs/lessons/student-02-xenon-transient.md` - Student lab sheet with pre-lab questions, 10-step procedure, 4 data tables for xenon transient data collection, 7 analysis questions, and 3 post-lab prompts

## Decisions Made

- All xenon parameters sourced directly from constants.py and parameters.py for accuracy (half-lives, fission yields, equilibrium worth, xenon speed)
- Student data tables designed for time-series xenon tracking: Data Table 2 captures xenon worth evolution at 60 sim-second intervals, Data Table 3 logs each individual rod adjustment during the transient
- Cross-references to theory manual xenon-iodine chapter (06-xenon-iodine.md) and user manual controls reference (02-controls.md)

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Experiment 2 lesson plan and student sheet complete
- Ready for Experiment 3 (Emergency Shutdown and Decay Heat) in plan 08-03
- Lessons directory structure established (docs/lessons/)

## Self-Check: PASSED

- [x] docs/lessons/lesson-02-xenon-transient.md exists
- [x] docs/lessons/student-02-xenon-transient.md exists
- [x] Commit 35c98f1 found (Task 1)
- [x] Commit f307d23 found (Task 2)

---
*Phase: 08-lesson-plans-student-sheets*
*Completed: 2026-02-22*
