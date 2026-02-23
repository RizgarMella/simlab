# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-02-22)

**Core value:** The reactor physics must feel real -- operators experience the challenge of going critical, managing xenon, and balancing heat production with heat removal through a retro terminal interface.
**Current focus:** Phase 13 -- Documentation Update

## Current Position

Milestone: v2.0 Advanced Reactor Systems
Phase: 13 of 13 (Documentation Update)
Plan: 5 of 5 in current phase (01-05 complete, phase complete)
Status: Phase 13 Complete -- All Documentation Updated
Last activity: 2026-02-23 -- Completed 13-05-PLAN.md (Experiment 4 Boron Dilution lab curriculum)

Progress: [█████████████████████████] 100% (41/41 plans -- v2.0 complete)

## Performance Metrics

**Overall Velocity:**
- Total plans completed: 41 (v1.0: 11, v1.1: 11, v2.0: 19)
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
| 9 - Reactor Physics & Feature Toggle | 4/4 | 39min | 10min |
| 10 - Plant Systems & Monitoring | 3/3 | 19min | 6min |
| 11 - Automation & Evaluation | 3/3 | 21min | 7min |
| 12 - Persistence | 2/2 | 7min | 4min |
| 13 - Documentation Update | 5/5 | 34min | 7min |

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
- Equilibrium boron: initialize_at_power() computes boron_ppm targeting 70% rod worth, leaving maneuvering margin
- boron_initial_ppm reduced from 800 to 0 (cold shutdown); equilibrium boron computed at init
- Two-rod positioning: rod1 coarse + rod2 fine-tuning reduces residual from ~26 pcm to ~1 pcm
- Natural thermal settling ~6% in first second is identical in v1 and v2 (not a bug, inherent to ODE system)
- ReactorSnapshot as NamedTuple enforces ALRM-03 pure observer at API level (alarm system never imports engine)
- Hysteresis deadbands prevent alarm chatter: high alarms clear at setpoint-deadband, low alarms at setpoint+deadband
- active_count() returns ACTIVE only; active_alarms() returns ACTIVE+ACKNOWLEDGED for display
- Pressurizer uses PSI units (operator-familiar for US PWR training)
- Relaxation term tau=30s prevents pressure runaway without steam tables
- Level is direct function of T_ave (instantaneous thermal expansion, no time dynamics)
- SimConfig extended to 4 flags: enable_boron, enable_samarium, enable_pressurizer, enable_alarms
- CLI extended: --no-pressurizer and --no-alarms flags for granular feature toggle
- SYSTEMS display region expanded: 9 rows (was 6), ALARMS panel 4 rows, MIN_HEIGHT=32 (was 26)
- Alarm frame integration: snapshot -> evaluate -> diff transitions -> event log each frame
- format_key_legend returns list[str] for two-row key legend (H/J/K on row 2)
- AutomationManager mutual exclusion: abort-before-start pattern, every start_*() aborts active first
- Duck-typed interface for all automatons (no base class): start(), abort(), step(), is_active
- Power ascension two-phase: RAMPING (coarse rod1+rod2+throttle) then STABILIZING (fine rod2-only)
- Load follow uses rod2-only with 0.5% deadband and 15s stability threshold for completion
- abort_if_active() for manual interlock: manual rod/scram keys should call before processing
- ScenarioScorer base class: update(sim, dt) each frame, finalize(sim) on completion, pure observer
- Per-scenario scorers as dataclass subclasses: StartupScorer, XenonScorer, EmergencyScorer
- Linear interpolation score curves: _linear_score(value, best, worst) clamped 0-100
- create_scorer() on ScenarioDefinition base returns None, subclasses override with specific scorer
- Power ascension fixed target 50% (P key), load follow fixed target 75% (L key) -- avoids curses numeric input
- Score report displayed on both SUCCESS and FAILED for educational value
- Scorer lifecycle: create in setup, update each frame with sim_dt, finalize on scenario completion
- Save format: flat JSON dict with 35 fields, save_version=2, no nesting
- Restore uses self.__init__(config=config) then overwrite mutable state -- ensures coefficient zeroing on load
- SimContext rebuilt at end of restore_state() to prevent stale references
- Version migration: dict.setdefault() for v1->v2 fields (samarium, boron, pressurizer, alarms)
- --load passes config=None so save file config wins entirely over CLI flags
- F5 uses callback pattern (save_callback) to keep input_handler decoupled from persistence module
- Alarm system respects loaded config (sim.config.enable_alarms) rather than CLI config when loading
- --load always forces sandbox mode and clears scenario
- Pressurizer integration is pre-RK4 (same as boron), documented in theory manual Ch 14
- Pressure alarm deadbands are 20 psi (not 25 from research); corrected in theory manual Ch 15
- User manual: all new keybinds documented inline in existing controls chapter (not separate v2 chapter)
- User manual: automation gets own Chapter 9 (reference-style); v1/save/load/scoring in modes chapter
- User manual: scenario walkthroughs get supplementary v2 sections, not rewritten
- Theory manual: boron extends ch3 (section 3.6), samarium extends ch6 (sections 6.8-6.13) -- extend-not-rewrite pattern
- Theory manual: ch13 keeps original 15-element presentation, adds v2 extension section 13.11 per user decision
- Theory manual: three integration patterns (ODE extension, auxiliary state, read-only observer) documented in ch13.11.4

### Pending Todos

None.

### Blockers/Concerns

- Boron-MTC coupling design decision needs owner confirmation before Phase 9
- Samarium/xenon speed scaler UI decision (separate vs unified control) before Phase 9

## Session Continuity

Last session: 2026-02-23
Stopped at: Completed 13-03-PLAN.md (Developer Manual v2.0 Update) -- all v2.0 documentation now complete
Resume file: None
