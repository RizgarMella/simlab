# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-02-21)

**Core value:** The reactor physics must feel real -- operators experience the challenge of going critical, managing xenon, and balancing heat production with heat removal through a retro terminal interface.
**Current focus:** Phase 1: Reactor Physics Engine

## Current Position

Phase: 1 of 4 (Reactor Physics Engine)
Plan: 3 of 4 in current phase
Status: Executing phase 1
Last activity: 2026-02-21 -- Completed 01-03 (Physics Derivatives)

Progress: [####......] 19%

## Performance Metrics

**Velocity:**
- Total plans completed: 3
- Average duration: 3min
- Total execution time: 0.15 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 1 - Reactor Physics Engine | 3 | 9min | 3min |

**Recent Trend:**
- Last 5 plans: 01-01 (3min), 01-02 (2min), 01-03 (4min)
- Trend: Stable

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

### Pending Todos

None yet.

### Blockers/Concerns

- Research flags stiff ODE integrator choice (SciPy BDF vs. prompt jump approximation) as needing decision before Phase 1 implementation.
- Research flags magic xenon time scaler interaction with time warp as needing careful design before Phase 2 implementation.
- Requirements file says 33 total v1 requirements but actual count is 40. Traceability section updated with correct count.

## Session Continuity

Last session: 2026-02-21
Stopped at: Completed 01-03-PLAN.md (Physics Derivatives)
Resume file: None
