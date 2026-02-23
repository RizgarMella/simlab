# Requirements: SimLab v2.0 Advanced Reactor Systems

**Defined:** 2026-02-22
**Core Value:** The reactor physics must feel real -- operators experience the challenge of going critical, managing xenon, and balancing heat production with heat removal through a retro terminal interface.

## v2.0 Requirements

Requirements for v2.0 release. Each maps to roadmap phases.

### Reactor Physics

- [x] **PHYS-01**: Operator can command boration (add boron to primary coolant) to insert negative reactivity at a configurable rate
- [x] **PHYS-02**: Operator can command dilution (remove boron from primary coolant) to insert positive reactivity at a configurable rate
- [x] **PHYS-03**: Boron concentration contributes to total reactivity proportional to ppm with configurable worth coefficient
- [x] **PHYS-04**: Samarium-149 and Promethium-149 concentrations evolve via Bateman equations coupled to neutron population
- [x] **PHYS-05**: Samarium-149 equilibrium worth is independent of power level (unlike xenon)
- [x] **PHYS-06**: Samarium-149 builds up monotonically after shutdown (no peak-then-decay like xenon)
- [x] **PHYS-07**: Samarium dynamics use a configurable magic time scaler (like xenon) to compress 500-hour equilibrium to interactive timescales

### Plant Systems

- [x] **PLNT-01**: Pressurizer pressure tracks average coolant temperature through a linear coefficient
- [x] **PLNT-02**: Operator can toggle pressurizer heaters on/off to raise system pressure
- [x] **PLNT-03**: Operator can toggle pressurizer spray on/off to lower system pressure
- [x] **PLNT-04**: Pressurizer level tracks coolant thermal expansion/contraction

### Monitoring

- [x] **ALRM-01**: Alarm system monitors reactor state against configurable threshold setpoints with hysteresis deadbands
- [x] **ALRM-02**: Alarms display in a dedicated terminal panel with color-coded severity (WARNING/ALARM)
- [x] **ALRM-03**: Alarms are pure observers -- they never modify reactor state
- [x] **ALRM-04**: Operator can acknowledge active alarms

### Automation

- [x] **AUTO-01**: Operator can initiate power ascension automation to ramp reactor to a target power level
- [x] **AUTO-02**: Operator can initiate load follow to adjust power to a target percentage via rods and throttle
- [x] **AUTO-03**: AutomationManager enforces mutual exclusion (only one automation script active at a time)
- [x] **AUTO-04**: Operator can abort any active automation at any time

### Evaluation

- [x] **EVAL-01**: Each scenario mission tracks multi-metric performance scores during execution
- [x] **EVAL-02**: Score summary displays per-category and total scores on scenario completion
- [x] **EVAL-03**: All 3 existing scenarios (Startup, Xenon Transient, Emergency Shutdown) have scoring criteria

### Persistence

- [x] **PERS-01**: Operator can save complete reactor state to a JSON file
- [x] **PERS-02**: Operator can load a saved state file to restore the simulation exactly
- [x] **PERS-03**: Save file includes version field for forward compatibility

### Configuration

- [x] **CONF-01**: CLI flag `--v1` starts simulator with all v2 physics disabled (identical to v1.0 behavior)
- [x] **CONF-02**: Per-feature flags (`--no-boron`, `--no-samarium`, etc.) allow granular control
- [x] **CONF-03**: Feature toggle uses coefficient zeroing at initialization, not runtime branching

### Documentation

- [x] **DOCS-01**: Theory manual updated with boron, samarium, and pressurizer physics derivations
- [x] **DOCS-02**: Developer manual updated with new modules, state vector layout, and extension patterns
- [x] **DOCS-03**: User manual updated with new controls, displays, and feature walkthroughs
- [x] **DOCS-04**: Lab curriculum updated or extended with new experiments leveraging v2 features

## Future Requirements

Deferred to future release. Tracked but not in current roadmap.

### Advanced Automation

- **AUTO-05**: Load follow automation with automatic boron compensation for xenon during power maneuvers
- **AUTO-06**: Automatic boron planning algorithm for full load-follow profiles

### Advanced Protection

- **PROT-01**: Separate ProtectionSystem for automatic reactor trips on safety setpoints (independent from alarm system)

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| GUI or web interface | Terminal only -- retro aesthetic is the point |
| Full CVCS piping model (VCT, demineralizers, letdown) | Enormous complexity, zero operator-facing benefit. Rate-based model captures the right dynamics. |
| Two-phase pressurizer thermodynamics | Requires steam tables. Simplified model captures operator-facing behavior. |
| Automatic reactor trip on alarm setpoints | Couples safety into alarm system. If needed later, separate ProtectionSystem. |
| PORV/safety valve automatic actuation | Students can't learn pressure management if system manages itself. |
| Axial xenon oscillations | Incompatible with point kinetics. Graduate-level topic. |
| Real-time boron mixing transient | Requires finite-volume methods. Instant homogeneous mixing is standard for training simulators. |
| Multiple save slots with naming | Over-engineering. Single timestamped saves + `--load FILE` sufficient. |
| Scenario editor / custom builder | `ScenarioDefinition` base class IS the editor. Code as configuration. |
| Boron-MTC coupling | Second-order effect omitted for pedagogical clarity. Boron reactivity independent of temperature. |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| PHYS-01 | Phase 9 | Complete |
| PHYS-02 | Phase 9 | Complete |
| PHYS-03 | Phase 9 | Complete |
| PHYS-04 | Phase 9 | Complete |
| PHYS-05 | Phase 9 | Complete |
| PHYS-06 | Phase 9 | Complete |
| PHYS-07 | Phase 9 | Complete |
| CONF-01 | Phase 9 | Complete |
| CONF-02 | Phase 9 | Complete |
| CONF-03 | Phase 9 | Complete |
| PLNT-01 | Phase 10 | Complete |
| PLNT-02 | Phase 10 | Complete |
| PLNT-03 | Phase 10 | Complete |
| PLNT-04 | Phase 10 | Complete |
| ALRM-01 | Phase 10 | Complete |
| ALRM-02 | Phase 10 | Complete |
| ALRM-03 | Phase 10 | Complete |
| ALRM-04 | Phase 10 | Complete |
| AUTO-01 | Phase 11 | Complete |
| AUTO-02 | Phase 11 | Complete |
| AUTO-03 | Phase 11 | Complete |
| AUTO-04 | Phase 11 | Complete |
| EVAL-01 | Phase 11 | Complete |
| EVAL-02 | Phase 11 | Complete |
| EVAL-03 | Phase 11 | Complete |
| PERS-01 | Phase 12 | Complete |
| PERS-02 | Phase 12 | Complete |
| PERS-03 | Phase 12 | Complete |
| DOCS-01 | Phase 13 | Complete |
| DOCS-02 | Phase 13 | Complete |
| DOCS-03 | Phase 13 | Complete |
| DOCS-04 | Phase 13 | Complete |

**Coverage:**
- v2.0 requirements: 32 total
- Mapped to phases: 32
- Unmapped: 0

---
*Requirements defined: 2026-02-22*
*Last updated: 2026-02-22 after roadmap creation*
