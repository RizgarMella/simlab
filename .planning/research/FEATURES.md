# FEATURES.md -- PWR Reactor Simulator Feature Research

**Research Type:** Project Research -- Features Dimension
**Question:** What features do PWR reactor simulators typically have? What physics must be modeled for a credible simplified simulator? What's table stakes for the educational/game experience?
**Date:** 2026-02-21

---

## Executive Summary

A credible command-line PWR reactor simulator needs to model the physics that make a pressurized water reactor *feel* different from a generic power plant. The defining characteristics are: slow neutron kinetics with delayed neutron groups, xenon poisoning dynamics, negative temperature coefficients creating thermal feedback, decay heat that persists after shutdown, and control rod worth that varies nonlinearly with position. These create emergent gameplay where the reactor "fights back" against naive operator actions -- the hallmark of a good reactor sim.

Below, features are categorized as **Table Stakes** (must-have for credibility), **Differentiators** (competitive advantage / cool factor), and **Anti-Features** (deliberately excluded to keep the simulation simplified and fun).

---

## 1. TABLE STAKES (Must-Have or the Simulation Feels Wrong)

These are the features without which the simulator would feel like a thermostat, not a reactor.

### 1.1 Point Kinetics Neutron Model
- **What:** Simplified reactor kinetics using the point kinetics equations -- treats the entire core as a single spatial point, tracking neutron population and delayed neutron precursor concentrations over time.
- **Why Table Stakes:** This is the minimum viable physics for credible reactor power response. Without it, power changes are instantaneous and boring. With it, you get the characteristic sluggish power response, period-based power changes, and prompt-jump behavior.
- **Complexity:** Medium. Requires solving a system of ODEs (1 neutron population equation + 6 delayed neutron precursor group equations). Standard Runge-Kutta or implicit Euler integration. Well-documented in every nuclear engineering textbook.
- **Key Parameters:** Neutron generation time (~20 microseconds for PWR), delayed neutron fraction (beta ~0.0065 for U-235), 6 precursor group decay constants and yield fractions.
- **Dependencies:** None -- this is the foundation everything else builds on.

### 1.2 Reactivity and Control Rod Mechanics
- **What:** Control rods insert negative reactivity; withdrawal adds positive reactivity. Rod worth varies with insertion depth (differential rod worth curve -- typically a bell-shaped curve peaking near the middle of the core).
- **Why Table Stakes:** Control rods are the primary operator interface with the reactor. If they behave linearly and instantaneously, the experience is flat. The nonlinear worth curve creates a real skill element -- the same rod movement has very different effects depending on current rod position.
- **Complexity:** Low-Medium. A lookup table or analytical function for integral/differential rod worth. Rod motion modeled as constant-speed stepping (e.g., 48 steps/minute for a typical CDRM).
- **Key Parameters:** Total rod worth (~5000-8000 pcm for a rod bank), rod speed (typically 8-12 inches/min or 48-72 steps/min), number of steps (typically 228 steps full travel).
- **Dependencies:** Point kinetics (1.1) -- rod movement feeds reactivity into the kinetics equations.

### 1.3 Reactivity Feedback -- Moderator Temperature Coefficient (MTC)
- **What:** As coolant temperature rises, water density decreases, reducing neutron moderation, adding negative reactivity. This is the dominant self-regulating feedback mechanism in a PWR.
- **Why Table Stakes:** MTC is the reason PWRs are inherently stable. Without it, the reactor has no self-regulation and the sim becomes an unstable, frustrating experience. With it, the reactor naturally resists power changes -- creating the satisfying "push and settle" dynamic operators experience.
- **Complexity:** Low. A linear or piecewise-linear coefficient (typically -5 to -50 pcm/degF depending on boron concentration and burnup). Multiply temperature change by coefficient, feed into reactivity.
- **Key Parameters:** MTC value (varies: around -5 pcm/degF at BOL with high boron, to -40 pcm/degF at EOL with low boron). For a simplified sim, a constant -20 pcm/degF is a reasonable starting point.
- **Dependencies:** Point kinetics (1.1), thermal-hydraulics model (1.5).

### 1.4 Reactivity Feedback -- Doppler/Fuel Temperature Coefficient (FTC)
- **What:** As fuel temperature rises, U-238 resonance absorption broadens (Doppler broadening), capturing more neutrons and adding negative reactivity. This is the fastest-acting feedback mechanism.
- **Complexity:** Low. Typically modeled as proportional to sqrt(T_fuel) or as a linear coefficient (roughly -1 to -3 pcm/degF). Acts much faster than MTC because fuel temperature responds in milliseconds vs. seconds for coolant.
- **Why Table Stakes:** Provides prompt negative feedback that prevents power excursions. Without it, rapid rod withdrawals would cause unrealistic power spikes.
- **Key Parameters:** FTC (typically -1.5 pcm/degF). Fuel temperature time constant (~1-5 seconds for heat transfer from fuel pellet to coolant).
- **Dependencies:** Point kinetics (1.1), fuel heat transfer model (part of 1.5).

### 1.5 Simplified Thermal-Hydraulics
- **What:** A lumped-parameter thermal model tracking: fuel temperature, coolant temperature (inlet and outlet or average), and the heat transfer path from fuel to coolant. Includes primary coolant loop with hot leg / cold leg temperatures.
- **Why Table Stakes:** Temperature is the primary state variable operators watch. Without thermal modeling, there is no Tave/Tref mismatch, no temperature feedback, and no meaningful steam generator interaction. The operator has nothing to manage.
- **Complexity:** Medium. Energy balance equations for fuel pellet, coolant, and (optionally) steam generator secondary side. Lumped parameter approach keeps it tractable.
- **Key Parameters:** Fuel heat capacity, coolant mass flow rate (~55,000 gpm per loop), core inlet temperature (~550 degF), core outlet temperature (~620 degF at full power), UA for heat transfer.
- **Dependencies:** Feeds into MTC (1.3) and FTC (1.4). Driven by reactor power from point kinetics (1.1).

### 1.6 Xenon-135 Dynamics
- **What:** Xe-135 is a fission product with the largest thermal neutron absorption cross-section of any known nuclide. It builds up from I-135 decay (6.6 hour half-life for iodine, 9.1 hour half-life for xenon). After a power reduction, xenon temporarily increases (xenon buildup), then decays (xenon burnout). After a power increase, xenon temporarily decreases before rebuilding. This creates a "xenon oscillation" with a period of roughly 24-30 hours.
- **Why Table Stakes:** Xenon dynamics are THE defining operational challenge of PWR operations. They create the classic scenario: operator reduces power, xenon builds in over 6-8 hours, operator must add positive reactivity (withdraw rods or dilute boron) to compensate, then xenon begins to decay and the operator must re-insert negative reactivity. Failure to manage xenon leads to xenon deadtime (inability to restart after shutdown) or xenon-induced power oscillations. This is the core gameplay loop.
- **Complexity:** Medium. Two coupled ODEs tracking I-135 and Xe-135 concentrations. Production from fission, decay chains (Te-135 -> I-135 -> Xe-135 -> Cs-135), and burnup by neutron absorption. Well-established equations.
- **Key Parameters:** I-135 fission yield (~6.4%), Xe-135 fission yield (~0.23% direct), I-135 decay constant (lambda = 2.87e-5 /s), Xe-135 decay constant (lambda = 2.09e-5 /s), Xe-135 microscopic absorption cross section (sigma_a = 2.65e6 barns).
- **Dependencies:** Point kinetics (1.1) for neutron flux driving Xe-135 burnup. Feeds back into reactivity via xenon worth.

### 1.7 Decay Heat
- **What:** After shutdown or power reduction, fission products continue to produce heat through radioactive decay. Immediately after shutdown, decay heat is ~6-7% of full power. It decays roughly as t^(-0.2) -- still ~1% after 1 hour, ~0.5% after 1 day.
- **Why Table Stakes:** Decay heat is why you can't just "turn off" a reactor. It creates post-shutdown thermal management challenges, makes cooldown procedures meaningful, and is critical for emergency scenario realism. Without it, shutdown is trivially safe, which misses a huge educational and gameplay dimension.
- **Complexity:** Low. The ANS 5.1-2014 standard provides decay heat curves as a function of time after shutdown and operating history. Can be approximated with a sum of exponentials or the Todreas-Kazimi simplified correlation.
- **Key Parameters:** Full power thermal output (e.g., 3411 MWth for a Westinghouse 4-loop), decay heat fraction vs. time (standard curves).
- **Dependencies:** Thermal-hydraulics (1.5) for temperature effects. Driven by power history.

### 1.8 Operator Interface -- Key Indications
- **What:** The minimum set of readings an operator needs to control the plant: reactor power (% RTP), Tave (average coolant temperature), Tref (reference temperature for current power from the rod control program), rod position (steps withdrawn), startup rate (decades per minute or period), and reactor trip status.
- **Why Table Stakes:** Without meaningful indications, there is no operator experience. The player needs enough information to make informed decisions and see the consequences of their actions.
- **Complexity:** Low. Display formatting for a command-line interface. The calculations feed from the physics models.
- **Dependencies:** All physics models above.

### 1.9 Reactor Trip (SCRAM)
- **What:** Emergency shutdown -- all control rods drop into the core by gravity in ~2-4 seconds, driving the reactor deeply subcritical.
- **Why Table Stakes:** Trip is the ultimate safety action. It creates a dramatic moment, and the post-trip xenon/decay heat transient is one of the most interesting operational scenarios. Automatic trip on high power, high temperature, low pressure, etc.
- **Complexity:** Low. Instantaneous insertion of all rod worth. Rod drop timing curve (roughly exponential insertion over 2-4 seconds).
- **Dependencies:** Control rods (1.2), point kinetics (1.1). Triggers post-trip xenon buildup (1.6) and decay heat (1.7) scenarios.

---

## 2. DIFFERENTIATORS (Competitive Advantage / Cool Factor)

Features that elevate the sim from "physics homework" to "compelling experience."

### 2.1 Boron Concentration Control (Chemical Shim)
- **What:** PWRs dissolve boric acid in the primary coolant as a supplementary reactivity control mechanism. Boron dilution adds positive reactivity; boration adds negative reactivity. Boron changes are slow (takes minutes to hours to change concentration significantly due to large primary coolant volume ~12,000 gallons per loop).
- **Why Differentiator:** Boron control is the primary mechanism for compensating xenon and managing load-following operations. It adds a second control dimension beyond rods, creates planning/anticipation gameplay, and is uniquely PWR. However, modeling it requires tracking coolant volume, CVCS letdown/charging flows, and boric acid mixing -- adding significant complexity.
- **Complexity:** Medium-High. Requires modeling primary coolant volume, CVCS (Chemical and Volume Control System) flow rates, boric acid concentration mixing. Rate of change limited by CVCS capacity.
- **Key Parameters:** Primary volume (~12,000 gal/loop, ~48,000 gal total for 4-loop), CVCS flow rates (~50-120 gpm), boron worth (~-10 pcm/ppm at BOL), typical boron concentration (0-2000 ppm over cycle).
- **Dependencies:** Point kinetics (1.1) for reactivity contribution. Interacts with MTC (1.3) since boron displaces water.

### 2.2 Pressurizer Modeling
- **What:** The pressurizer maintains primary system pressure at ~2235 psia using heaters and spray. It's a surge tank -- as coolant heats/expands, level rises; as it cools/contracts, level drops. Pressure excursions can cause safety system actuation.
- **Why Differentiator:** Adds pressure as a third dimension of plant management. Pressurizer heaters/spray create another operator control, and pressure transients during load changes or trips add realism. Overpressure or low-pressure scenarios create tension.
- **Complexity:** Medium. Mass and energy balance on a two-phase (steam/water) volume. Heater/spray control logic. Pressure relief valve modeling.
- **Key Parameters:** Pressurizer volume (~1800 ft^3), normal level (~60% programmed), normal pressure (2235 psia), heater capacity (~1800 kW), spray flow capacity.
- **Dependencies:** Thermal-hydraulics (1.5) for coolant temperature/density changes driving insurge/outsurge.

### 2.3 Steam Generator Secondary Side
- **What:** Simplified steam generator model with secondary-side pressure, steam flow to turbine, feedwater flow. Creates the heat sink for the primary loop. Steam generator pressure/level dynamics affect primary temperatures.
- **Why Differentiator:** Connects the reactor to the "outside world" -- turbine load changes create temperature perturbations that the operator must compensate for. Enables load-following scenarios. Steam generator tube rupture is a classic training scenario.
- **Complexity:** Medium. Energy balance on secondary side. Steam tables or simplified correlations for saturation properties. Turbine governor valve / steam dump modeling.
- **Key Parameters:** Secondary pressure (~1000 psia), steam flow at full power, feedwater temperature (~440 degF), U-tube heat transfer area.
- **Dependencies:** Thermal-hydraulics (1.5) for primary side. Affects primary temperature and thus reactivity.

### 2.4 Load-Following / Power Maneuvering
- **What:** The ability to change reactor power in response to grid demand, following a prescribed ramp rate (typically 3-5% per minute for normal operations). Involves coordinating rod motion, boron adjustments, and temperature control.
- **Why Differentiator:** This is the "game mode" -- the operator is given a target power level and must execute the transient smoothly, managing xenon, rods, boron, and temperatures. Scoring on precision, smoothness, and adherence to tech spec limits.
- **Complexity:** Low (if underlying physics models exist). Mainly a scenario/scoring layer on top of existing physics.
- **Dependencies:** All table-stakes physics. Boron control (2.1) makes it richer.

### 2.5 Startup Procedure from Hot Standby
- **What:** Taking the reactor from subcritical (all rods in) to critical, then from critical to low-power operations, then to full power. Involves diluting boron and/or withdrawing rods, monitoring startup rate (SUR), establishing a stable period, and raising power through the intermediate and power ranges.
- **Why Differentiator:** Reactor startup is the most skill-intensive evolution an operator performs. It's inherently dramatic (approaching criticality), teaches fundamental reactor physics concepts, and has clear success/failure conditions (inadvertent criticality, excessive SUR, source range trip).
- **Complexity:** Medium. Requires subcritical multiplication modeling, source neutron term in point kinetics, source range / intermediate range / power range instrument simulation.
- **Dependencies:** Point kinetics (1.1), control rods (1.2), neutron source term.

### 2.6 Samarium-149 Poisoning
- **What:** Sm-149 is a stable fission product poison (does not decay). It reaches equilibrium during operation but continues to build after shutdown from Pm-149 decay (53-hour half-life). Unlike xenon, it does not burn out -- it accumulates permanently until the reactor restarts and burns it out.
- **Why Differentiator:** Adds a second fission product poison with very different dynamics than xenon. Creates a long-term reactivity management challenge and enriches post-shutdown restart scenarios.
- **Complexity:** Low. One ODE for Pm-149 production/decay, Sm-149 as stable accumulator with neutron burnup.
- **Dependencies:** Point kinetics (1.1). Secondary importance compared to Xe-135 (1.6).

### 2.7 Alarm and Annunciator System
- **What:** Command-line alarm system that alerts the operator to abnormal conditions: high power, high Tave, low/high pressurizer level, high startup rate, etc. Color-coded or text-formatted warnings.
- **Why Differentiator:** Creates urgency and information overload that mimics real control room experience. Alarms cascading during a transient are a distinctive part of the operator experience.
- **Complexity:** Low. Threshold comparisons against plant parameters with text output formatting.
- **Dependencies:** All instrumentation/physics models to compare against.

### 2.8 Scenario/Challenge System
- **What:** Pre-built scenarios that test specific skills: "survive this xenon transient," "perform a 50% load reduction," "restart after a trip," "diagnose why power is drifting." Scoring based on performance metrics.
- **Why Differentiator:** Transforms the simulator from a sandbox into a game with objectives, progression, and replayability. Educational value multiplied by directed learning.
- **Complexity:** Low-Medium. Scenario description format, initial conditions loading, scoring criteria evaluation.
- **Dependencies:** Robust physics engine and operator interface.

### 2.9 Time Acceleration
- **What:** Ability to speed up simulation time (2x, 4x, 10x, etc.) for slow transients like xenon evolution (24+ hour periods) or decay heat cooldown. Essential for practical gameplay since real-time xenon dynamics would require hours of waiting.
- **Why Differentiator:** Without time acceleration, xenon transients and cooldown scenarios are impractical in a game setting. This is a "quality of life" feature that makes the differentiating physics actually playable.
- **Complexity:** Low. Scale the simulation timestep. Must handle numerical stability at higher time acceleration.
- **Dependencies:** All physics models must remain numerically stable at accelerated rates.

### 2.10 Historical Data Plotting / Trend Display
- **What:** ASCII-art or terminal-based trending of key parameters over time (power, Tave, rod position, xenon worth). Allows the operator to see the trajectory of transients.
- **Why Differentiator:** Visualizing trends is how real operators anticipate plant behavior. A text-mode trend display would be both functional and aesthetically distinctive for a CLI application.
- **Complexity:** Low-Medium. ASCII chart rendering, circular buffer for historical data.
- **Dependencies:** All physics parameters to trend.

---

## 3. ANTI-FEATURES (Deliberately NOT Building)

Things to explicitly exclude to keep the simulator focused, tractable, and fun.

### 3.1 Multi-Dimensional Neutronics (NO)
- **What:** Spatially-resolved neutron flux calculations (2D or 3D diffusion/transport).
- **Why Exclude:** Enormous complexity with minimal gameplay benefit. Point kinetics captures the essential dynamic behavior. Spatial effects like axial xenon oscillations are interesting but require 1D+ spatial modeling that is disproportionately complex for a CLI sim.
- **What to do instead:** Use point kinetics with spatially-averaged parameters.

### 3.2 Detailed Fuel Pin Thermal Model (NO)
- **What:** Radial temperature distribution within fuel pellets, gap conductance modeling, cladding temperature calculations.
- **Why Exclude:** Adds complexity without operator-visible behavior changes. A lumped fuel temperature is sufficient for FTC feedback and adds no gameplay.

### 3.3 Full NSSS Piping and Component Model (NO)
- **What:** Detailed modeling of every pipe, valve, pump, heat exchanger in the nuclear steam supply system.
- **Why Exclude:** This is what full-scope training simulators do. It would take years to build and adds minimal educational/gameplay value for a focused reactor physics sim. Model only the components that directly affect reactivity and power.

### 3.4 Containment Modeling (NO)
- **What:** Containment pressure, temperature, hydrogen concentration, spray systems.
- **Why Exclude:** Only relevant for severe accident analysis. Way beyond scope.

### 3.5 Detailed Electrical Systems (NO)
- **What:** Diesel generators, bus transfers, load sequencing, battery systems.
- **Why Exclude:** Important for plant operations but irrelevant to reactor physics education and gameplay.

### 3.6 Radiation Protection / Health Physics (NO)
- **What:** Dose rate calculations, shielding analysis, contamination tracking.
- **Why Exclude:** Separate domain entirely. Does not contribute to reactor control gameplay.

### 3.7 Detailed CVCS / Auxiliary Systems (NO)
- **What:** Full chemical and volume control system with letdown demineralizers, volume control tank, charging pump logic.
- **Why Exclude:** If boron control (2.1) is implemented, use a simplified model (target boron rate-of-change) rather than modeling the actual CVCS piping and components.

### 3.8 Multi-Group Neutron Energy Spectrum (NO)
- **What:** Tracking neutron energy spectrum with multiple energy groups.
- **Why Exclude:** Point kinetics with one-group parameters is sufficient. Multi-group adds enormous complexity for lattice physics that has zero operator-facing impact.

### 3.9 Fuel Burnup / Depletion (NO)
- **What:** Tracking isotopic depletion of U-235, buildup of Pu-239, changes in macroscopic cross sections over months/years of operation.
- **Why Exclude:** Burnup occurs over months of full-power operation. For a simulator focused on operational transients (timescale: minutes to days), burnup is effectively frozen. Allow the user to select a "burnup state" (BOL/MOL/EOL) at scenario start, which sets initial parameters, but don't simulate depletion in real-time.

### 3.10 Accident / Severe Accident Analysis (NO)
- **What:** LOCA, steam line break, core melt progression, fission product transport.
- **Why Exclude:** These require thermalhydraulic codes like RELAP or TRACE with thousands of nodes. Way beyond scope. The simulator should model normal and abnormal operational transients, not design-basis accidents.

---

## 4. FEATURE DEPENDENCY MAP

```
Point Kinetics (1.1) ─────────────────────────────────────┐
  ^   ^   ^   ^                                            │
  │   │   │   │                                            v
  │   │   │   └── Xenon-135 (1.6) ──── [reactivity]       │
  │   │   └────── Decay Heat (1.7) ──── [power source]    │
  │   └────────── Control Rods (1.2) ── [reactivity]      │
  └────────────── Boron (2.1) ───────── [reactivity]      │
                                                           │
Thermal-Hydraulics (1.5) ─────────────────────────────────┤
  ^           │         │                                  │
  │           v         v                                  │
  │        MTC (1.3)  FTC (1.4) ──── [reactivity] ──────>│
  │                                                        │
  └── Steam Generator (2.3) ── Pressurizer (2.2)          │
                                                           │
Operator Interface (1.8) <─── reads all parameters ────────┘
  │
  v
Alarms (2.7), Trends (2.10), Scenarios (2.8)
```

**Critical Path:** Point Kinetics -> Control Rods -> Thermal-Hydraulics -> Temperature Feedback -> Xenon -> Operator Interface. This is the minimum viable build order.

---

## 5. COMPLEXITY ESTIMATES AND BUILD ORDER

| Priority | Feature | Complexity | Dependencies | Phase |
|----------|---------|-----------|-------------|-------|
| 1 | Point Kinetics (1.1) | Medium | None | Core |
| 2 | Control Rods (1.2) | Low-Medium | 1.1 | Core |
| 3 | Thermal-Hydraulics (1.5) | Medium | 1.1 | Core |
| 4 | FTC Feedback (1.4) | Low | 1.1, 1.5 | Core |
| 5 | MTC Feedback (1.3) | Low | 1.1, 1.5 | Core |
| 6 | Operator Interface (1.8) | Low | All above | Core |
| 7 | Reactor Trip (1.9) | Low | 1.1, 1.2 | Core |
| 8 | Xenon-135 (1.6) | Medium | 1.1 | Core |
| 9 | Decay Heat (1.7) | Low | 1.5 | Core |
| 10 | Time Acceleration (2.9) | Low | All physics | Enhancement |
| 11 | Boron Control (2.1) | Medium-High | 1.1, 1.3 | Enhancement |
| 12 | Load-Following (2.4) | Low | All Core | Enhancement |
| 13 | Alarms (2.7) | Low | 1.8 | Enhancement |
| 14 | Startup Procedure (2.5) | Medium | 1.1, 1.2 | Enhancement |
| 15 | Pressurizer (2.2) | Medium | 1.5 | Enhancement |
| 16 | Steam Generator (2.3) | Medium | 1.5 | Enhancement |
| 17 | Samarium-149 (2.6) | Low | 1.1 | Enhancement |
| 18 | Trends (2.10) | Low-Medium | 1.8 | Enhancement |
| 19 | Scenarios (2.8) | Low-Medium | All | Enhancement |

---

## 6. KEY PHYSICS NOTES FOR IMPLEMENTATION

### Xenon Behavior (Critical for Gameplay)
- **Equilibrium Xe-135 concentration** is proportional to neutron flux (and thus power level).
- After a power **decrease**: iodine continues decaying into xenon at the old (higher) rate, while xenon burnup decreases with the lower flux. Net effect: xenon **increases** for ~6-8 hours, peaks, then slowly decays with a ~9-hour half-life.
- After a power **increase**: the reverse -- xenon burns out faster than it is being produced, temporarily decreasing before rebuilding to a new equilibrium.
- **Xenon deadtime**: After a trip from high power, xenon can build up enough to make the reactor impossible to restart for 12-36 hours (depending on how much excess reactivity is available). This is a real operational constraint and a key educational/gameplay element.
- **Peak xenon worth**: Roughly 2500-3000 pcm at equilibrium full power. Can peak at ~4000 pcm after a trip from full power.

### Decay Heat (Critical for Post-Trip Scenarios)
- Immediately after trip: ~6.5% of rated thermal power.
- 1 minute: ~3.5%
- 10 minutes: ~2.2%
- 1 hour: ~1.2%
- 1 day: ~0.4%
- Decay heat cannot be "turned off" -- it requires continuous cooling. This is the fundamental reason nuclear plants need emergency cooling systems.

### Control Rod Dynamics (Feel of Reactor Control)
- Rod worth is nonlinear: differential worth peaks near core midplane (where flux is highest).
- A 10-step withdrawal at the bottom of the core adds much less reactivity than 10 steps near the middle.
- This nonlinearity creates a skill curve: beginners overshoot or undershoot because they don't internalize the worth curve.
- Rod motion should have discrete stepping (not continuous) for realism -- operators hear individual steps clicking.

### Temperature Feedback (The Self-Regulating Loop)
- **Negative temperature feedback is what makes PWRs safe and controllable.** The operator's job is largely to manage the interplay between temperature feedback and reactivity additions/removals.
- Tave/Tref mismatch: The rod control system tries to keep Tave (measured average coolant temperature) equal to Tref (programmed reference temperature for the current power level). The Tave-Tref error drives automatic rod motion or informs the operator how much compensation is needed.
- The Tave program is typically linear: Tref = 547 degF at 0% power, rising to 588 degF at 100% power.

---

## 7. COMPARATIVE LANDSCAPE

### Existing PWR Simulators (for reference)
- **NRC's full-scope training simulators**: Model everything (anti-features included). Not our target.
- **IAEA's Basic Principle Simulator series**: Simplified point-kinetics models with basic T-H. Our closest reference point for scope. Educational focus.
- **Various "Nuclear Reactor Simulator" mobile/web apps**: Typically oversimplified (no xenon, no thermal feedback). Usually just sliders. Low bar to beat.
- **GSE/L3Harris/WSC full-scope**: Commercial training simulators. Millions of dollars. Not comparable.

### Our Target Position
- More physically rigorous than mobile apps (xenon, thermal feedback, decay heat -- these are our key differentiators in the educational space).
- Much simpler than full-scope (point kinetics, lumped T-H, no spatial effects).
- Unique UX: command-line interface with text-based displays, creating a distinctive retro-control-room aesthetic.
- Focus on the physics that creates interesting *operator decisions*, not on completeness.

---

## 8. OPEN QUESTIONS FOR REQUIREMENTS PHASE

1. **Boron: in or out of MVP?** Boron control is arguably table stakes for a PWR (it's uniquely PWR), but adds significant implementation complexity. Could MVP use rods-only and treat boron as a future enhancement?
2. **Real-time vs. turn-based?** A real-time simulation with time acceleration is more immersive but harder to implement. A turn-based model ("advance 30 seconds") is simpler and may be more suitable for a CLI.
3. **What PWR reference design?** Westinghouse 4-loop (most common in US training), CE System 80, or a generic design? Affects all parameter values.
4. **Scoring/progression model?** Is this a sandbox, a scored challenge system, or a narrative/campaign? Affects how scenarios and differentiators are prioritized.
5. **Target audience skill level?** Nuclear engineering students, general STEM enthusiasts, or gamers with no nuclear background? Affects how much explanation is embedded in the UI.
