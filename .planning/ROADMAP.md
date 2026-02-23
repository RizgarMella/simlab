# Roadmap: SimLab -- Command-Line PWR Simulator

## Milestones

- ✅ **v1.0 SimLab PWR Simulator** — Phases 1-4 (shipped 2026-02-22)
- ✅ **v1.1 Documentation Suite** — Phases 5-8 (shipped 2026-02-22)
- 🚧 **v2.0 Advanced Reactor Systems** — Phases 9-13 (in progress)

## Phases

<details>
<summary>✅ v1.0 SimLab PWR Simulator (Phases 1-4) — SHIPPED 2026-02-22</summary>

- [x] Phase 1: Reactor Physics Engine (4/4 plans) — completed 2026-02-21
- [x] Phase 2: Transient Physics and Instruments (2/2 plans) — completed 2026-02-21
- [x] Phase 3: Terminal Interface (3/3 plans) — completed 2026-02-21
- [x] Phase 4: Operations (2/2 plans) — completed 2026-02-22

Full details: .planning/milestones/v1.0-ROADMAP.md

</details>

<details>
<summary>✅ v1.1 Documentation Suite (Phases 5-8) — SHIPPED 2026-02-22</summary>

- [x] Phase 5: Theory Manual (3/3 plans) — completed 2026-02-22
- [x] Phase 6: Developer Manual (2/2 plans) — completed 2026-02-22
- [x] Phase 7: User Manual (3/3 plans) — completed 2026-02-22
- [x] Phase 8: Lesson Plans and Student Sheets (3/3 plans) — completed 2026-02-22

Full details: .planning/milestones/v1.1-ROADMAP.md

</details>

### 🚧 v2.0 Advanced Reactor Systems (In Progress)

**Milestone Goal:** Deepen the reactor model with boron, samarium, and pressurizer physics; add operator tools (alarms, scoring, save/load, automation); provide a config toggle to revert to v1 behavior; update all documentation for v2 changes.

- [ ] **Phase 9: Reactor Physics and Feature Toggle** - Samarium-149/boron reactivity control with ODE expansion (15->17) and SimConfig coefficient-zeroing toggle
- [x] **Phase 10: Plant Systems and Monitoring** - Pressurizer pressure/level modeling with heater/spray controls, alarm/annunciator system with hysteresis deadbands, and display layout redesign (completed 2026-02-23)
- [x] **Phase 11: Automation and Evaluation** - Power ascension and load follow automation scripts with AutomationManager mutual exclusion, plus multi-metric scenario scoring for all 3 missions (completed 2026-02-23)
- [x] **Phase 12: Persistence** - Save/load complete reactor state to JSON with version migration, plus feature toggle regression testing (completed 2026-02-23)
- [x] **Phase 13: Documentation Update** - Theory, developer, user manuals, and lab curriculum updated for all v2 features

## Phase Details

### Phase 9: Reactor Physics and Feature Toggle
**Goal**: Operators can control boron concentration and observe samarium-149 poisoning dynamics, with a CLI flag to disable all v2 physics for v1-compatible behavior
**Depends on**: Phase 8 (v1.1 complete)
**Requirements**: PHYS-01, PHYS-02, PHYS-03, PHYS-04, PHYS-05, PHYS-06, PHYS-07, CONF-01, CONF-02, CONF-03
**Success Criteria** (what must be TRUE):
  1. Operator can command boration and dilution to change boron ppm, and boron concentration visibly affects total reactivity and equilibrium power
  2. Samarium-149 and Promethium-149 evolve correctly: equilibrium worth is power-independent, and samarium builds monotonically after shutdown (never decays)
  3. Running with `--v1` flag produces a simulator with no boron controls and no samarium dynamics -- identical to v1.0 physics behavior
  4. Per-feature flags (`--no-boron`, `--no-samarium`) allow granular control, and feature toggle works through coefficient zeroing with zero runtime branching
  5. Simulator starts in stable equilibrium at any power level with new reactivity terms (total reactivity sums to near zero at initialization)
**Plans**: 4 plans
Plans:
- [ ] 09-01-PLAN.md — Samarium-149 physics module and ODE vector expansion (15->17)
- [ ] 09-02-PLAN.md — Boron reactivity control, operator commands, and terminal display
- [ ] 09-03-PLAN.md — SimConfig feature toggle with CLI flags and coefficient zeroing
- [ ] 09-04-PLAN.md — Gap closure: equilibrium boron computation in initialize_at_power

### Phase 10: Plant Systems and Monitoring
**Goal**: Operators can manage pressurizer pressure and level via heater/spray controls and receive color-coded alarm notifications for off-normal reactor conditions
**Depends on**: Phase 9
**Requirements**: PLNT-01, PLNT-02, PLNT-03, PLNT-04, ALRM-01, ALRM-02, ALRM-03, ALRM-04
**Success Criteria** (what must be TRUE):
  1. Pressurizer pressure tracks average coolant temperature and responds to operator heater/spray commands with observable first-order dynamics
  2. Pressurizer level tracks coolant thermal expansion/contraction and changes visibly during power transients
  3. Alarms trigger with color-coded severity (WARNING/ALARM) when reactor parameters exceed configurable thresholds, and do not flood during normal operational transients (fewer than 3 simultaneous during standard scenarios)
  4. Operator can acknowledge active alarms, and the alarm system never modifies reactor state (pure observer)
  5. Terminal display accommodates all new parameters in a redesigned SYSTEMS panel without overflow on an 80x32 terminal
**Plans**: 3 plans
Plans:
- [ ] 10-01-PLAN.md — Pressurizer physics module, Simulator integration, and feature toggle
- [ ] 10-02-PLAN.md — Alarm system module with configurable thresholds and pure observer pattern
- [ ] 10-03-PLAN.md — Terminal display expansion, key bindings, and alarm system wiring

### Phase 11: Automation and Evaluation
**Goal**: Operators can automate power ascension and load-follow maneuvers, and receive multi-metric performance scores after completing scenario missions
**Depends on**: Phase 10
**Requirements**: AUTO-01, AUTO-02, AUTO-03, AUTO-04, EVAL-01, EVAL-02, EVAL-03
**Success Criteria** (what must be TRUE):
  1. Operator can initiate power ascension automation that ramps reactor to a target power level using rods and throttle
  2. Operator can initiate load follow automation to adjust power to a target percentage, and only one automation script can be active at a time
  3. Operator can abort any active automation at any time via manual input
  4. Each of the 3 existing scenarios (Startup, Xenon Transient, Emergency Shutdown) tracks and displays per-category and total performance scores on completion
**Plans**: 3 plans
Plans:
- [ ] 11-01-PLAN.md — AutomationManager, PowerAscensionAutomaton, and LoadFollowAutomaton
- [ ] 11-02-PLAN.md — Scoring framework and per-scenario scorers for all 3 missions
- [ ] 11-03-PLAN.md — Terminal UI integration: automation keys, manager wiring, score display

### Phase 12: Persistence
**Goal**: Operators can save and resume simulation sessions, and the feature toggle is verified to produce v1-identical physics behavior
**Depends on**: Phase 11
**Requirements**: PERS-01, PERS-02, PERS-03
**Success Criteria** (what must be TRUE):
  1. Operator can save complete reactor state (ODE vector, rod positions, boron, pressurizer, config flags) to a JSON file with a single keypress
  2. Operator can load a saved state file via CLI flag and resume simulation exactly where they left off -- all physics values match the save
  3. Save files include a version field and loading a v1-era save into v2 initializes new fields to sensible defaults
**Plans**: 2 plans
Plans:
- [x] 12-01-PLAN.md — Core persistence module (save_state, load_from_file, migrate_save) and Simulator.restore_state()
- [ ] 12-02-PLAN.md — CLI --load flag, F5 save keybind, and terminal app wiring

### Phase 13: Documentation Update
**Goal**: All project documentation accurately reflects v2.0 features, controls, physics models, and architecture
**Depends on**: Phase 12
**Requirements**: DOCS-01, DOCS-02, DOCS-03, DOCS-04
**Success Criteria** (what must be TRUE):
  1. Theory manual contains full derivations for boron reactivity control, samarium-149 Bateman equations, and simplified pressurizer model
  2. Developer manual documents the expanded state vector (17 elements), new modules (samarium, pressurizer, alarms, persistence, automation manager), SimConfig toggle architecture, and the three integration patterns (ODE extension, auxiliary state, read-only observer)
  3. User manual documents all new key bindings, pressurizer and alarm displays, save/load workflow, v1 mode, and automation commands
  4. Lab curriculum includes at least one new or updated experiment leveraging v2 features (boron dilution, load follow, or pressurizer management)
**Plans**: 5 plans
Plans:
- [x] 13-01-PLAN.md — Theory manual: extend existing chapters (boron in ch 3, samarium in ch 6, reactivity balance in ch 12, ODE extension in ch 13, README)
- [x] 13-02-PLAN.md — Theory manual: new chapters 14 (pressurizer model) and 15 (alarm hysteresis)
- [x] 13-03-PLAN.md — Developer manual: architecture, module reference, data flow, extending-physics updates
- [x] 13-04-PLAN.md — User manual: controls, display, modes, CLI flags, and new automation chapter
- [x] 13-05-PLAN.md — Lab curriculum: new Experiment 4 (boron dilution) instructor + student sheets

## Progress

**Execution Order:**
Phases execute in numeric order: 9 -> 10 -> 11 -> 12 -> 13

| Phase | Milestone | Plans Complete | Status | Completed |
|-------|-----------|----------------|--------|-----------|
| 1. Reactor Physics Engine | v1.0 | 4/4 | Complete | 2026-02-21 |
| 2. Transient Physics and Instruments | v1.0 | 2/2 | Complete | 2026-02-21 |
| 3. Terminal Interface | v1.0 | 3/3 | Complete | 2026-02-21 |
| 4. Operations | v1.0 | 2/2 | Complete | 2026-02-22 |
| 5. Theory Manual | v1.1 | 3/3 | Complete | 2026-02-22 |
| 6. Developer Manual | v1.1 | 2/2 | Complete | 2026-02-22 |
| 7. User Manual | v1.1 | 3/3 | Complete | 2026-02-22 |
| 8. Lesson Plans and Student Sheets | v1.1 | 3/3 | Complete | 2026-02-22 |
| 9. Reactor Physics and Feature Toggle | 1/3 | In Progress|  | - |
| 10. Plant Systems and Monitoring | 3/3 | Complete    | 2026-02-23 | - |
| 11. Automation and Evaluation | 3/3 | Complete    | 2026-02-23 | - |
| 12. Persistence | 2/2 | Complete    | 2026-02-23 | - |
| 13. Documentation Update | 5/5 | Complete    | 2026-02-23 | - |
