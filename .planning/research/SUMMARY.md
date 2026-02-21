# Project Research Summary

**Project:** SimLab — Command-Line PWR Reactor Simulator
**Domain:** Real-time physics simulation with retro terminal UI
**Researched:** 2026-02-21
**Confidence:** HIGH

## Executive Summary

SimLab is a real-time pressurized water reactor simulator built as a command-line application with a 1970s mainframe aesthetic. The research confirms this is a well-understood problem space: point kinetics nuclear simulation and fixed-timestep game loops are both mature, documented disciplines. The recommended approach is a strict three-layer architecture — physics core, simulation loop, terminal UI — where the physics layer is pure numerical computation (NumPy/SciPy), the loop uses a fixed-timestep accumulator pattern, and Textual handles all terminal rendering and input. The critical insight from combined research is that the feature set and architecture are co-determined: the physics dependency graph (point kinetics -> thermal hydraulics -> temperature feedback -> xenon) directly dictates build order.

The most important technical decision is the ODE integrator. Point kinetics equations are stiff by definition (eigenvalues spanning 6 orders of magnitude), and a naive Euler or RK4 integrator will produce physically wrong or numerically unstable results. SciPy's `solve_ivp` with BDF or Radau, or the prompt jump approximation, must be used from Phase 1. Every other physics pitfall in the research flows from this foundation: xenon coupling, temperature feedback sign, decay heat — all produce wrong results if the integrator can't handle the stiffness. Getting the integrator right first prevents cascading failures downstream.

The scope is well-bounded. The research identifies 9 table-stakes features (the minimum for a credible simulator), 10 differentiating features (elevating it from physics homework to a compelling experience), and explicitly excludes spatial neutronics, detailed accident modeling, and full NSSS simulation. The recommended stack has only 3 runtime dependencies (Textual, NumPy, SciPy), which is achievable and keeps the project lightweight. The main open risk is numerical parameter tuning: rod worth curves, temperature coefficients, and xenon equilibrium values need to be calibrated against known analytical solutions before the simulator feels realistic.

---

## Key Findings

### Recommended Stack

The stack is minimal and high-confidence. Textual (>=1.0) provides the complete terminal UI solution — cross-platform (Windows, macOS, Linux without curses hacks), declarative key bindings, CSS-like theming for the retro aesthetic, built-in async timers, and Rich renderables for ASCII gauges. NumPy provides clean state vector management for the 12+ coupled ODEs. SciPy's stiff ODE solvers handle the physics correctly. All other common candidates (curses, blessed, urwid, pygame, JAX) are explicitly rejected with rationale.

Tooling: `uv` for project management (faster than pip/poetry, handles lockfiles), `pytest` for physics unit testing, `ruff` for linting. Python >=3.10 required per project constraints.

**Core technologies:**
- **Textual >=1.0**: Terminal UI framework — cross-platform, declarative bindings, CSS theming, async timers eliminate need for manual threading
- **NumPy >=2.0**: State vector arrays — clean ODE representation, readability, standard scientific Python
- **SciPy >=1.14**: Stiff ODE integration (BDF/Radau) — mandatory for point kinetics, prevents numerical instability
- **uv >=0.5**: Project management — faster dependency resolution, lockfiles, virtual env handling
- **pytest >=8.0**: Physics unit testing — core models must be testable without UI

**Version pins:**
```
textual >= 1.0, < 2.0
numpy >= 2.0, < 3.0
scipy >= 1.14, < 2.0
```

### Expected Features

The feature research identifies a clear critical path: point kinetics is the foundation that everything else builds on. Temperature feedback (MTC and Doppler/FTC) is what makes the reactor self-regulating and controllable. Xenon-135 dynamics are the defining operational challenge — the "signature" feature that distinguishes this from a trivial simulation. Decay heat is what makes shutdown non-trivial.

**Must have (table stakes — without these it feels wrong):**
- Point kinetics neutron model (6 delayed neutron groups) — the physics foundation
- Control rod mechanics with nonlinear differential worth curves — primary operator control
- Moderator temperature coefficient (MTC) — self-regulating negative feedback
- Doppler/fuel temperature coefficient (FTC) — fast-acting negative feedback
- Simplified lumped-parameter thermal-hydraulics — temperature state variables operators watch
- Xenon-135 / Iodine-135 dynamics — the defining operational challenge, core gameplay loop
- Decay heat model — makes post-shutdown scenarios meaningful
- Operator interface with key indications — power %, Tave, rod position, startup rate
- Reactor trip (SCRAM) — with post-trip xenon/decay heat transient

**Should have (differentiators — elevate from homework to experience):**
- Time acceleration (1x/10x/100x) — makes xenon transients playable without hours of waiting
- Alarm/annunciator system — urgency and information overload mimicking real control rooms
- Boron concentration control (chemical shim) — uniquely PWR, second control dimension
- Startup procedure from hot standby — most skill-intensive evolution, educational
- Load-following / power maneuvering — the "game mode"
- Scenario/challenge system — transforms sandbox into a game with objectives
- ASCII trend display — parameter history visualization
- Samarium-149 poisoning — second fission product poison, lower priority than xenon

**Defer to v2+:**
- Pressurizer modeling (pressure management adds complexity, not critical for core gameplay)
- Steam generator secondary side (full secondary model; simplified SG sufficient for MVP)
- Subcritical multiplication / 1/M plot (educational value for startup, but complex)
- Multi-dimensional neutronics — explicitly out of scope
- Accident analysis, containment, detailed CVCS, fuel burnup — all explicitly excluded

**Open question requiring requirements decision:** Whether boron control is MVP or v2. The research flags this as table stakes for a realistic PWR (it's uniquely PWR) but adds significant complexity. Recommend deferring to v2 and using rods-only MVP to bound scope.

### Architecture Approach

The architecture is a fixed-timestep accumulator loop (from game engine design) with three fully decoupled layers. A central flat `ReactorState` dataclass is the single source of truth — all models read from it and write back to it. The physics models form a directed acyclic graph executed in dependency order each tick. Input is handled via a command queue (keyboard -> Command -> ControlRods/SteamGenerator), which decouples input source from state mutation and enables automated scripts and scenarios to use the same interface as keyboard input.

The key architectural insight: the display is completely decoupled from physics — it reads state at 10 Hz while physics runs at 100 Hz (1000 Hz at 100x warp). Time warp is implemented by running more physics steps per wall-clock frame, NOT by changing the physics dt. The reactor state machine (SHUTDOWN -> STARTUP -> CRITICAL -> POWER -> TRIPPED) is derived from state, not stored as a separate variable, preventing mode inconsistency bugs.

**Major components:**
1. **ReactorState (dataclass)** — flat, serializable, single source of truth for all simulation state
2. **PhysicsEngine** — orchestrates 7 physics models in DAG order each tick; owns execution sequence
3. **SimLoop** — fixed-timestep accumulator with time warp scaling; decouples wall time from sim time
4. **Neutronics** — point kinetics ODE; reads rod positions, temperatures, xenon; writes neutron population
5. **ControlRods** — rod position tracking with nonlinear worth curves; rate-limited movement
6. **Xenon** — I-135/Xe-135 coupled ODEs with magic time scaler for playable xenon transients
7. **ThermalHydraulics + SteamGenerator** — lumped-parameter heat transfer; fuel/coolant temperatures
8. **DecayHeat** — multi-group exponential decay heat; essential for post-shutdown scenarios
9. **Display** — reads state read-only at 10 Hz; ASCII gauges, blinking alerts, retro aesthetic
10. **InputHandler** — non-blocking keyboard; produces Command objects to queue
11. **ScriptEngine** — coroutine-like automated procedures (go-critical, etc.); same command queue as keyboard
12. **ScenarioManager** — initial conditions, objectives, failure checks; sandbox = scenario with no objectives

**Module structure:**
```
simlab/
    core/          # Physics models — no I/O imports, fully pytest-testable
    sim/           # Simulation loop, commands, scripts, scenarios
    ui/            # Display, input, gauges, layout, theming
    main.py        # Wires everything; entry point
```

### Critical Pitfalls

1. **Stiff ODE instability (P1, CRITICAL)** — Point kinetics equations have eigenvalues spanning 6 orders of magnitude. Explicit Euler or RK4 will blow up or require microsecond timesteps. Use SciPy `solve_ivp` with `method='BDF'` or `method='Radau'`, or implement the prompt jump approximation (PJA). This must be correct in Phase 1 — everything downstream depends on it.

2. **Wrong temperature feedback sign or magnitude (P4, CRITICAL)** — MTC and FTC must be negative (negative = stabilizing in a PWR). Wrong sign creates a positive-feedback runaway. Wrong magnitude makes the reactor either uncontrollable or unresponsive. Test: insert small positive reactivity step, verify power rises then self-limits. Use realistic values: MTC ~ -20 to -40 pcm/degC, FTC ~ -1.5 pcm/degC (fuel).

3. **Blocking UI input destroying real-time feel (P6, CRITICAL)** — `input()` or blocking `getch()` freezes the sim loop between keystrokes. Xenon, temperature, and precursors stop evolving. Must use non-blocking keyboard input from Phase 1. Textual's async event loop handles this cleanly.

4. **Xe-135/I-135 coupling errors (P2, CRITICAL)** — Omitting any production/destruction term (direct fission yield, I-135 decay, Xe burnup by neutron absorption) produces qualitatively wrong xenon behavior. Validate: xenon should peak ~8-11 hours after a full-power trip, at ~2-3x equilibrium value. The "magic xenon" time scaler must scale ALL time-dependent terms consistently.

5. **Time warp by changing dt instead of step count (P12, HIGH)** — Multiplying dt by the warp factor breaks numerical stability and causes ODE integrators to take larger steps, potentially crossing stability limits. Time warp = more physics steps per render frame, with dt held constant. The "magic xenon" scaler is separate and distinct from time warp.

6. **Missing subcritical neutron source (P10, HIGH)** — Without a fixed source term S in the point kinetics equations, the subcritical reactor has zero neutrons and startup is discontinuous. At steady-state subcritical: n = S/(1-k_eff). Count rate should visibly increase as rods are withdrawn before criticality.

7. **Nonlinear rod worth curves (P7, HIGH)** — Flat rod worth (equal pcm/step at all positions) is unrealistic and removes the skill element. Implement a cosine/bell-shaped differential worth curve. Total Group 1 worth ~5-7% delta-k, Group 2 ~1-2% delta-k.

---

## Implications for Roadmap

Based on research, the physics dependency graph determines build order. A feature is only testable after all its upstream dependencies exist. The architecture research provides an 8-phase build order that aligns with this constraint.

### Phase 1: Foundation and Core Loop
**Rationale:** Everything downstream depends on a correct simulation loop and a working stiff ODE integrator. This phase cannot be skipped or deferred. The three CRITICAL pitfalls from Phase 1 (P1, P5, P6, P13) must all be resolved here — fixing them later requires rearchitecting.
**Delivers:** `ReactorState`, `ReactorParams`, `SimLoop` (fixed-timestep accumulator with time warp), non-blocking `InputHandler`, `PhysicsEngine` skeleton, correct stiff ODE integration via SciPy BDF/Radau.
**Addresses features:** Real-time loop (required for all features), time acceleration framework (Feature 2.9)
**Avoids:** P1 (stiff ODE), P5 (timestep sizing), P6 (blocking input), P13 (display/physics coupling)

### Phase 2: Core Neutronics
**Rationale:** Point kinetics + control rods is the MVP physics core. Without it nothing meaningful exists. With it, you can withdraw rods and watch neutron population respond — the first verification that physics is correct.
**Delivers:** `Neutronics` (point kinetics with source term), `ControlRods` (with differential worth curves), subcritical multiplication, rod trip (SCRAM)
**Addresses features:** Feature 1.1 (point kinetics), 1.2 (control rods), 1.9 (reactor trip)
**Avoids:** P1 (stiff ODE — solved in Phase 1 but applied here), P7 (unrealistic rod worth), P10 (missing source term)
**Uses stack:** SciPy solve_ivp BDF, NumPy state vectors

### Phase 3: Thermal Coupling and Self-Regulation
**Rationale:** Temperature feedback is what makes a PWR a PWR. Without it, the reactor has no self-regulation and is physically wrong. This is the "it feels like a real reactor" moment. Must be validated before xenon, because xenon behavior depends on correct thermal state.
**Delivers:** `ThermalHydraulics`, `SteamGenerator` (simplified), temperature reactivity coefficients (MTC + FTC), throttle control
**Addresses features:** Feature 1.3 (MTC), 1.4 (FTC), 1.5 (thermal-hydraulics), 1.8 (operator indications for temperature)
**Avoids:** P4 (wrong temperature feedback), P11 (heat transfer energy imbalance)

### Phase 4: Terminal Display
**Rationale:** The simulator is playable from Phase 3 but only via headless assertions or print statements. This phase makes it an actual interactive product. Implemented after physics are validated so UI work doesn't slow physics debugging.
**Delivers:** `Display` (ASCII gauges, layout), `GaugeRenderer`, `Layout`, retro 1970s aesthetic via Textual CSS, blinking critical values, key bindings
**Addresses features:** Feature 1.8 (operator interface), retro aesthetic from PROJECT.md
**Uses stack:** Textual >=1.0, Rich renderables, Textual BINDINGS declarative key handling

### Phase 5: Xenon and Decay Heat
**Rationale:** These are the signature features that make the simulation educationally meaningful. Xenon requires correct neutronics (Phase 2) and thermal state (Phase 3) to behave properly. Decay heat requires the thermal model. Both require the time warp framework from Phase 1.
**Delivers:** `Xenon` (I-135/Xe-135 ODEs with magic time scaler), `DecayHeat` (multi-group exponentials), xenon dead time behavior
**Addresses features:** Feature 1.6 (xenon), 1.7 (decay heat), xenon-driven gameplay loop
**Avoids:** P2 (xenon coupling errors), P3 (xenon dead time), P8 (bad decay heat model), P12 (time warp + xenon scaler consistency)

### Phase 6: Detectors and Instruments
**Rationale:** Realistic instrument ranges complete the operator experience. Source/intermediate/power range transitions are educational. This is lower priority than core physics but needed before scenarios are meaningful.
**Delivers:** `Detectors` (source range with noise, intermediate range, power range), range saturation logic, log-scale displays, startup rate (period) calculation
**Addresses features:** Feature 1.8 (complete operator indications), startup procedure instrumentation
**Avoids:** P9 (period scram logic errors), P14 (unrealistic detector range transitions)

### Phase 7: Alarms, Scripts, and Scenarios
**Rationale:** These depend on all physics working. Scripts need the command queue. Scenarios need initial state serialization and all physics models to define meaningful objectives. This is where the product becomes a "game" rather than a sandbox.
**Delivers:** `ScriptEngine` with `GoToCritical` script, `ScenarioManager`, alarm/annunciator system, 2-3 built-in scenarios (startup, xenon transient, emergency shutdown)
**Addresses features:** Feature 2.7 (alarms), 2.8 (scenarios), 2.5 (startup procedure via script), load-following scenario

### Phase 8: Polish and Enhancements
**Rationale:** Final tuning, quality-of-life features, and optional differentiators. These require all core systems to be stable.
**Delivers:** ASCII trend display (Feature 2.10), Samarium-149 poisoning (Feature 2.6), parameter tuning for realistic feel, terminal bell for alarms, help screen, save/load scenario states
**Addresses features:** Feature 2.6 (samarium), 2.10 (trends)

### Phase Ordering Rationale

- **Physics before UI:** The physics must be validated against known analytical solutions (steady-state xenon equilibrium, Doppler feedback tests) before UI work begins. This is the most common source of wasted effort in simulations — building a beautiful interface around wrong physics.
- **Foundation before features:** The stiff ODE integrator and fixed-timestep loop are architectural constraints that cannot be retrofitted. If Phase 1 uses blocking input or variable dt, every subsequent phase is affected.
- **Xenon after thermal:** Xenon reactivity feedback depends on correct neutron flux, which depends on correct temperature feedback, which depends on thermal-hydraulics. Building xenon before thermal produces an unvalidated system.
- **Scenarios last:** Scenarios are a composition layer over everything else. They add almost no complexity to the individual physics models but require all of them to work.

### Research Flags

Phases likely needing `/gsd:research-phase` deeper investigation during planning:
- **Phase 2 (Neutronics):** The prompt jump approximation vs. full stiff solver tradeoff needs a concrete implementation decision. Both are valid but have different accuracy/complexity profiles. SciPy BDF integration within a fixed-timestep accumulator also has a subtle design tension worth resolving before coding.
- **Phase 5 (Xenon):** The "magic xenon time scaler" interaction with the time warp system needs careful design. The PITFALLS research explicitly flags this as a source of double-scaling errors. Design this interaction on paper before implementing.
- **Phase 7 (Scenarios):** Scenario file format and initial state serialization (JSON from `dataclasses.asdict`) need design work. The scenario system's definition of win/fail conditions requires decisions about what constitutes acceptable operator performance.

Phases with standard patterns (skip research-phase):
- **Phase 1 (Foundation):** Fixed-timestep accumulator is a well-documented game architecture pattern. Non-blocking terminal input with Textual is straightforward.
- **Phase 4 (Display):** Textual CSS theming and widget composition are well-documented. The retro aesthetic is purely cosmetic.
- **Phase 6 (Detectors):** Detector range logic and log-scale display are standard instrumentation patterns.
- **Phase 8 (Polish):** ASCII trend rendering, samarium ODEs, and terminal bell are all low-complexity additions.

---

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | All library choices are mature, actively maintained, cross-platform verified. Only 3 runtime dependencies. No ambiguity. |
| Features | HIGH | PWR physics is a well-documented domain. Table-stakes features derived from nuclear engineering textbooks and operational procedures. Feature dependency graph is clear. |
| Architecture | HIGH | Fixed-timestep accumulator and command queue patterns are industry-standard. ReactorState flat dataclass and DAG execution order are validated approaches. |
| Pitfalls | HIGH | 14 pitfalls identified with specific warning signs and prevention strategies. Severity ratings are grounded in numerical analysis (stiff ODEs) and domain knowledge (xenon dynamics, temperature coefficients). |

**Overall confidence:** HIGH

### Gaps to Address

- **Boron control (MVP vs. v2):** Research flags this as a meaningful decision point. The requirements phase should make this explicit. If boron is in scope, Phase 3 expands significantly.
- **Reference PWR design:** Research notes the need to choose a reference design (Westinghouse 4-loop recommended as most-documented). All physics parameters (rod worth, temperature coefficients, thermal capacities) depend on this choice. Should be decided in requirements.
- **Target audience:** Research flags whether the UI should embed explanatory text for non-nuclear audiences. Affects display design in Phase 4.
- **Scoring/progression model:** Research asks whether this is a sandbox, scored challenge, or campaign. Affects scenario design in Phase 7.
- **Prompt jump approximation vs. full stiff solver:** Both are valid for MVP. The PJA eliminates the fast neutron timescale entirely and is standard in training simulators. The full SciPy BDF approach is more accurate for prompt-critical transients. Decision should be made before Phase 2.
- **Xenon time scaler design:** The "magic xenon" scaler (compressing 24-hour xenon transients to minutes of gameplay) needs a concrete interface design before Phase 5. The interaction with time warp must be documented to prevent P12-type double-scaling.

---

## Sources

### Primary (HIGH confidence)
- STACK.md research (2026-02-21) — Textual, NumPy, SciPy, uv, pytest selection and rationale
- ARCHITECTURE.md research (2026-02-21) — fixed-timestep accumulator, component boundaries, module structure, ReactorState design
- PITFALLS.md research (2026-02-21) — 14 specific pitfalls with prevention strategies, severity ratings, phase assignments
- FEATURES.md research (2026-02-21) — feature classification (table stakes / differentiators / anti-features), feature dependency graph, build order

### Secondary (MEDIUM confidence)
- Textual documentation (Textualize) — confirmed CSS-like theming, async timers, cross-platform key binding
- SciPy `solve_ivp` documentation — BDF/Radau method availability for stiff systems
- Gaffer on Games / Game Programming Patterns — fixed-timestep accumulator pattern
- Nuclear engineering textbooks (Lamarsh, Todreas/Kazimi) — point kinetics parameters, xenon dynamics, decay heat correlations

### Tertiary (informational)
- IAEA Basic Principle Simulator series — closest reference point for intended scope
- ANS 5.1-2014 — decay heat standard for multi-group exponential approximation
- PWR operational procedures (generic) — Tave/Tref program, rod step rates, CDRM parameters

---

*Research completed: 2026-02-21*
*Ready for roadmap: yes*
