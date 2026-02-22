# Roadmap: SimLab -- Command-Line PWR Simulator

## Overview

SimLab delivers a physically-grounded pressurized water reactor simulator in four phases, ordered by the physics dependency graph. Phase 1 builds the complete reactor physics engine (neutronics, rods, thermal-hydraulics, steam generator) on a correct simulation loop. Phase 2 adds the signature transient physics (xenon, decay heat, detectors) that make the simulator educational. Phase 3 wraps everything in the 1970s mainframe terminal interface with full operator controls. Phase 4 adds automation scripts and scenario modes that turn the sandbox into a game.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Reactor Physics Engine** - Simulation loop, neutronics, control rods, thermal-hydraulics, and primary-to-secondary heat transfer
- [x] **Phase 2: Transient Physics and Instruments** - Xenon-135 dynamics, decay heat, and neutron detector instrumentation (completed 2026-02-21)
- [x] **Phase 3: Terminal Interface** - 1970s mainframe display, ASCII gauges, full keyboard controls, and steam throttle operation (completed 2026-02-21)
- [x] **Phase 4: Operations** - Go-critical automation, sandbox mode, and predefined scenario missions (completed 2026-02-22)

## Phase Details

### Phase 1: Reactor Physics Engine
**Goal**: A controllable reactor exists -- neutron population responds correctly to rod movements, temperature feedback stabilizes power, and heat flows from fuel through coolant to the steam generator
**Depends on**: Nothing (first phase)
**Requirements**: ENGN-01, ENGN-02, ENGN-03, NEUT-01, NEUT-02, NEUT-03, RODS-01, RODS-02, RODS-03, RODS-04, THML-01, THML-02, THML-03, THML-04, THML-05, STEM-01
**Success Criteria** (what must be TRUE):
  1. Withdrawing control rods from a subcritical state causes neutron population to rise through subcritical multiplication and reach criticality, verified by observing count rate increase proportional to 1/(1-keff)
  2. At steady power, a small positive reactivity insertion causes power to rise and then self-limit due to negative temperature feedback (Doppler and moderator coefficients)
  3. Opening the steam generator heat removal path causes coolant temperatures to decrease and reactor power to increase slightly via positive MTC feedback (cooling adds reactivity)
  4. Triggering a SCRAM drops all rods in 2-4 seconds and drives the reactor deeply subcritical
  5. The simulation runs smoothly in real-time with physics and display decoupled at sub-second update intervals
**Plans**: 4 plans

Plans:
- [x] 01-01-PLAN.md -- Foundation: project skeleton, data models, constants, RK4 integrator
- [x] 01-02-PLAN.md -- Control rods and reactivity summation module
- [x] 01-03-PLAN.md -- Point kinetics neutronics, thermal-hydraulics, and steam generator
- [x] 01-04-PLAN.md -- Coupled ODE integration, simulation loop, and test scenarios

### Phase 2: Transient Physics and Instruments
**Goal**: Operators experience the time-dependent phenomena that define real PWR operations -- xenon poisoning after power changes, persistent decay heat after shutdown, and instrument transitions across power ranges
**Depends on**: Phase 1
**Requirements**: XENO-01, XENO-02, XENO-03, XENO-04, DHEAT-01, DHEAT-02, DHEAT-03, NEUT-04
**Success Criteria** (what must be TRUE):
  1. After a trip from high power, xenon builds up over time to a peak exceeding equilibrium value, then decays -- and during peak xenon the reactor cannot be restarted (xenon dead time)
  2. The magic xenon time scaler compresses real xenon timescales so operators can experience a full xenon transient in minutes rather than hours
  3. After shutdown, decay heat persists proportional to prior operating history and continues heating coolant even with no fission power
  4. Neutron detectors transition through source range, intermediate range, and power range with appropriate overlap as reactor power increases from shutdown to full power
**Plans**: 2 plans

Plans:
- [x] 02-01-PLAN.md -- Data models and pure physics modules: xenon/iodine ODEs, decay heat groups, detector instrumentation, expanded constants/parameters/state
- [x] 02-02-PLAN.md -- Integration: wire xenon into reactivity, decay heat into thermal balance, expand coupled ODE system to 15 elements, test scenarios

### Phase 3: Terminal Interface
**Goal**: Operators interact with the reactor through a 1970s mainframe terminal -- reading live ASCII gauges, controlling rods and throttle via keyboard, and watching the simulation clock tick at adjustable speed
**Depends on**: Phase 2
**Requirements**: DISP-01, DISP-02, DISP-03, DISP-04, DISP-05, DISP-06, CTRL-01, CTRL-02, CTRL-03, CTRL-04, CTRL-05, STEM-02, STEM-03
**Success Criteria** (what must be TRUE):
  1. The terminal displays a retro 1970s mainframe aesthetic with uppercase headers, sparse text layout, and blinking critical values
  2. Live ASCII bar gauges update in real-time showing reactor power, fuel temperature, hot leg/cold leg/Tave temperatures, rod positions, xenon worth, and steam parameters
  3. Keyboard controls allow the operator to raise/lower each rod group independently, open/close the steam throttle, trigger a manual SCRAM, and toggle time warp between 1x/10x/100x
  4. The simulation clock and current time warp factor are visible at all times
**Plans**: 3 plans

Plans:
- [x] 03-01-PLAN.md -- Terminal display framework: gauges, layout, event log, and all visual rendering
- [x] 03-02-PLAN.md -- Keyboard controls, main loop, and entry point wiring
- [x] 03-03-PLAN.md -- Human verification checkpoint: visual and functional testing

### Phase 4: Operations
**Goal**: The simulator offers both free exploration and structured missions -- operators can practice in sandbox mode or tackle predefined scenarios with specific objectives
**Depends on**: Phase 3
**Requirements**: AUTO-01, AUTO-02, AUTO-03
**Success Criteria** (what must be TRUE):
  1. The "go critical" automated script gently withdraws rods while monitoring neutron count rate and successfully achieves criticality without operator intervention
  2. Sandbox mode allows free operation with no objectives -- the operator can explore any reactor state without failure conditions
  3. Scenario mode offers at least three predefined missions (startup to power, xenon transient management, emergency shutdown) with defined initial conditions and objectives
**Plans**: 2 plans

Plans:
- [x] 04-01-PLAN.md -- Go-critical automation state machine and scenario system with 3 predefined missions
- [x] 04-02-PLAN.md -- Integration: wire automation and scenarios into terminal app, CLI args, display, and key bindings

## Progress

**Execution Order:**
Phases execute in numeric order: 1 -> 2 -> 3 -> 4

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Reactor Physics Engine | 4/4 | Complete    | 2026-02-21 |
| 2. Transient Physics and Instruments | 2/2 | Complete    | 2026-02-21 |
| 3. Terminal Interface | 3/3 | Complete    | 2026-02-21 |
| 4. Operations | 2/2 | Complete    | 2026-02-22 |
