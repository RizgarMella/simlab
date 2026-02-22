# Chapter 1: Introduction

## 1.1 What This Manual Covers

SimLab is a zero-dimensional (0-D) Pressurized Water Reactor (PWR) simulator that models the coupled behavior of neutron population, temperature, fission products, and decay heat in real time. This theory manual derives every physics equation implemented in the simulator, explains the physical intuition behind each model, and maps the final equations to specific code implementations.

The simulator models a 3400 MWt PWR with two control rod groups, a single lumped steam generator, and three nuclear instrumentation channels. The physics spans six coupled domains:

- **Neutronics**: Point kinetics with 6 delayed neutron groups
- **Reactivity feedback**: Fuel temperature (Doppler) and moderator temperature coefficients
- **Fission products**: Iodine-135 / Xenon-135 buildup and decay chain
- **Decay heat**: Three-group multi-exponential approximation (ANS-5.1 derived)
- **Thermal-hydraulics**: Lumped fuel, hot-leg/cold-leg coolant, steam generator
- **Control systems**: Two rod groups with differential sin-squared worth curves

## 1.2 The State Vector

The simulator integrates a system of 15 coupled ordinary differential equations (ODEs) using a 4th-order Runge-Kutta (RK4) integrator. The complete state vector is:

$$
\mathbf{y} = \begin{bmatrix} n \\ C_1 \\ C_2 \\ C_3 \\ C_4 \\ C_5 \\ C_6 \\ T_f \\ T_h \\ T_c \\ I_{135} \\ Xe_{135} \\ D_1 \\ D_2 \\ D_3 \end{bmatrix}
$$

| Index | Variable | Physical Meaning | Units |
|-------|----------|-----------------|-------|
| 0 | $n$ | Neutron population (fraction of rated power) | dimensionless |
| 1--6 | $C_1 \ldots C_6$ | Delayed neutron precursor concentrations | 1/s |
| 7 | $T_f$ | Lumped fuel temperature | degC |
| 8 | $T_h$ | Hot leg coolant temperature | degC |
| 9 | $T_c$ | Cold leg coolant temperature | degC |
| 10 | $I_{135}$ | Iodine-135 normalized concentration | dimensionless |
| 11 | $Xe_{135}$ | Xenon-135 normalized concentration | dimensionless |
| 12--14 | $D_1, D_2, D_3$ | Decay heat group inventories | dimensionless |

The simulation clock time $t$ is tracked separately and is not part of the ODE state vector.

## 1.3 How to Read This Manual

Each chapter follows a consistent structure:

1. **Physical context** -- What phenomenon is being modeled and why it matters for reactor operation
2. **Derivation** -- Step-by-step development of the governing equations from first principles
3. **Parameter values** -- The specific numerical values used in the simulator, with justification
4. **Physical intuition** -- Plain-language explanation of what the equations mean operationally
5. **Code traceability** -- Table mapping each equation to its implementation in the source code

Chapters build on each other: Chapter 2 (point kinetics) provides the neutronics foundation, Chapter 3 (reactivity feedback) introduces the coupling between temperature and neutron population, and subsequent chapters add fission products, decay heat, thermal-hydraulics, and control systems. Chapter 12 ties everything together with the complete reactivity balance.

## 1.4 Unit Conventions

The simulator uses consistent internal units throughout all physics calculations:

| Quantity | Unit | Notes |
|----------|------|-------|
| Reactivity ($\rho$) | dk/k (dimensionless) | $1 \text{ dk/k} = 10^5 \text{ pcm}$ |
| Temperature | degC (degrees Celsius) | All temperatures |
| Power | W (watts) | Rated power = 3400 MW = $3.4 \times 10^9$ W |
| Time | s (seconds) | All time constants and rates |
| Mass flow | kg/s | Constant coolant flow |
| Specific heat | J/(kg degC) | Coolant heat capacity |
| Conductance | W/degC | Fuel-to-coolant and SG heat transfer |
| Neutron population ($n$) | dimensionless | Fraction of rated power (0 = shutdown, 1 = 100% power) |

**Reactivity units**: The simulator works internally in dk/k (fractional change in multiplication factor). For display purposes, reactivity is converted to pcm (parts per cent mille):

$$
\rho_{\text{pcm}} = \rho_{\text{dk/k}} \times 10^5
$$

For example, $\rho = 0.001$ dk/k $= 100$ pcm.

## 1.5 Key Simplifications

The simulator makes deliberate simplifications to keep the physics tractable for real-time simulation while preserving the essential reactor dynamics. Understanding these simplifications is important for interpreting the simulator's behavior correctly.

| Simplification | What it means | Why it is acceptable |
|---------------|---------------|---------------------|
| **0-D point kinetics** | No spatial dependence -- the neutron population is a single scalar, not a spatial distribution | Captures the dominant time-dependent behavior (period, prompt jump, delayed neutron effects). Spatial effects matter for flux tilts and local power peaking, but a training simulator needs temporal dynamics, not spatial detail. |
| **Lumped fuel model** | A single fuel temperature node instead of radial temperature profile across the fuel pellet | Captures the Doppler feedback mechanism (hotter fuel = more resonance absorption). The radial profile matters for peak centerline temperature limits but not for the integrated feedback coefficient. |
| **Lumped coolant model** | Two coolant nodes (hot leg, cold leg) instead of axial temperature distribution | Captures the core-average temperature rise and the moderator temperature coefficient. Sufficient for single-phase forced convection at PWR operating conditions. |
| **Single lumped steam generator** | One SG with a single UA product instead of multiple SGs with detailed tube-side modeling | Captures the heat sink function. The throttle valve controls what fraction of heat removal is active. |
| **Constant coolant flow** | Single-speed reactor coolant pump, no flow transients | Simplifies thermal-hydraulic coupling. Flow transients (pump trip, natural circulation) are deferred to future versions. |
| **No boron** | Reactivity controlled entirely by control rods and inherent feedback | Eliminates the need for a Chemical Volume and Control System (CVCS) model. Control rods alone provide sufficient reactivity management for the modeled scenarios. |
| **Prompt neutron generation time** | $\Lambda = 10^{-4}$ s instead of a real PWR value of $\sim 2 \times 10^{-5}$ s | Reduces numerical stiffness, allowing the RK4 integrator to use a practical timestep ($dt = 5$ ms) without requiring implicit methods. The qualitative behavior (delayed neutron control, prompt jump) is preserved. |
| **Magic xenon time scaler** | Xenon and iodine time constants can be compressed by a user-selectable factor (default 60x) | Real xenon transients take 40--70 hours. Compressing to minutes makes xenon dynamics interactive while preserving equilibrium values and the shape of the transient. |

These simplifications are consistent with standard practice in nuclear reactor training simulators, which prioritize capturing the correct dynamic behavior over spatial detail and secondary system fidelity.

---

*Next: [Chapter 2 -- Point Kinetics Neutronics](02-point-kinetics.md)*
