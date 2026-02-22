# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-02-22)

**Core value:** The reactor physics must feel real -- operators experience the challenge of going critical, managing xenon, and balancing heat production with heat removal through a retro terminal interface.
**Current focus:** Phase 9 -- Reactor Physics and Feature Toggle

## Current Position

Milestone: v2.0 Advanced Reactor Systems
Phase: 9 of 13 (Reactor Physics and Feature Toggle)
Plan: 1 of 3 in current phase
Status: Executing
Last activity: 2026-02-22 -- Completed 09-01-PLAN.md

Progress: [████████████████░░░░░░░░] 68% (23/? plans -- v2.0 plans TBD)

## Performance Metrics

**Overall Velocity:**
- Total plans completed: 23 (v1.0: 11, v1.1: 11, v2.0: 1)
- Average duration: ~5min per plan
- Total milestones shipped: 2

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 1 - Reactor Physics Engine | 4 | 27min | 7min |
| 2 - Transient Physics & Instruments | 2 | 19min | 10min |
| 3 - Terminal Interface & Controls | 3 | 11min | 4min |
| 4 - Operations | 2 | 12min | 6min |
| 5 - Theory Manual | 3 | 10min | 3min |
| 6 - Developer Manual | 2 | 13min | 7min |
| 7 - User Manual | 3 | 10min | 3min |
| 8 - Lesson Plans & Student Sheets | 3 | 12min | 4min |
| 9 - Reactor Physics & Feature Toggle | 1/3 | 8min | 8min |

## Accumulated Context

### Decisions

Decisions are logged in PROJECT.md Key Decisions table.
Prior decisions archived in .planning/milestones/.

Key context for v2.0:
- Feature toggle uses coefficient zeroing at init, not runtime branching
- Samarium is a STABLE isotope -- no radioactive decay term (unlike xenon)
- Boron-MTC coupling deliberately omitted (simplification, needs sign-off)
- ODE vector appends only (y[15]=Pm_149, y[16]=Sm_149), existing indices untouched
- Pressurizer is auxiliary state (outside RK4), not ODE-coupled
- samarium_speed defaults to 360x (vs xenon 60x) due to longer timescale
- boron_worth_coeff=0.0 placeholder until Plan 02 configures actual value
- New reactivity params use keyword args with defaults for backward compatibility

### Pending Todos

None.

### Blockers/Concerns

- Boron-MTC coupling design decision needs owner confirmation before Phase 9
- Samarium/xenon speed scaler UI decision (separate vs unified control) before Phase 9

## Session Continuity

Last session: 2026-02-22
Stopped at: Completed 09-01-PLAN.md (samarium physics and ODE vector expansion)
Resume file: None
