# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-02-21)

**Core value:** The reactor physics must feel real -- operators experience the challenge of going critical, managing xenon, and balancing heat production with heat removal through a retro terminal interface.
**Current focus:** All phases complete -- SimLab v1 finished

## Current Position

Phase: 4 of 4 (Operations)
Plan: 2 of 2 in current phase (04-02 complete)
Status: All phases complete
Last activity: 2026-02-22 -- Completed 04-02 (Terminal Integration)

Progress: [####################] 100%

## Performance Metrics

**Velocity:**
- Total plans completed: 11
- Average duration: 6min
- Total execution time: 1.15 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 1 - Reactor Physics Engine | 4 | 27min | 7min |
| 2 - Transient Physics & Instruments | 2 | 19min | 10min |
| 3 - Terminal Interface & Controls | 3 | 11min | 4min |
| 4 - Operations | 2 | 12min | 6min |

**Recent Trend:**
- Last 5 plans: 03-02 (5min), 03-03 (1min), 04-01 (5min), 04-02 (7min)
- Trend: All phases complete. SimLab v1 fully functional.

*Updated after each plan completion*

## Accumulated Context

### Decisions

Decisions are logged in PROJECT.md Key Decisions table.
Recent decisions affecting current work:

- Roadmap: 4 phases derived from physics dependency graph (quick depth). Core physics first, then transients, then UI, then operations.
- Roadmap: NEUT-04 (detectors) placed in Phase 2 with xenon/decay heat rather than Phase 1, since detector range transitions are most meaningful after transient physics exist.
- Roadmap: STEM-02 (throttle control) and STEM-03 (steam temp display) placed in Phase 3 (interface) while STEM-01 (heat transfer model) is in Phase 1 (physics).
- 01-01: Pure Python lists for vector math (no numpy) -- 10-element state vector makes list comprehensions adequate
- 01-01: Lambda = 1e-4 s (simulator-friendly) to allow 5ms timestep with RK4 stability
- 01-01: Normalized neutron population (0=shutdown, 1=full power) to avoid large number scaling
- 01-02: sin^2(pi*x) differential worth with analytical S-curve integral -- exact endpoints with no numerical integration error
- 01-02: Time-accumulator pattern for step rate enforcement -- handles variable-rate calling without drift
- 01-02: Quadratic SCRAM model (1-t/T)^2 for gravity-driven rod drop
- 01-03: Neutron source normalized to fractional power (S = source/rated_power) for unit consistency
- 01-03: SG determines T_hot at equilibrium: T_hot = T_secondary + P/UA_sg (fixes steady_state initialization)
- 01-03: Thermal model does NOT compute feedback reactivity; coupling through reactivity module
- 01-04: Added core_excess reactivity (-1000 pcm) for shutdown margin -- without it rho=0 with all rods in
- 01-04: Adaptive sub-stepping for RK4 stability during deep shutdown (SCRAM)
- 01-04: SCRAM power reduction governed by delayed neutron physics: 100% to ~25% in 5s (physically correct)
- 02-01: Xenon normalization: gamma_I_eff = lambda_I so I_eq=1.0 at n=1.0, sigma_eff derived to make Xe_eq=1.0 -- clean rho_xenon = -0.025 * Xe_135 mapping
- 02-01: Magic time scaler applies to ALL rate constants (production AND removal) to preserve equilibrium at any speed factor
- 02-01: Detector ranges use simple threshold/overlap model with no gaps across full operating range (1e-8 to 1.2)
- 02-02: Xe_135 passed as explicit parameter to compute_reactivity (not from global state) -- ensures ODE integrator uses current step value
- 02-02: Decay heat as watts (Q_decay = fraction * P_rated) passed to thermal_derivatives -- single-responsibility, caller computes
- 02-02: initialize_at_power includes rho_xenon in rod balance: required_worth = -(core_excess + feedback + rho_xenon)
- 02-02: Dead time check uses regulating rod worth only (realistic restart constraint -- shutdown rods reserved for safety)
- 03-01: Color pairs use use_default_colors() with -1 background for terminal transparency support
- 03-01: Gauge bars use # fill and . empty with [] brackets -- clean ASCII, no box-drawing
- 03-01: Event log renders most-recent-at-bottom with top-padding for natural scroll feel
- 03-01: Temperature gauges use 0-400 degC range for T_hot/T_cold to show meaningful fill at operating temps
- 03-01: Xenon worth threshold colors at abs(2000) pcm warning and abs(3000) pcm alarm
- 03-02: Key bindings W/S/E/D/R/F/T/SPACE/Q for left-hand ergonomic layout
- 03-02: Throttle closed at startup (sg_heat_fraction=0.0) -- operator must manually open
- 03-02: Rod movement logged only on actual position change to avoid event log spam
- 03-02: Test harness preserved as run_tests() accessible via --test flag
- 03-03: User approved terminal interface as functional and visually correct after hands-on testing
- 04-01: Automation rod stepping uses sim_dt (wall_dt * time_warp) so automated startup scales with time warp
- 04-01: ScenarioDefinition is regular class (not dataclass) for inheritance convenience
- 04-01: All scenario timing uses sim.state.sim_time exclusively, never wall-clock time
- 04-02: G key mapped to go-critical toggle; rod/SCRAM keys auto-abort active automation (operator interlock)
- 04-02: mode_text string built in main_loop and passed to display -- display.py stays minimal
- 04-02: Scenario setup called before main loop starts, replacing default cold shutdown state

### Pending Todos

None yet.

### Blockers/Concerns

- Research flags stiff ODE integrator choice (SciPy BDF vs. prompt jump approximation) as needing decision before Phase 1 implementation.
- Research flags magic xenon time scaler interaction with time warp as needing careful design before Phase 2 implementation.
- Requirements file says 33 total v1 requirements but actual count is 40. Traceability section updated with correct count.

## Session Continuity

Last session: 2026-02-22
Stopped at: Completed 04-02-PLAN.md (Terminal Integration) -- ALL PHASES COMPLETE
Resume file: None
