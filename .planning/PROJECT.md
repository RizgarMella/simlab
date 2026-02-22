# SimLab — Command-Line PWR Simulator

## What This Is

A retro command-line Pressurized Water Reactor simulator with a 1970s mainframe aesthetic. Built in Python (5,161 LOC), it lets operators control a physically-grounded PWR from the terminal using keyboard controls — raising control rods, opening steam throttles, and watching neutron levels and temperatures respond on live ASCII bar gauges. Includes automated startup, sandbox mode, three predefined scenario missions, and a complete documentation suite with theory derivations, developer guides, user manual, and structured lab curriculum for university reactor experiments.

## Core Value

The reactor physics must feel real — operators should experience the challenge of going critical, managing xenon poisoning, and balancing heat production with heat removal, all through a satisfying retro terminal interface.

## Requirements

### Validated

- ✓ Point kinetics neutronics model with 6 delayed neutron groups — v1.0
- ✓ Reactivity feedback (temperature/moderator coefficients) — v1.0
- ✓ Minor neutron source for subcritical multiplication and startup — v1.0
- ✓ Neutron detector levels (source range, intermediate range, power range) — v1.0
- ✓ "Magic xenon" — Xe-135 poisoning with adjustable time scaler — v1.0
- ✓ Iodine-135 / Xe-135 buildup and decay chain — v1.0
- ✓ Decay heat model (3-group multi-exponential approximation) — v1.0
- ✓ Two control rod groups: Group 1 (startup/full shutdown), Group 2 (partial insertion) — v1.0
- ✓ Rod worth curves (differential sin^2 and integral S-curve) — v1.0
- ✓ Thermal-hydraulic model: fuel temp, coolant temp, heat transfer — v1.0
- ✓ Hot leg, cold leg, and average coolant temperature tracking — v1.0
- ✓ Primary coolant mass flow (constant-speed pump) — v1.0
- ✓ Steam generator: primary-to-secondary heat transfer — v1.0
- ✓ Secondary side steam throttle valve — operator-controlled heat removal — v1.0
- ✓ Real-time simulation with adjustable time warp (1x, 10x, 100x) — v1.0
- ✓ 1970s mainframe terminal aesthetic — uppercase headers, sparse text — v1.0
- ✓ Live ASCII bar gauges for temperatures, neutron levels, steam parameters — v1.0
- ✓ Keyboard controls for throttle, rod groups, time warp, SCRAM — v1.0
- ✓ Automated scripts: "go critical" (gentle rod withdrawal to criticality) — v1.0
- ✓ Sandbox mode — free operation, explore physics — v1.0
- ✓ Scenario mode — 3 predefined missions (startup, xenon transient, emergency shutdown) — v1.0
- ✓ Theory manual with full LaTeX derivations of all physics models (12 chapters) — v1.1
- ✓ Developer manual with architecture overview, module reference, and extension guides (5 chapters) — v1.1
- ✓ User manual with installation, controls, displays, modes, walkthroughs, and troubleshooting (8 chapters) — v1.1
- ✓ 3 instructor lesson plans with objectives, theory, expected results, and rubrics — v1.1
- ✓ 3 student lab sheets with pre-lab, procedures, data tables, analysis, and post-lab — v1.1

### Active

(No active requirements — plan next milestone)

### Out of Scope

- GUI or web interface — terminal only, retro aesthetic is the point
- Multi-loop or multi-SG modeling — single lumped SG sufficient
- Detailed fuel rod geometry — lumped fuel model captures FTC without radial profile complexity
- Boron concentration control — rods only for v1; boron adds CVCS complexity (deferred to v2)
- Pressurizer modeling — primary pressure assumed constant for v1 (deferred to v2)
- Detailed turbine/condenser/feedwater — secondary is throttle-only
- Networking or multiplayer
- Multi-dimensional neutronics — point kinetics sufficient for 0-D simulator
- Containment modeling — beyond scope of operational simulator
- Electrical systems — irrelevant to reactor physics education
- Accident/severe accident modeling — would require RELAP-class codes
- Multi-group energy spectrum — one-group parameters sufficient for point kinetics

## Context

**Current state:** v1.1 shipped (2026-02-22). 5,161 lines of Python across 22 source files + 7,978 lines of documentation (37 Markdown files).
**Tech stack:** Python 3.10+, curses (windows-curses on Windows), no external physics engines.
**Architecture:** Physics engine (engine/, physics/, models/) decoupled from terminal UI (terminal/) and operations (automation/, scenarios/). 15-element coupled ODE system integrated via RK4 with Fix Your Timestep accumulator pattern.
**Documentation:** Theory manual (docs/theory/), developer manual (docs/developer/), user manual (docs/user/), lab curriculum (docs/lessons/).

**v2 candidate features** (code features for next milestone):
- Boron concentration control (boration/dilution)
- Samarium-149 fission product poisoning
- Alarm/annunciator system
- Historical data trending (ASCII strip charts)
- Pressurizer level and pressure modeling
- Additional automated scripts (power ascension, load follow)
- Scenario scoring and performance metrics
- Save/load reactor state

## Constraints

- **Tech stack**: Python 3.10+ — no external physics engines
- **Terminal**: Must work in standard terminal emulators (Windows Terminal, iTerm2, Linux terminals)
- **No GUI**: All interaction via keyboard in terminal
- **Performance**: Simulation must run smoothly at real-time with sub-second update intervals

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Python backend | User specified, good for rapid prototyping and math | ✓ Good — 5,161 LOC, clean architecture |
| Point kinetics (not diffusion) | Sufficient for 0-D simulator, captures essential dynamics | ✓ Good — all physics behaviors verified |
| Magic xenon time scaler | Real xenon timescales too slow for interactive play | ✓ Good — preserves equilibrium at any speed |
| Two rod groups (not continuous) | Creates meaningful operational choices without complexity | ✓ Good — distinct startup/regulation roles |
| Single lumped SG | Keeps secondary side simple — one throttle valve | ✓ Good — sufficient for heat removal control |
| 1970s mainframe aesthetic | User specified — sparse, uppercase, retro feel | ✓ Good — user approved after testing |
| Pure Python lists for vector math | 15-element state vector makes list comprehensions adequate | ✓ Good — no numpy dependency |
| Normalized neutron population (0-1) | Avoids large number scaling issues | ✓ Good — clean physics mapping |
| RK4 with adaptive sub-stepping | Handles stiff SCRAM transients without SciPy dependency | ✓ Good — stable across all scenarios |
| Core excess reactivity (-1000 pcm) | Realistic shutdown margin; without it rho=0 with all rods in | ✓ Good — matches real PWR behavior |
| Fix Your Timestep accumulator | Decouples physics from display frame rate | ✓ Good — smooth at all time warp levels |
| Left-hand ergonomic key layout | W/S/E/D/R/F/T/SPACE/Q — all reachable without moving hand | ✓ Good — natural for keyboard-only interface |
| Markdown with LaTeX math | Theory manual uses `$...$` notation; PDF generation deferred | ✓ Good — readable on GitHub and in editors |
| Per-chapter files | One Markdown file per theory/user/dev chapter for navigability | ✓ Good — cross-references work, manageable size |
| All values from source code | Lesson plans and manuals source parameters from Python code | ✓ Good — documentation stays accurate to simulator |
| 3-experiment lab curriculum | Startup, Xenon Transient, Emergency Shutdown as pedagogical progression | ✓ Good — covers subcritical→critical→power→transient→safety |

---
*Last updated: 2026-02-22 after v1.1 milestone*
