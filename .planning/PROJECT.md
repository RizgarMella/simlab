# SimLab — Command-Line PWR Simulator

## What This Is

A retro command-line Pressurized Water Reactor simulator with a 1970s mainframe aesthetic. Built in Python, it lets operators control a simplified but physically-grounded PWR from the terminal using keyboard controls — raising control rods, opening steam throttles, and watching neutron levels and temperatures respond on live ASCII bar gauges. It captures the essential physics of reactor startup, power operation, xenon transients, and shutdown in a way that's educational and fun to operate.

## Core Value

The reactor physics must feel real — operators should experience the challenge of going critical, managing xenon poisoning, and balancing heat production with heat removal, all through a satisfying retro terminal interface.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Point kinetics neutronics model with 6 delayed neutron groups
- [ ] Reactivity feedback (temperature/moderator coefficients)
- [ ] Minor neutron source for subcritical multiplication and startup
- [ ] Neutron detector levels (source range, intermediate range, power range)
- [ ] "Magic xenon" — Xe-135 poisoning with adjustable time scaler to accelerate half-life
- [ ] Iodine-135 / Xe-135 buildup and decay chain
- [ ] Decay heat model (ANS standard approximation or simplified)
- [ ] Two control rod groups: Group 1 (startup/full shutdown), Group 2 (partial insertion for load follow/partial shutdown)
- [ ] Rod worth curves (differential and integral)
- [ ] Simple thermal-hydraulic model: fuel temp, coolant temp, heat transfer
- [ ] Hot leg, cold leg, and average coolant temperature tracking
- [ ] Primary coolant mass flow (simplified — constant or single-speed pump)
- [ ] Steam generator: primary-to-secondary heat transfer
- [ ] Secondary side steam throttle valve — operator-controlled heat removal
- [ ] Real-time simulation with adjustable time warp (1x, 10x, 100x)
- [ ] 1970s mainframe terminal aesthetic — uppercase headers, sparse text, blinking critical values
- [ ] Live ASCII bar gauges for temperatures, neutron levels, steam parameters
- [ ] Keyboard controls for throttle open/close, rod group raise/lower
- [ ] Automated scripts: "go critical" (gentle rod withdrawal to criticality)
- [ ] Sandbox mode — free operation, explore physics
- [ ] Scenario mode — predefined missions (startup, xenon transient, emergency shutdown)

### Out of Scope

- GUI or web interface — terminal only
- Multi-loop or multi-SG modeling — single lumped SG
- Detailed fuel rod geometry — lumped fuel model
- Boron concentration control — rods only for this version
- Pressurizer modeling — primary pressure assumed constant
- Detailed turbine/condenser/feedwater — secondary is throttle-only
- Networking or multiplayer
- Git version control — not used for this project

## Context

- Pure Python project, no heavy dependencies expected (maybe `curses` or `blessed` for terminal control)
- The "magic xenon" time scaler is key — real Xe-135 has a ~9 hour half-life which is too slow for interactive play. The scaler compresses this so operators can experience xenon transients in minutes
- Two rod groups create interesting operational choices: Group 1 must be fully withdrawn for normal operation. Group 2 provides fine control and can be partially inserted
- The neutron source provides the initial count rate that lets operators observe subcritical multiplication as rods are withdrawn — essential for realistic startup
- Temperature feedback (negative moderator temperature coefficient) provides inherent stability — as the reactor heats up, reactivity decreases

## Constraints

- **Tech stack**: Python 3.10+ — no external physics engines
- **Terminal**: Must work in standard terminal emulators (Windows Terminal, iTerm2, Linux terminals)
- **No GUI**: All interaction via keyboard in terminal
- **No Git**: Project does not use version control
- **Performance**: Simulation must run smoothly at real-time with sub-second update intervals

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Python backend | User specified, good for rapid prototyping and math | — Pending |
| Point kinetics (not diffusion) | Sufficient for 0-D simulator, captures essential dynamics | — Pending |
| Magic xenon time scaler | Real xenon timescales too slow for interactive play | — Pending |
| Two rod groups (not continuous) | Creates meaningful operational choices without complexity | — Pending |
| Single lumped SG | Keeps secondary side simple — one throttle valve | — Pending |
| 1970s mainframe aesthetic | User specified — sparse, uppercase, retro feel | — Pending |
| No git | User specified — project tracked via README.md and .planning/ | — Pending |

---
*Last updated: 2026-02-21 after initialization*
