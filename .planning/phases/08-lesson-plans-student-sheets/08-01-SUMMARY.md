---
phase: 08-lesson-plans-student-sheets
plan: 01
subsystem: documentation
tags: [lesson-plans, student-sheets, reactor-experiments, curriculum, startup-to-power]

# Dependency graph
requires:
  - phase: 05-theory-manual
    provides: "Physics derivations for theory background sections (point kinetics, reactivity feedback, subcritical multiplication)"
  - phase: 07-user-manual
    provides: "Controls reference and scenario walkthroughs cross-referenced from lesson materials"
provides:
  - "docs/lessons/README.md -- lesson plan index linking all 3 experiment pairs"
  - "docs/lessons/lesson-01-startup-to-power.md -- instructor lesson plan for Experiment 1"
  - "docs/lessons/student-01-startup-to-power.md -- student lab sheet for Experiment 1"
  - "Consistent document structure template for Experiments 2 and 3"
affects: [08-02-PLAN, 08-03-PLAN]

# Tech tracking
tech-stack:
  added: []
  patterns: [markdown-lesson-plans, instructor-student-document-pairs]

key-files:
  created:
    - docs/lessons/README.md
    - docs/lessons/lesson-01-startup-to-power.md
    - docs/lessons/student-01-startup-to-power.md
  modified: []

key-decisions:
  - "Lesson plan structure: 9 sections (overview, summary table, objectives, theory background, expected results, discussion prompts, common difficulties, assessment rubric, references)"
  - "Student sheet structure: 8 sections (experiment info, pre-lab questions, procedure, data tables, analysis questions, post-lab discussion)"
  - "Pre-lab Q3 includes S-curve integral worth formula hint so students can compute expected critical rod position"
  - "All numerical values sourced directly from parameters.py and startup_to_power.py for accuracy"

patterns-established:
  - "Lesson plan template: 9-section instructor guide with theory background referencing theory manual, expected results as benchmarks, and 3-level assessment rubric"
  - "Student sheet template: pre-lab -> procedure with numbered steps -> data tables with blank cells -> quantitative analysis -> reflective post-lab discussion"
  - "Data table design: columns match simulator display parameters exactly for easy recording"

requirements-completed: [LSSN-01, STUD-01]

# Metrics
duration: 4min
completed: 2026-02-22
---

# Phase 08 Plan 01: Lessons Index and Experiment 1 Summary

**Lesson plan index, instructor guide, and student lab sheet for Experiment 1 (Cold Startup to Full Power) with 5 learning objectives, 5 data collection tables, and all parameters sourced from simulator code**

## Performance

- **Duration:** 4 min
- **Started:** 2026-02-22T09:22:28Z
- **Completed:** 2026-02-22T09:26:20Z
- **Tasks:** 2
- **Files created:** 3

## Accomplishments

- Created docs/lessons/README.md as the master index for all 3 experiment pairs, with audience description, prerequisites, cross-manual navigation links, and table of contents linking 6 planned documents
- Created instructor lesson plan for Experiment 1 with 9 complete sections: learning objectives, theory background (subcritical multiplication, point kinetics, reactivity feedback, control rod worth), expected results at 5 operational stages, 6 discussion prompts with target answers, 4 common student difficulties with remediation strategies, and a 3-level assessment rubric
- Created student lab sheet for Experiment 1 with 5 pre-lab questions, a 10-step procedure, 5 data recording tables (initial conditions, approach to criticality, criticality point, power ascension, final steady state), 6 quantitative analysis questions referencing specific data tables, and 4 post-lab discussion prompts

## Task Commits

Each task was committed atomically:

1. **Task 1: Create lessons directory index and instructor lesson plan** - `9bf165e` (feat)
2. **Task 2: Create student lab sheet for Experiment 1** - `6aa5e3e` (feat)

**Plan metadata:** (pending)

## Files Created/Modified

- `docs/lessons/README.md` - Lesson plan index linking all 3 experiment pairs with cross-manual navigation
- `docs/lessons/lesson-01-startup-to-power.md` - Instructor lesson plan with objectives, theory, expected results, discussion prompts, difficulties, rubric
- `docs/lessons/student-01-startup-to-power.md` - Student lab sheet with pre-lab, procedure, 5 data tables, analysis, post-lab

## Decisions Made

- Lesson plan follows a 9-section template establishing a consistent pattern for Experiments 2 and 3
- Student sheet includes the S-curve integral worth formula as a hint in Pre-Lab Q3, enabling students to predict the critical rod position quantitatively
- Data Table 2 uses 5 rod position checkpoints (50, 100, 150, 180, 200 steps) to capture the nonlinear S-curve behavior
- Data Table 4 uses 5 power levels (1%, 10%, 25%, 40%, 50%) to capture temperature evolution during ascension
- All numerical parameters (core excess, rod worths, feedback coefficients, delayed neutron fraction, generation time, stability criteria) sourced directly from parameters.py and startup_to_power.py

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Experiment 1 lesson plan and student sheet complete and committed
- README index ready with placeholder links for Experiments 2 and 3
- Document structure templates established for 08-02-PLAN (Xenon Transient) and 08-03-PLAN (Emergency Shutdown)
- No blockers for subsequent plans

## Self-Check: PASSED

- FOUND: docs/lessons/README.md
- FOUND: docs/lessons/lesson-01-startup-to-power.md
- FOUND: docs/lessons/student-01-startup-to-power.md
- FOUND: commit 9bf165e (Task 1)
- FOUND: commit 6aa5e3e (Task 2)

---
*Phase: 08-lesson-plans-student-sheets*
*Completed: 2026-02-22*
