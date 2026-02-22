# Requirements: SimLab PWR Simulator

**Defined:** 2026-02-22
**Core Value:** The reactor physics must feel real — operators experience the challenge of going critical, managing xenon, and balancing heat production with heat removal through a retro terminal interface.

## v1.1 Requirements

Requirements for the documentation suite milestone. Each maps to roadmap phases.

### Theory Manual

- [x] **THRY-01**: Theory manual documents point kinetics model with 6 delayed neutron group parameters and full derivation from the Boltzmann transport equation
- [x] **THRY-02**: Theory manual documents reactivity feedback (fuel temperature coefficient, moderator temperature coefficient) with derivations
- [x] **THRY-03**: Theory manual documents subcritical multiplication and neutron source modeling
- [x] **THRY-04**: Theory manual documents neutron detector ranges (source, intermediate, power) and transition logic
- [x] **THRY-05**: Theory manual documents Xe-135/I-135 fission product chain with equilibrium derivations and magic time scaler
- [x] **THRY-06**: Theory manual documents decay heat model (3-group multi-exponential approximation) with derivation
- [x] **THRY-07**: Theory manual documents control rod worth curves (differential sin^2 and integral S-curve) with derivations
- [x] **THRY-08**: Theory manual documents thermal-hydraulic model: fuel temperature, coolant temperature, heat transfer coefficients
- [x] **THRY-09**: Theory manual documents primary coolant loop (hot leg, cold leg, average temp, mass flow)
- [x] **THRY-10**: Theory manual documents steam generator primary-to-secondary heat transfer model
- [x] **THRY-11**: Theory manual documents the coupled ODE system and RK4 integration approach
- [x] **THRY-12**: Theory manual documents core excess reactivity and total reactivity balance

### Developer Manual

- [x] **DEVL-01**: Developer manual provides high-level architecture overview with component diagram
- [x] **DEVL-02**: Developer manual documents each module with purpose, key classes/functions, and interfaces
- [x] **DEVL-03**: Developer manual documents data flow from physics engine through state update to terminal rendering
- [x] **DEVL-04**: Developer manual includes extension guide for adding new physics models
- [x] **DEVL-05**: Developer manual includes extension guide for adding new scenarios
- [x] **DEVL-06**: Developer manual includes extension guide for extending the terminal UI
- [x] **DEVL-07**: Developer manual includes build, install, and test instructions

### User Manual

- [x] **USER-01**: User manual provides installation and quick start guide
- [x] **USER-02**: User manual provides complete keyboard controls reference
- [x] **USER-03**: User manual explains all display elements (gauges, indicators, status fields)
- [x] **USER-04**: User manual documents sandbox mode operation
- [x] **USER-05**: User manual documents scenario mode and mission selection
- [x] **USER-06**: User manual includes detailed Scenario 1: Startup to Power walkthrough
- [x] **USER-07**: User manual includes detailed Scenario 2: Xenon Transient walkthrough
- [x] **USER-08**: User manual includes detailed Scenario 3: Emergency Shutdown walkthrough
- [x] **USER-09**: User manual documents time warp controls and behavior
- [x] **USER-10**: User manual includes troubleshooting and common issues section

### Lesson Plans

- [x] **LSSN-01**: Instructor lesson plan for Experiment 1: Cold Startup to Full Power (objectives, theory background, expected results, discussion prompts)
- [x] **LSSN-02**: Instructor lesson plan for Experiment 2: Xenon Transient & Power Recovery
- [x] **LSSN-03**: Instructor lesson plan for Experiment 3: Emergency Shutdown & Decay Heat

### Student Sheets

- [x] **STUD-01**: Student lab sheet for Experiment 1: Cold Startup to Full Power (pre-lab questions, step-by-step procedure, data tables, analysis questions, post-lab discussion)
- [x] **STUD-02**: Student lab sheet for Experiment 2: Xenon Transient & Power Recovery
- [x] **STUD-03**: Student lab sheet for Experiment 3: Emergency Shutdown & Decay Heat

## v3 Requirements

Deferred to future release (code features). Not in current roadmap.

### Reactor Systems

- **RXSYS-01**: Boron concentration control (boration/dilution)
- **RXSYS-02**: Samarium-149 fission product poisoning
- **RXSYS-03**: Pressurizer level and pressure modeling

### Operations

- **OPER-01**: Alarm/annunciator system
- **OPER-02**: Additional automated scripts (power ascension, load follow)
- **OPER-03**: Save/load reactor state

### Interface

- **INTF-01**: Historical data trending (ASCII strip charts)
- **INTF-02**: Scenario scoring and performance metrics

## Out of Scope

| Feature | Reason |
|---------|--------|
| PDF generation pipeline | Deferred — write Markdown with LaTeX math notation first, PDF toolchain later |
| Video tutorials | Text documentation sufficient for v1.1 |
| Interactive web-based docs | Markdown files readable on GitHub and in editors |
| Localization/translation | English only for now |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| THRY-01 | Phase 5 | Complete |
| THRY-02 | Phase 5 | Complete |
| THRY-03 | Phase 5 | Complete |
| THRY-04 | Phase 5 | Complete |
| THRY-05 | Phase 5 | Complete |
| THRY-06 | Phase 5 | Complete |
| THRY-07 | Phase 5 | Complete |
| THRY-08 | Phase 5 | Complete |
| THRY-09 | Phase 5 | Complete |
| THRY-10 | Phase 5 | Complete |
| THRY-11 | Phase 5 | Complete |
| THRY-12 | Phase 5 | Complete |
| DEVL-01 | Phase 6 | Complete |
| DEVL-02 | Phase 6 | Complete |
| DEVL-03 | Phase 6 | Complete |
| DEVL-04 | Phase 6 | Complete |
| DEVL-05 | Phase 6 | Complete |
| DEVL-06 | Phase 6 | Complete |
| DEVL-07 | Phase 6 | Complete |
| USER-01 | Phase 7 | Complete |
| USER-02 | Phase 7 | Complete |
| USER-03 | Phase 7 | Complete |
| USER-04 | Phase 7 | Complete |
| USER-05 | Phase 7 | Complete |
| USER-06 | Phase 7 | Complete |
| USER-07 | Phase 7 | Complete |
| USER-08 | Phase 7 | Complete |
| USER-09 | Phase 7 | Complete |
| USER-10 | Phase 7 | Complete |
| LSSN-01 | Phase 8 | Complete |
| LSSN-02 | Phase 8 | Complete |
| LSSN-03 | Phase 8 | Complete |
| STUD-01 | Phase 8 | Complete |
| STUD-02 | Phase 8 | Complete |
| STUD-03 | Phase 8 | Complete |

**Coverage:**
- v1.1 requirements: 35 total
- Mapped to phases: 35
- Unmapped: 0

---
*Requirements defined: 2026-02-22*
*Last updated: 2026-02-22 after roadmap creation*
