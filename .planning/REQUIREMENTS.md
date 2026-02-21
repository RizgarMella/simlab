# Requirements: SimLab -- Command-Line PWR Simulator

**Defined:** 2026-02-21
**Core Value:** The reactor physics must feel real -- operators experience the challenge of going critical, managing xenon, and balancing heat production with heat removal through a retro terminal interface.

## v1 Requirements

Requirements for initial release. Each maps to roadmap phases.

### Neutronics

- [x] **NEUT-01**: Point kinetics model with 6 delayed neutron precursor groups solving coupled ODEs
- [x] **NEUT-02**: Minor neutron source term enabling subcritical multiplication during startup
- [x] **NEUT-03**: Reactivity calculated as sum of rod worth, temperature feedback, and xenon contributions
- [x] **NEUT-04**: Neutron detector instruments -- source range, intermediate range, power range with appropriate overlap and transitions

### Control Rods

- [x] **RODS-01**: Two control rod groups -- Group 1 (startup/full shutdown) and Group 2 (partial insertion for load follow)
- [x] **RODS-02**: Nonlinear differential rod worth curves (bell-shaped, peaking near core midplane)
- [x] **RODS-03**: Discrete rod stepping (not continuous) at realistic step rate
- [x] **RODS-04**: Reactor trip (SCRAM) -- all rods drop by gravity in ~2-4 seconds

### Xenon

- [x] **XENO-01**: I-135 / Xe-135 coupled ODE chain (production, decay, neutron absorption burnup)
- [x] **XENO-02**: "Magic xenon" adjustable time scaler that compresses Xe/I half-lives for interactive play
- [x] **XENO-03**: Xenon buildup after power reduction and xenon burnout after power increase
- [x] **XENO-04**: Xenon dead time -- reactor cannot restart for a period after trip from high power

### Thermal-Hydraulics

- [x] **THML-01**: Lumped fuel temperature model with heat generation and fuel-to-coolant transfer
- [x] **THML-02**: Primary coolant loop with hot leg, cold leg, and average temperature (Tave)
- [x] **THML-03**: Negative Moderator Temperature Coefficient (MTC) feedback on reactivity
- [x] **THML-04**: Negative Doppler/Fuel Temperature Coefficient (FTC) feedback on reactivity
- [x] **THML-05**: Primary coolant mass flow (simplified constant-speed pump)

### Steam Generator

- [x] **STEM-01**: Primary-to-secondary heat transfer model (lumped steam generator)
- [x] **STEM-02**: Operator-controlled steam throttle valve -- opening increases heat removal
- [x] **STEM-03**: Secondary side steam temperature indication

### Decay Heat

- [x] **DHEAT-01**: Decay heat model using multi-exponential approximation (3-5 groups)
- [x] **DHEAT-02**: Decay heat persists after shutdown proportional to prior operating history
- [x] **DHEAT-03**: Decay heat contributes to thermal-hydraulic energy balance

### Display

- [x] **DISP-01**: 1970s mainframe terminal aesthetic -- uppercase headers, sparse text
- [x] **DISP-02**: Live ASCII bar gauges for reactor power, temperatures, rod positions, xenon worth
- [x] **DISP-03**: Hot leg, cold leg, and Tave temperature display
- [x] **DISP-04**: Neutron detector level readout (source/intermediate/power range)
- [x] **DISP-05**: Steam temperature and throttle position display
- [x] **DISP-06**: Time display showing simulation clock and time warp factor

### Controls

- [x] **CTRL-01**: Keyboard controls for Rod Group 1 raise/lower
- [x] **CTRL-02**: Keyboard controls for Rod Group 2 raise/lower
- [x] **CTRL-03**: Keyboard controls for steam throttle open/close
- [x] **CTRL-04**: Time warp toggle (1x / 10x / 100x)
- [x] **CTRL-05**: Manual SCRAM key

### Automation & Scenarios

- [x] **AUTO-01**: "Go critical" automated script -- gently withdraws rods monitoring neutron count rate until criticality achieved
- [x] **AUTO-02**: Sandbox mode -- free operation with no objectives
- [x] **AUTO-03**: Scenario mode -- predefined missions (startup to power, xenon transient, emergency shutdown)

### Simulation Engine

- [x] **ENGN-01**: Fixed-timestep simulation loop with physics decoupled from display refresh
- [x] **ENGN-02**: Real-time operation at 1x with smooth physics at sub-second intervals
- [x] **ENGN-03**: Time warp implemented as additional physics steps per frame (not larger dt)

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

### Chemistry

- **CHEM-01**: Boron concentration control (boration/dilution for reactivity management)
- **CHEM-02**: CVCS simplified flow model for boron changes

### Instruments

- **INST-01**: Samarium-149 fission product poisoning
- **INST-02**: Alarm/annunciator system with threshold-based warnings
- **INST-03**: Historical data trending with ASCII strip charts

### Advanced

- **ADVN-01**: Pressurizer level and pressure modeling
- **ADVN-02**: Additional automated scripts (power ascension, load follow)
- **ADVN-03**: Scenario scoring and performance metrics
- **ADVN-04**: Save/load reactor state

## Out of Scope

| Feature | Reason |
|---------|--------|
| Multi-dimensional neutronics | Point kinetics sufficient; spatial models add enormous complexity |
| Detailed fuel pin thermal model | Lumped fuel temp captures FTC without radial profile complexity |
| Full NSSS piping | Only model components that affect reactivity and power |
| Containment modeling | Beyond scope of operational simulator |
| Electrical systems | Irrelevant to reactor physics education |
| Boron control (v1) | Rods-only simplifies v1; boron adds CVCS complexity -- deferred to v2 |
| Pressurizer (v1) | Primary pressure assumed constant for v1 |
| Full secondary loop | Single throttle valve sufficient for heat removal control |
| Accident/severe accident | Would require RELAP-class thermal-hydraulic codes |
| GUI or web interface | Terminal only -- retro aesthetic is the point |
| Multi-group energy spectrum | One-group parameters sufficient for point kinetics |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| ENGN-01 | Phase 1 | Complete |
| ENGN-02 | Phase 1 | Complete |
| ENGN-03 | Phase 1 | Complete |
| NEUT-01 | Phase 1 | Complete |
| NEUT-02 | Phase 1 | Complete |
| NEUT-03 | Phase 1 | Complete |
| RODS-01 | Phase 1 | Complete |
| RODS-02 | Phase 1 | Complete |
| RODS-03 | Phase 1 | Complete |
| RODS-04 | Phase 1 | Complete |
| THML-01 | Phase 1 | Complete |
| THML-02 | Phase 1 | Complete |
| THML-03 | Phase 1 | Complete |
| THML-04 | Phase 1 | Complete |
| THML-05 | Phase 1 | Complete |
| STEM-01 | Phase 1 | Complete |
| XENO-01 | Phase 2 | Complete |
| XENO-02 | Phase 2 | Complete |
| XENO-03 | Phase 2 | Complete |
| XENO-04 | Phase 2 | Complete |
| DHEAT-01 | Phase 2 | Complete |
| DHEAT-02 | Phase 2 | Complete |
| DHEAT-03 | Phase 2 | Complete |
| NEUT-04 | Phase 2 | Complete |
| DISP-01 | Phase 3 | Complete |
| DISP-02 | Phase 3 | Complete |
| DISP-03 | Phase 3 | Complete |
| DISP-04 | Phase 3 | Complete |
| DISP-05 | Phase 3 | Complete |
| DISP-06 | Phase 3 | Complete |
| CTRL-01 | Phase 3 | Complete |
| CTRL-02 | Phase 3 | Complete |
| CTRL-03 | Phase 3 | Complete |
| CTRL-04 | Phase 3 | Complete |
| CTRL-05 | Phase 3 | Complete |
| STEM-02 | Phase 3 | Complete |
| STEM-03 | Phase 3 | Complete |
| AUTO-01 | Phase 4 | Complete |
| AUTO-02 | Phase 4 | Complete |
| AUTO-03 | Phase 4 | Complete |

**Coverage:**
- v1 requirements: 40 total
- Mapped to phases: 40
- Unmapped: 0

---
*Requirements defined: 2026-02-21*
*Last updated: 2026-02-21 after roadmap creation*
