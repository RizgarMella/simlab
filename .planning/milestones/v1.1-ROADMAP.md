# Roadmap: SimLab -- Command-Line PWR Simulator

## Milestones

- ✅ **v1.0 SimLab PWR Simulator** — Phases 1-4 (shipped 2026-02-22)
- 🚧 **v1.1 Documentation Suite** — Phases 5-8 (in progress)

## Phases

<details>
<summary>✅ v1.0 SimLab PWR Simulator (Phases 1-4) — SHIPPED 2026-02-22</summary>

- [x] Phase 1: Reactor Physics Engine (4/4 plans) — completed 2026-02-21
- [x] Phase 2: Transient Physics and Instruments (2/2 plans) — completed 2026-02-21
- [x] Phase 3: Terminal Interface (3/3 plans) — completed 2026-02-21
- [x] Phase 4: Operations (2/2 plans) — completed 2026-02-22

Full details: .planning/milestones/v1.0-ROADMAP.md

</details>

### 🚧 v1.1 Documentation Suite (In Progress)

**Milestone Goal:** Produce a complete documentation suite -- theory manual with full derivations, developer guide, user manual, and structured lesson plans with student lab sheets for 3 reactor experiments.

- [x] **Phase 5: Theory Manual** - Full physics derivations for all reactor models
- [ ] **Phase 6: Developer Manual** - Architecture, module walkthrough, and extension guides
- [ ] **Phase 7: User Manual** - Installation, controls, displays, modes, and scenario walkthroughs
- [ ] **Phase 8: Lesson Plans and Student Sheets** - Instructor guides and student lab sheets for 3 experiments

## Phase Details

### Phase 5: Theory Manual
**Goal**: Readers can understand the complete mathematical basis of every physics model in the simulator
**Depends on**: Phase 4 (v1.0 code complete)
**Requirements**: THRY-01, THRY-02, THRY-03, THRY-04, THRY-05, THRY-06, THRY-07, THRY-08, THRY-09, THRY-10, THRY-11, THRY-12
**Success Criteria** (what must be TRUE):
  1. Theory manual contains full derivation of point kinetics equations from the neutron transport equation, including all 6 delayed neutron group parameters
  2. Theory manual derives every reactivity feedback mechanism (FTC, MTC), fission product chain (Xe-135/I-135 with equilibrium), and decay heat model used in the simulator
  3. Theory manual derives all thermal-hydraulic equations (fuel temp, coolant temp, heat transfer, SG model) and the control rod worth curves
  4. Theory manual documents the complete coupled ODE system, RK4 integration approach, and total reactivity balance
  5. All equations use LaTeX math notation and are traceable to specific code implementations
**Plans**: 3 plans

Plans:
- [x] 05-01-PLAN.md — Foundational chapters: Introduction, Point Kinetics, Reactivity Feedback, Subcritical Multiplication, Reactivity Balance
- [x] 05-02-PLAN.md — Transient physics chapters: Neutron Detectors, Xenon/Iodine, Decay Heat, Control Rods
- [x] 05-03-PLAN.md — Thermal-hydraulics chapters: Fuel Temperature, Coolant Loop, Steam Generator, Coupled ODE System & RK4

### Phase 6: Developer Manual
**Goal**: A developer can understand the codebase architecture, trace data flow, and extend the simulator with new models, scenarios, or UI elements
**Depends on**: Phase 5
**Requirements**: DEVL-01, DEVL-02, DEVL-03, DEVL-04, DEVL-05, DEVL-06, DEVL-07
**Success Criteria** (what must be TRUE):
  1. Developer manual contains a high-level architecture overview with component diagram showing the relationship between engine, physics, models, terminal, automation, and scenarios packages
  2. Developer manual documents every module with its purpose, key classes/functions, interfaces, and the data flow from physics engine through state update to terminal rendering
  3. Developer manual provides step-by-step extension guides for adding new physics models, new scenarios, and new terminal UI elements
  4. Developer manual includes working build, install, and test instructions
**Plans**: 2 plans

Plans:
- [x] 06-01-PLAN.md — Architecture overview, module reference, data flow, and build/install/test instructions
- [ ] 06-02-PLAN.md — Extension guides for adding physics models, scenarios, and terminal UI elements

### Phase 7: User Manual
**Goal**: A new user can install the simulator, learn all controls and displays, and successfully complete every scenario mission
**Depends on**: Phase 5
**Requirements**: USER-01, USER-02, USER-03, USER-04, USER-05, USER-06, USER-07, USER-08, USER-09, USER-10
**Success Criteria** (what must be TRUE):
  1. User manual provides installation instructions and a quick start guide that gets a new user running the simulator within minutes
  2. User manual contains a complete keyboard controls reference and explains every display element (gauges, indicators, status fields)
  3. User manual documents sandbox mode, scenario mode, time warp controls, and mode selection
  4. User manual includes detailed step-by-step walkthroughs for all three scenarios (Startup to Power, Xenon Transient, Emergency Shutdown) with expected behaviors at each step
  5. User manual includes a troubleshooting section covering common issues
**Plans**: 3 plans

Plans:
- [x] 07-01-PLAN.md — Installation, quick start, keyboard controls reference, display elements reference, operating modes
- [x] 07-02-PLAN.md — Scenario walkthroughs (Startup to Power, Xenon Transient, Emergency Shutdown) and troubleshooting
- [ ] 07-03-PLAN.md — Gap closure: add cross-reference hyperlink from modes chapter to controls reference

### Phase 8: Lesson Plans and Student Sheets
**Goal**: An instructor can run three complete reactor lab experiments using the simulator, and students can follow structured lab sheets with pre-lab, procedure, data collection, and analysis
**Depends on**: Phase 5, Phase 7
**Requirements**: LSSN-01, LSSN-02, LSSN-03, STUD-01, STUD-02, STUD-03
**Success Criteria** (what must be TRUE):
  1. Each of the 3 instructor lesson plans contains learning objectives, theory background, expected results, and discussion prompts tailored to the experiment
  2. Each of the 3 student lab sheets contains pre-lab questions, step-by-step procedures, data recording tables, analysis questions, and post-lab discussion prompts
  3. Lesson plans and student sheets are paired per experiment (Startup to Power, Xenon Transient, Emergency Shutdown) and reference the correct simulator controls and modes from the User Manual
**Plans**: 3 plans

Plans:
- [x] 08-01-PLAN.md — Lessons index, Experiment 1 instructor lesson plan and student lab sheet (Startup to Power)
- [ ] 08-02-PLAN.md — Experiment 2 instructor lesson plan and student lab sheet (Xenon Transient)
- [ ] 08-03-PLAN.md — Experiment 3 instructor lesson plan and student lab sheet (Emergency Shutdown)

## Progress

**Execution Order:**
Phases execute in numeric order: 5 -> 6 -> 7 -> 8

| Phase | Milestone | Plans Complete | Status | Completed |
|-------|-----------|----------------|--------|-----------|
| 1. Reactor Physics Engine | v1.0 | 4/4 | Complete | 2026-02-21 |
| 2. Transient Physics and Instruments | v1.0 | 2/2 | Complete | 2026-02-21 |
| 3. Terminal Interface | v1.0 | 3/3 | Complete | 2026-02-21 |
| 4. Operations | v1.0 | 2/2 | Complete | 2026-02-22 |
| 5. Theory Manual | v1.1 | Complete    | 2026-02-22 | 2026-02-22 |
| 6. Developer Manual | v1.1 | 1/2 | In progress | - |
| 7. User Manual | v1.1 | 2/3 | In progress | - |
| 8. Lesson Plans and Student Sheets | v1.1 | 1/3 | In progress | - |
