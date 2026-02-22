# Chapter 11: Steam Generator Heat Transfer

This chapter derives the steam generator (SG) heat transfer model used in the SimLab reactor simulator. The steam generator is the primary heat sink in a pressurized water reactor -- it transfers thermal energy from the primary coolant loop to the secondary (steam) side, where it ultimately drives the turbine-generator. In SimLab, the SG model determines the rate of heat removal from the primary coolant, which anchors the entire temperature profile of the reactor.

## 11.1 Role of the Steam Generator

In a PWR, the steam generator serves a dual purpose:

1. **Heat sink for the primary loop:** Removes fission heat from the primary coolant, keeping temperatures within safe limits.
2. **Steam supply for the turbine:** Boils feedwater on the secondary side to produce steam for electricity generation.

SimLab models only the primary-side heat transfer. The secondary side is treated as an infinite heat sink at a fixed temperature -- there is no steam drum, no feedwater system, and no turbine dynamics. This simplification is appropriate for a simulator focused on reactor physics and thermal feedback; the secondary side is not a significant factor in the neutronics and thermal transient behavior that SimLab aims to teach.

## 11.2 Lumped Heat Transfer Model

The SG heat removal rate follows Newton's law of cooling applied across the tube bundle:

$$Q_{sg} = UA_{sg} \cdot f_{sg} \cdot (T_{hot} - T_{secondary})$$

where:

| Symbol | Description | Value | Unit |
|--------|-------------|-------|------|
| $Q_{sg}$ | Heat removal rate | (computed) | W |
| $UA_{sg}$ | Overall heat transfer coefficient | $5.0 \times 10^7$ | W/degC |
| $f_{sg}$ | Heat removal fraction (throttle position) | 0.0 -- 1.0 | dimensionless |
| $T_{hot}$ | Primary hot leg temperature (SG inlet) | (dynamic) | degC |
| $T_{secondary}$ | Secondary side steam temperature | 260 | degC |

The overall heat transfer coefficient $UA_{sg}$ is a lumped parameter combining:

- **$U$:** The overall heat transfer coefficient per unit area, which includes the primary-side film coefficient (forced convection in tubes), tube wall conduction, fouling resistance, and secondary-side boiling coefficient
- **$A$:** The total heat transfer area of the U-tube bundle

In SimLab these are combined into a single parameter because the spatial distribution of heat transfer along the tubes is not modeled. The value $5.0 \times 10^7$ W/degC is calibrated so that full-power steady-state temperatures are physically reasonable (see Section 11.5).

## 11.3 No Reverse Heat Flow

The SG model enforces a physical constraint: heat can only flow from the primary side (hotter) to the secondary side (cooler). If the primary hot leg temperature falls to or below the secondary temperature, the SG provides zero heat removal:

$$Q_{sg} = \begin{cases} UA_{sg} \cdot f_{sg} \cdot (T_{hot} - T_{secondary}) & \text{if } T_{hot} > T_{secondary} \\ 0 & \text{if } T_{hot} \leq T_{secondary} \end{cases}$$

**Physical reason:** The secondary side is at saturation temperature corresponding to the steam pressure. If the primary temperature drops below this, there is no temperature driving force for heat transfer. In reality, the secondary side could heat the primary in this condition, but SimLab does not model this reverse heat flow because it is not relevant to normal or anticipated transient operations.

This constraint becomes active during deep shutdown or loss-of-power scenarios where the primary system cools down to or below the secondary temperature.

## 11.4 Heat Removal Fraction (Steam Throttle)

The parameter $f_{sg}$ represents the fraction of the steam generator's heat removal capacity that is active:

| $f_{sg}$ | Meaning | Physical Interpretation |
|-----------|---------|------------------------|
| 0.0 | Throttle fully closed | No steam flow through SG secondary side; no heat removal |
| 0.5 | Half throttle | Partial steam flow; heat removal at 50% of maximum capacity for a given temperature difference |
| 1.0 | Throttle fully open | Full steam flow; maximum heat removal |

In the simulator, $f_{sg}$ is an operator-controlled parameter connected to the steam throttle valve in the terminal interface. Physically, it represents the secondary-side steam flow rate:

- Opening the steam throttle valve allows more steam to flow to the turbine
- More steam flow means more feedwater is evaporated in the SG
- More evaporation means more heat is transferred from the primary side
- The effective heat transfer area and overall $UA$ scale approximately linearly with steam flow fraction

The linear relationship $Q_{sg} \propto f_{sg}$ is a first-order approximation. In a real SG, the relationship between valve position and heat transfer is nonlinear due to changes in secondary-side pressure, void fraction, and circulation patterns. The linear model captures the dominant control behavior: more throttle = more cooling.

## 11.5 Steady-State Temperature Anchor

At steady state, the SG must remove all the thermal power produced by the reactor:

$$P = UA_{sg} \cdot f_{sg} \cdot (T_{hot} - T_{secondary})$$

Solving for the hot leg temperature:

$$T_{hot} = T_{secondary} + \frac{P}{UA_{sg} \cdot f_{sg}}$$

**Numerical example at full power** ($P = 3.4 \times 10^9$ W, $f_{sg} = 1.0$):

$$T_{hot} = 260 + \frac{3.4 \times 10^9}{5.0 \times 10^7} = 260 + 68 = 328 \text{ degC}$$

This equation reveals the SG's role as the thermal **anchor point** for the entire primary system. The secondary temperature $T_{secondary}$ sets the baseline, and all other primary temperatures are offsets above it:

$$T_{hot} = T_{secondary} + \underbrace{\frac{P}{UA_{sg} \cdot f_{sg}}}_{\text{SG thermal resistance offset}}$$

$$T_{cold} = T_{hot} - \underbrace{\frac{P}{W \cdot c_p}}_{\text{Core temperature rise}}$$

$$T_{fuel} = T_{ave} + \underbrace{\frac{P}{h_{fc}}}_{\text{Fuel-to-coolant offset}}$$

Every temperature in the primary system is determined by a chain of thermal resistances starting from $T_{secondary}$. This is why the SG is called the anchor -- changing $T_{secondary}$ shifts the entire temperature profile.

**Effect of throttle position on steady-state temperatures:**

| $f_{sg}$ | $T_{hot}$ | $T_{cold}$ | $T_{ave}$ | $T_{fuel}$ |
|-----------|-----------|------------|-----------|------------|
| 1.0 | 328 degC | 294 degC | 311 degC | 651 degC |
| 0.5 | 396 degC | 362 degC | 379 degC | 719 degC |

Reducing the throttle to 50% doubles the SG thermal resistance offset, raising all temperatures significantly. This illustrates why SG heat removal is a powerful control mechanism for primary temperatures.

## 11.6 Simplifications and Limitations

The SimLab SG model makes several simplifications relative to a real steam generator:

**Constant $T_{secondary}$:** In a real SG, the secondary-side pressure and saturation temperature vary with steam flow rate and turbine load. When steam demand changes, the secondary pressure adjusts (typically over tens of seconds), which changes the effective $T_{secondary}$. SimLab holds $T_{secondary} = 260$ degC constant, which is acceptable for a training simulator because it preserves the qualitative behavior (more power = higher primary temperatures) while avoiding the complexity of secondary-side thermodynamics.

**Single lumped $UA_{sg}$:** A real SG has a U-tube geometry where conditions vary along the tube length -- the primary temperature decreases, the secondary void fraction increases, and the local heat transfer coefficient changes. The lumped $UA_{sg}$ captures the overall linear heat transfer behavior, which is the dominant effect. Spatial variations along the tubes affect the detailed temperature distribution but not the overall energy balance.

**No secondary-side dynamics:** SimLab does not model the steam drum level, feedwater flow, or turbine response. The secondary side acts as an infinite heat sink at a fixed temperature. This means the simulator cannot model secondary-side transients such as a loss of feedwater or a turbine trip. These would be future enhancements.

## 11.7 Physical Intuition

The steam generator acts as a **thermal ground** for the primary system, analogous to an electrical ground in a circuit. Just as all voltages in a circuit are measured relative to ground, all primary temperatures are offsets from $T_{secondary}$.

The thermal resistance of the SG ($1/UA_{sg} \cdot f_{sg}$) determines how much the hot leg temperature rises above $T_{secondary}$ for a given power level. A more efficient SG (larger $UA_{sg}$) keeps temperatures closer to the secondary temperature. Closing the steam throttle ($f_{sg} \to 0$) disconnects the thermal ground, causing primary temperatures to rise -- the primary system has no heat sink and can only store heat in its thermal mass.

This is why the steam throttle is a powerful operator control: it directly controls the heat rejection path. Opening the throttle cools the primary; closing it heats it up. The response time is governed by the coolant loop thermal time constants (Chapter 10).

## 11.8 Code Traceability

| Equation / Concept | Code Location |
|---|---|
| $Q_{sg} = UA_{sg} \cdot f_{sg} \cdot (T_{hot} - T_{secondary})$ | `sg_heat_removal()` in `src/simlab/physics/steam_generator.py` |
| No-reverse-flow check ($T_{hot} \leq T_{secondary} \Rightarrow 0$) | `sg_heat_removal()` guard clause |
| $UA_{sg}$ | `ReactorParams.UA_sg` in `src/simlab/models/parameters.py` |
| $T_{secondary}$ | `ReactorParams.T_secondary` in `src/simlab/models/parameters.py` |
| $f_{sg}$ (heat fraction) | `ReactorParams.sg_heat_fraction` and `SimContext.sg_heat_fraction` in `src/simlab/engine/simulation.py` |
| $Q_{sg}$ used in cold leg equation | Called in `coupled_derivatives()` in `src/simlab/engine/simulation.py` |
| Steady-state $T_{hot}$ from SG balance | `ReactorState.steady_state()` in `src/simlab/models/reactor_state.py` |

---

*Chapter 11 of the SimLab Theory Manual*
*Requirement: THRY-10*
