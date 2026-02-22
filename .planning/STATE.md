# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-02-22)

**Core value:** The reactor physics must feel real -- operators experience the challenge of going critical, managing xenon, and balancing heat production with heat removal through a retro terminal interface.
**Current focus:** Phase 9 -- Reactor Physics and Feature Toggle

## Current Position

Milestone: v2.0 Advanced Reactor Systems
Phase: 9 of 13 (Reactor Physics and Feature Toggle)
Plan: 3 of 3 in current phase (PHASE COMPLETE)
Status: Phase 9 Complete
Last activity: 2026-02-22 -- Completed 09-03-PLAN.md

Progress: [██████████████████░░░░░░] 73% (25/? plans -- v2.0 plans TBD)

## Performance Metrics

**Overall Velocity:**
- Total plans completed: 25 (v1.0: 11, v1.1: 11, v2.0: 3)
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
| 9 - Reactor Physics & Feature Toggle | 3/3 | 27min | 9min |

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
- boron_worth_coeff=-1.0e-4 (-10 pcm/ppm), configured in Plan 02 with 800 ppm initial
- Boron is auxiliary state (pre-RK4), not ODE-coupled -- asymmetric rates (10/5 ppm/min borate/dilute)
- New reactivity params use keyword args with defaults for backward compatibility
- SYSTEMS display region: 6 rows (throttle, xenon, decay heat, boron, samarium), MIN_HEIGHT=26
- SimConfig dataclass with enable_boron/enable_samarium flags, threaded CLI -> app -> Simulator
- CLI flags: --v1 (all v2 off), --no-boron, --no-samarium for granular feature toggle
- samarium_equilibrium returns (0.0, 0.0) when coefficients zeroed (prevents div-by-zero)

### Pending Todos

None.

### Blockers/Concerns

- Boron-MTC coupling design decision needs owner confirmation before Phase 9
- Samarium/xenon speed scaler UI decision (separate vs unified control) before Phase 9

## Session Continuity

Last session: 2026-02-22
Stopped at: Completed 09-03-PLAN.md (SimConfig feature toggle with CLI flags) -- Phase 9 COMPLETE
Resume file: None
