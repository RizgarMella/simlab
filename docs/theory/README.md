# SimLab Theory Manual

**Mathematical Basis of the SimLab PWR Simulator**

This manual derives every physics model implemented in the SimLab command-line Pressurized Water Reactor simulator. Each chapter starts from first principles, develops the governing equations, explains the physical intuition behind them, and maps the final equations to specific functions and files in the codebase.

## Audience

This manual is written for university students studying nuclear engineering and self-learners exploring reactor physics. The derivations assume familiarity with calculus, ordinary differential equations, and basic physics. No prior nuclear engineering background is required -- each chapter introduces the relevant nuclear physics concepts before deriving the simulator's models.

The level is accessible but rigorous: every equation is derived (not simply stated), every simplification is justified, and every parameter value is traceable to the source code.

## Format

- **Equations** use LaTeX math notation (`$...$` for inline, `$$...$$` for display)
- **Code traceability** tables at the end of each chapter map equations to source files
- **Units** follow the simulator's internal conventions (see Chapter 1)
- **PDF generation** is not yet implemented -- read these files in any Markdown renderer with LaTeX support (GitHub, VS Code, etc.)

## Notation Conventions

The manual uses standard nuclear engineering notation throughout. The following table maps mathematical symbols to their physical meaning and corresponding code variable names.

| Symbol | Physical Meaning | Units | Code Variable |
|--------|-----------------|-------|---------------|
| $n$ | Neutron population (normalized) | dimensionless | `n` |
| $C_i$ | Delayed neutron precursor concentration, group $i$ | 1/s | `precursors[i]` |
| $\rho$ | Total reactivity | dk/k | `rho` |
| $\beta_i$ | Delayed neutron fraction, group $i$ | dk/k | `beta_i[i]` |
| $\beta$ | Total delayed neutron fraction | dk/k | `beta_total` |
| $\Lambda$ | Prompt neutron generation time | s | `Lambda` |
| $\lambda_i$ | Decay constant, precursor group $i$ | 1/s | `lambda_i[i]` |
| $S$ | External neutron source (normalized) | 1/s | `source_normalized` |
| $\alpha_f$ | Fuel temperature coefficient (Doppler) | dk/k per degC | `alpha_fuel` |
| $\alpha_m$ | Moderator temperature coefficient | dk/k per degC | `alpha_mod` |
| $T_f$ | Fuel temperature | degC | `T_fuel` |
| $T_h$ | Hot leg coolant temperature | degC | `T_hot` |
| $T_c$ | Cold leg coolant temperature | degC | `T_cold` |
| $T_{ave}$ | Average coolant temperature | degC | `T_ave` |
| $T_{sec}$ | Secondary (steam) temperature | degC | `T_secondary` |
| $I$ | Iodine-135 normalized concentration | dimensionless | `I_135` |
| $Xe$ | Xenon-135 normalized concentration | dimensionless | `Xe_135` |
| $D_i$ | Decay heat group inventory, group $i$ | dimensionless | `decay_groups[i]` |
| $P$ | Thermal power | W | `rated_power * n` |
| $k_{eff}$ | Effective neutron multiplication factor | dimensionless | — |
| $\rho_{core}$ | Core excess reactivity | dk/k | `core_excess` |

## Chapters

1. **[Introduction](01-introduction.md)** -- Simulator physics scope, state vector overview, unit conventions, and key simplifications

2. **[Point Kinetics Neutronics](02-point-kinetics.md)** -- From the Boltzmann transport equation through neutron diffusion to the point kinetics equations with 6 delayed neutron groups

3. **[Reactivity Feedback](03-reactivity-feedback.md)** -- Fuel temperature coefficient (Doppler broadening) and moderator temperature coefficient derivations

4. **[Subcritical Multiplication and Neutron Source](04-subcritical-multiplication.md)** -- Subcritical equilibrium, the 1/M method, and cold shutdown state initialization

5. **Neutron Detectors and Instrumentation** -- Source range, intermediate range, and power range detector models *(Plan 05-02)*

6. **Xenon-135 and Iodine-135 Dynamics** -- Fission product poisoning chain, equilibrium concentrations, and the magic time scaler *(Plan 05-02)*

7. **Decay Heat** -- Three-group multi-exponential model derived from ANS-5.1 standard *(Plan 05-02)*

8. **Control Rod Worth** -- Differential sin-squared and integral S-curve rod worth models *(Plan 05-02)*

9. **Fuel Temperature Model** -- Lumped fuel node energy balance with fission and decay heat sources *(Plan 05-03)*

10. **Primary Coolant Loop** -- Hot leg, cold leg, and average temperature with constant-flow pump model *(Plan 05-03)*

11. **Steam Generator Model** -- Primary-to-secondary heat transfer with throttle-controlled heat removal *(Plan 05-03)*

12. **[Coupled ODE System and Reactivity Balance](12-reactivity-balance.md)** -- The complete 15-element state vector, RK4 integration, and total reactivity balance accounting

---

*SimLab Theory Manual -- generated for SimLab v1.0*
*See also: [Developer Manual](../developer/), [User Manual](../user/)*
