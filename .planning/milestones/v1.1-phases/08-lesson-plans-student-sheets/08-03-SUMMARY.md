---
phase: 08-lesson-plans-student-sheets
plan: 03
subsystem: documentation
tags: [lesson-plan, student-sheet, emergency-shutdown, decay-heat, scram, nuclear-safety]

# Dependency graph
requires:
  - phase: 05-theory-manual
    provides: "Decay heat model (07-decay-heat.md) and control rod worth curves (08-control-rods.md)"
  - phase: 07-user-manual
    provides: "Emergency shutdown walkthrough (07-emergency-shutdown.md) and controls reference (02-controls.md)"
provides:
  - "Instructor lesson plan for Experiment 3: Emergency Shutdown and Decay Heat"
  - "Student lab sheet for Experiment 3 with 5 data tables capturing SCRAM and cooldown dynamics"
affects: []

# Tech tracking
tech-stack:
  added: []
  patterns: ["lesson plan structure with 9 sections", "student sheet with pre-lab/procedure/data tables/analysis/post-lab"]

key-files:
  created:
    - docs/lessons/lesson-03-emergency-shutdown.md
    - docs/lessons/student-03-emergency-shutdown.md
  modified: []

key-decisions:
  - "Decay heat parameters sourced directly from constants.py DECAY_HEAT_GROUPS (3 groups: alpha=[0.0025, 0.023, 0.044], lambda=[0.035, 3.85e-4, 1.93e-5])"
  - "SCRAM parameters sourced from parameters.py (scram_time=2.5s, rod1_total_worth=0.08, rod2_total_worth=0.01)"
  - "Fukushima Daiichi accident used as real-world nuclear safety discussion anchor"
  - "5 data tables designed to capture full SCRAM event and cooldown curve for quantitative analysis"

patterns-established:
  - "Final lesson plan in series: navigation footer says 'This is the final instructor lesson plan in the series' instead of linking to next"

requirements-completed: [LSSN-03, STUD-03]

# Metrics
duration: 4min
completed: 2026-02-22
---

# Phase 08 Plan 03: Emergency Shutdown Lesson Plan and Student Sheet Summary

**Instructor lesson plan and student lab sheet for Experiment 3 covering SCRAM mechanics, decay heat persistence (3-group model from ANS-5.1), and post-shutdown cooldown dynamics with real-world safety connections**

## Performance

- **Duration:** 4 min
- **Started:** 2026-02-22T09:22:43Z
- **Completed:** 2026-02-22T09:26:45Z
- **Tasks:** 2
- **Files created:** 2

## Accomplishments

- Instructor lesson plan with complete theory background on SCRAM mechanics (quadratic gravity model, 9000 pcm combined rod worth), prompt drop physics, and 3-group decay heat model with all parameters matching source code
- Student lab sheet with 5 pre-lab questions, 10-step procedure, 5 data tables (initial conditions, rod drop, power drop, cooldown time series, final conditions), 6 analysis questions, and 4 post-lab discussion prompts
- Real-world nuclear safety connections throughout (Fukushima Daiichi, ECCS design, passive safety features, gravity-driven SCRAM as fail-safe)
- All numerical values verified against simulator source code (constants.py, parameters.py, emergency_shutdown.py)

## Task Commits

Each task was committed atomically:

1. **Task 1: Create instructor lesson plan for Experiment 3** - `21a350d` (feat)
2. **Task 2: Create student lab sheet for Experiment 3** - `f307d23` (feat)

## Files Created/Modified

- `docs/lessons/lesson-03-emergency-shutdown.md` - Instructor lesson plan with 9 sections: summary table, learning objectives, theory background (SCRAM + decay heat), expected results timeline, 6 discussion prompts, 4 common difficulties, assessment rubric, navigation
- `docs/lessons/student-03-emergency-shutdown.md` - Student lab sheet with 8 sections: experiment info, 5 pre-lab questions, 10-step procedure, 5 data tables, 6 analysis questions, 4 post-lab discussion prompts, navigation

## Decisions Made

- Decay heat parameters sourced directly from `constants.py` `DECAY_HEAT_GROUPS` for accuracy (alpha=[0.0025, 0.023, 0.044], lambda=[0.035, 3.85e-4, 1.93e-5])
- SCRAM parameters sourced from `parameters.py` `ReactorParams` (scram_time=2.5s, rod1_total_worth=0.08, rod2_total_worth=0.01)
- Fukushima Daiichi accident (2011) used as primary real-world safety discussion anchor -- directly relevant to decay heat and loss-of-cooling scenarios
- Student data tables designed to capture the complete cooldown curve (T_ave vs time at 120s intervals) enabling quantitative multi-exponential analysis

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing Critical] Added controls cross-reference to student sheet**
- **Found during:** Task 2 (student lab sheet verification)
- **Issue:** Plan key_links required student sheet to reference `docs/user/02-controls.md`, matching pattern from student-01
- **Fix:** Added `Controls Reference` row linking to `../user/02-controls.md` in the Experiment Information table
- **Files modified:** `docs/lessons/student-03-emergency-shutdown.md`
- **Verification:** Cross-reference link present and matches pattern from existing student sheets
- **Committed in:** `f307d23` (Task 2 commit)

---

**Total deviations:** 1 auto-fixed (1 missing critical)
**Impact on plan:** Cross-reference link added for consistency with existing student sheets. No scope creep.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- All 3 lesson plans and 3 student lab sheets for the documentation suite are now complete
- Phase 08 (Lesson Plans & Student Sheets) is complete with this final plan
- No blockers or concerns

## Self-Check: PASSED

- docs/lessons/lesson-03-emergency-shutdown.md: FOUND
- docs/lessons/student-03-emergency-shutdown.md: FOUND
- 08-03-SUMMARY.md: FOUND
- Commit 21a350d: FOUND
- Commit f307d23: FOUND

---
*Phase: 08-lesson-plans-student-sheets*
*Completed: 2026-02-22*
