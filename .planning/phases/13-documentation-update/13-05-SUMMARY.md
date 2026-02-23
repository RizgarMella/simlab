---
phase: 13-documentation-update
plan: 05
subsystem: documentation
tags: [markdown, lab-curriculum, boron-dilution, pressurizer, alarms, v2-features, lesson-plan, student-sheet]

# Dependency graph
requires:
  - phase: 13-documentation-update
    plan: 01
    provides: "Updated theory manual chapters 3, 12, 14, 15 with v2 content"
  - phase: 13-documentation-update
    plan: 04
    provides: "User manual v2 with all key bindings documented"
provides:
  - "Experiment 4: Boron Dilution instructor lesson plan (9-section format)"
  - "Experiment 4: Student lab sheet with v2-exclusive controls"
  - "Updated lessons README with 4 experiments"
affects: [lab-curriculum-complete]

# Tech tracking
tech-stack:
  added: []
  patterns: ["paired-instructor-student experiment format", "v2-exclusive experiment requiring v2 mode"]

key-files:
  created:
    - "docs/lessons/lesson-04-boron-dilution.md"
    - "docs/lessons/student-04-boron-dilution.md"
  modified:
    - "docs/lessons/README.md"

key-decisions:
  - "Boron dilution chosen as the v2 experiment because it integrates boron, pressurizer, and alarms in a single realistic scenario"
  - "All numerical values sourced from code (boron_worth_coeff, dilute_rate, alarm setpoints) -- no fabricated values"
  - "Experiment 4 requires v2 mode and would not work in v1 mode (satisfies DOCS-04)"

patterns-established:
  - "v2-exclusive experiment pattern: explicitly states v2 requirement and lists all v2 controls used"

requirements-completed: [DOCS-04]

# Metrics
duration: 6min
completed: 2026-02-23
---

# Phase 13 Plan 05: Experiment 4 Boron Dilution Lab Curriculum Summary

**Complete v2 lab experiment with instructor plan (9 sections) and student sheet (6 sections, 12-step procedure, 4 data tables) requiring A/Z/X boron, H/J pressurizer, and K alarm controls -- all values sourced from code**

## Performance

- **Duration:** 6 min
- **Started:** 2026-02-23T16:49:30Z
- **Completed:** 2026-02-23T16:55:21Z
- **Tasks:** 2
- **Files created:** 2
- **Files modified:** 1

## Accomplishments

- Instructor lesson plan (lesson-04-boron-dilution.md) follows the exact 9-section format of existing lessons: overview, experiment summary, 6 learning objectives, theory background with 5 subsections, expected results with numerical benchmarks, 6 discussion prompts with target answers, 5 common difficulties, 5-criterion assessment rubric, and references
- Student lab sheet (student-04-boron-dilution.md) follows the exact format of existing student sheets: experiment info, 4 pre-lab questions, 12-step procedure, 4 data tables (26 blank cells for recording), 5 analysis questions, 4 post-lab discussion prompts
- All numerical values sourced directly from source code: boron_worth_coeff=-1.0e-4 dk/k/ppm (-10 pcm/ppm), dilute_rate=5 ppm/min, borate_rate=10 ppm/min, K_p_T=50 psi/degC, HIGH PRESS alarm=2350 psi (deadband 20 psi)
- Experiment requires v2-exclusive controls: A (borate), Z (dilute), X (stop), H (heaters), J (spray), K (acknowledge alarms) -- would NOT work in v1 mode
- Cross-references to theory manual chapters 3 (boron reactivity), 12 (reactivity balance), 14 (pressurizer model), 15 (alarm system) and user manual chapter 2 (controls)
- README updated: experiment count 3->4, Experiment 4 entry with both lesson and student links, theory manual cross-reference expanded with v2 topics, v2.0 footer added
- Navigation footers chain correctly: Experiment 3 -> Experiment 4 (final in series)

## Task Commits

Each task was committed atomically:

1. **Task 1: Write instructor lesson plan (lesson-04-boron-dilution.md)** - `22e5029` (docs)
2. **Task 2: Write student lab sheet (student-04) and update README** - `e5d55f8` (docs)

## Files Created/Modified

- `docs/lessons/lesson-04-boron-dilution.md` - Instructor lesson plan: 9 sections, 6 learning objectives, boron/pressurizer/alarm theory, 200 pcm dilution benchmark, 5-criterion rubric
- `docs/lessons/student-04-boron-dilution.md` - Student lab sheet: 4 pre-lab questions, 12-step procedure, 4 data tables, 5 analysis questions, 4 discussion prompts
- `docs/lessons/README.md` - Updated experiment count to 4, added Experiment 4 entry with both file links, expanded cross-references, v2.0 footer

## Decisions Made

- Boron dilution selected as the v2 experiment because it naturally integrates three v2-exclusive systems (boron, pressurizer, alarms) in a single realistic PWR operations scenario
- All numerical values sourced exclusively from simulator source code -- no fabricated or estimated values
- Assessment rubric weights emphasize boron management (25%) as the primary skill, with power (20%), pressure (20%), conceptual understanding (20%), and alarm response (15%)

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Lab curriculum is complete with 4 experiments (3 v1-compatible + 1 v2-exclusive)
- All four documentation suites (theory, developer, user, lab curriculum) are updated for v2.0
- Phase 13 (Documentation Update) is complete -- all 5 plans executed

## Self-Check: PASSED

All 3 files verified present:
- FOUND: docs/lessons/lesson-04-boron-dilution.md
- FOUND: docs/lessons/student-04-boron-dilution.md
- FOUND: docs/lessons/README.md (modified)

Both task commits verified in git log:
- FOUND: 22e5029 (Task 1)
- FOUND: e5d55f8 (Task 2)

---
*Phase: 13-documentation-update*
*Completed: 2026-02-23*
