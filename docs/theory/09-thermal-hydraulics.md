# Chapter 9: Thermal-Hydraulic Model

This chapter derives the thermal-hydraulic model used in the SimLab reactor simulator. The model tracks how heat generated in the fuel is transferred to the primary coolant and ultimately removed by the steam generator. These equations form the thermal subsystem of the coupled ODE system documented in Chapter 13.

## 9.1 Lumped Parameter Approach

SimLab uses a **3-node lumped parameter thermal model** to represent the reactor's thermal state:

| Node | Variable | Description |
|------|----------|-------------|
| 1 | $T_{fuel}$ | Lumped fuel element temperature (degC) |
| 2 | $T_{hot}$ | Hot leg coolant at core exit (degC) |
| 3 | $T_{cold}$ | Cold leg coolant at SG exit / core inlet (degC) |

A lumped model treats each node as a single temperature with uniform internal mixing. This is appropriate for a 0-D training simulator because it captures the essential temperature dynamics -- the time constants of fuel heating, coolant transport, and steam generator cooling -- without requiring the radial and axial temperature profiles of a multi-dimensional thermal-hydraulic code. The three nodes represent the minimum physical structure needed to model the heat transport chain from fuel to steam generator.

The average coolant temperature in the core is defined as:

$$T_{ave} = \frac{T_{hot} + T_{cold}}{2}$$

This quantity appears in two places: the fuel-to-coolant heat transfer calculation (this chapter) and the moderator temperature reactivity feedback (Chapter 3).

## 9.2 Fuel Node Energy Balance

The fuel node represents the lumped UO$_2$ fuel pellets, gap, and cladding of the reactor core. Its temperature changes according to the balance between heat production (fission and decay heat) and heat removal (conduction to the coolant):

$$\frac{dT_{fuel}}{dt} = \frac{Q_{total} - Q_{fc}}{C_{fuel}}$$

where:

- $Q_{total}$ is the total heat source in the fuel (W)
- $Q_{fc}$ is the fuel-to-coolant heat transfer rate (W)
- $C_{fuel}$ is the fuel heat capacity (J/degC)

### 9.2.1 Heat Source: Fission + Decay Heat

The total heat deposited in the fuel comes from two sources:

$$Q_{total} = Q_{fission} + Q_{decay}$$

**Fission power** is proportional to the neutron population:

$$Q_{fission} = n \cdot P_{rated}$$

where $n$ is the normalized neutron population (0 = shutdown, 1 = full rated power) and $P_{rated} = 3400 \times 10^6$ W is the rated thermal power.

**Decay heat** comes from the radioactive decay of fission products accumulated during operation. It is computed from the three decay heat groups derived in Chapter 7:

$$Q_{decay} = f_{decay} \cdot P_{rated}$$

where $f_{decay} = \sum_i \lambda_i D_i$ is the total decay heat fraction from the decay heat group inventories $D_i$ and their decay constants $\lambda_i$.

The decay heat coupling is what keeps fuel temperature elevated after a reactor shutdown. Even when $n = 0$ (all fission stops), the decay heat groups continue to release energy, maintaining $Q_{total} > 0$ and keeping the fuel hotter than the coolant. This is why post-trip cooling is a critical operational concern.

### 9.2.2 Fuel-to-Coolant Heat Transfer

Heat flows from the fuel to the coolant by conduction and convection:

$$Q_{fc} = h_{fc} \cdot (T_{fuel} - T_{ave})$$

where:

- $h_{fc} = 1.0 \times 10^7$ W/degC is the fuel-to-coolant heat transfer conductance
- $T_{ave} = (T_{hot} + T_{cold}) / 2$ is the average coolant temperature in the core

In a physical reactor, $h_{fc}$ represents the combined thermal resistance of:

1. **UO$_2$ pellet conduction** -- heat conduction from the pellet centerline to the pellet surface
2. **Gap conductance** -- heat transfer across the gas-filled gap between the pellet outer surface and the cladding inner surface
3. **Cladding conduction** -- heat conduction through the Zircaloy cladding wall
4. **Surface convection** -- forced convective heat transfer from the cladding outer surface to the flowing coolant

The surface convection is typically characterized by the **Dittus-Boelter correlation** for turbulent flow in tubes:

$$Nu = 0.023 \cdot Re^{0.8} \cdot Pr^{0.4}$$

where $Nu$ is the Nusselt number, $Re$ is the Reynolds number, and $Pr$ is the Prandtl number. In SimLab, this multi-step thermal resistance chain is collapsed into a single lumped conductance $h_{fc}$. The Dittus-Boelter correlation is not separately evaluated; it is absorbed into the lumped parameter. This simplification is appropriate because the simulator is concerned with the dynamic response time constants, not the spatial temperature distribution within the fuel pin.

### 9.2.3 Fuel Heat Capacity

The fuel heat capacity determines how quickly the fuel temperature responds to changes in power:

$$C_{fuel} = 5.0 \times 10^6 \text{ J/degC}$$

This is an effective lumped value representing the total thermal inertia of all fuel pellets, cladding, and structural material in the core. A larger $C_{fuel}$ means slower temperature changes for a given power imbalance -- the fuel acts as a **thermal capacitor**, storing heat during power increases and releasing it during power decreases.

The fuel thermal time constant is approximately:

$$\tau_{fuel} = \frac{C_{fuel}}{h_{fc}} = \frac{5.0 \times 10^6}{1.0 \times 10^7} = 0.5 \text{ s}$$

This sub-second time constant means fuel temperature responds quickly to power changes, which is important for Doppler reactivity feedback (Chapter 3) providing fast negative feedback.

## 9.3 Steady-State Fuel Temperature

At steady state, all time derivatives are zero. Setting $dT_{fuel}/dt = 0$:

$$0 = \frac{Q_{total} - Q_{fc}}{C_{fuel}}$$

$$Q_{total} = Q_{fc}$$

At power equilibrium where decay heat is included in the steady-state balance, the dominant heat source is fission power. For the steady-state initialization (where decay heat groups are at their equilibrium values and their net effect is already captured in the temperature balance), the relationship simplifies to:

$$n \cdot P_{rated} = h_{fc} \cdot (T_{fuel} - T_{ave})$$

Solving for the fuel temperature:

$$T_{fuel} = T_{ave} + \frac{n \cdot P_{rated}}{h_{fc}}$$

**Numerical example at full power** ($n = 1.0$):

From the coolant loop steady-state (Chapter 10), $T_{hot} = 328$ degC and $T_{cold} \approx 294$ degC, giving $T_{ave} \approx 311$ degC. Then:

$$T_{fuel} = 311 + \frac{3.4 \times 10^9}{1.0 \times 10^7} = 311 + 340 = 651 \text{ degC}$$

The fuel temperature is 340 degC above the average coolant temperature at full power. This temperature difference drives the heat transfer from fuel to coolant.

## 9.4 Physical Intuition

The fuel node behaves as a **thermal capacitor** in a simple RC circuit analogy:

- **Capacitor:** The fuel heat capacity $C_{fuel}$ stores thermal energy
- **Current source:** Fission power $Q_{fission}$ and decay heat $Q_{decay}$ inject energy
- **Resistor:** The conductance $h_{fc}$ allows heat to flow to the coolant (lower temperature)

When power increases, the fuel temperature rises until the heat transfer rate $Q_{fc} = h_{fc}(T_{fuel} - T_{ave})$ matches the new power level. The time to reach this new equilibrium is governed by $\tau_{fuel} = C_{fuel}/h_{fc} \approx 0.5$ s.

This fast response is physically significant: the Doppler (fuel temperature) coefficient provides **prompt negative feedback** because fuel temperature tracks power changes on a sub-second timescale. When power rises, $T_{fuel}$ rises, Doppler feedback inserts negative reactivity, and power growth is limited -- all within about one second.

## 9.5 Code Traceability

| Equation / Concept | Code Location |
|---|---|
| $dT_{fuel}/dt$, $Q_{fc}$, $Q_{total}$ | `thermal_derivatives()` in `src/simlab/physics/thermal.py` |
| $T_{ave} = (T_{hot} + T_{cold})/2$ | `thermal_derivatives()` and `ReactorState.T_ave` property in `src/simlab/models/reactor_state.py` |
| $C_{fuel}$ (`fuel_heat_capacity`) | `ReactorParams.fuel_heat_capacity` in `src/simlab/models/parameters.py` |
| $h_{fc}$ | `ReactorParams.h_fc` in `src/simlab/models/parameters.py` |
| $P_{rated}$ | `ReactorParams.rated_power` in `src/simlab/models/parameters.py` |
| Steady-state $T_{fuel}$ | `ReactorState.steady_state()` in `src/simlab/models/reactor_state.py` |
| Decay heat power $Q_{decay}$ | `total_decay_heat_fraction()` in `src/simlab/physics/decay_heat.py`, called in `coupled_derivatives()` |

---

*Chapter 9 of the SimLab Theory Manual*
*Requirement: THRY-08*
