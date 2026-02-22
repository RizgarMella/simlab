# Chapter 10: Primary Coolant Loop

This chapter derives the primary coolant loop model used in the SimLab reactor simulator. The primary coolant loop circulates water through the reactor core (where it absorbs fission heat) and through the steam generator (where it rejects heat to the secondary side). SimLab models the loop as two coupled temperature nodes -- hot leg and cold leg -- connected by constant-flow transport.

## 10.1 Loop Topology

In a pressurized water reactor (PWR), the primary coolant loop follows this path:

```
  Reactor Core (heating)
       |
       v
  T_hot  ---- Hot leg pipe ----> Steam Generator (cooling)
                                        |
                                        v
  T_cold <--- Cold leg pipe ---- Reactor Coolant Pump
       |
       v
  (back to core)
```

The reactor coolant pump (RCP) drives the flow. Coolant enters the core at $T_{cold}$, absorbs heat from the fuel ($Q_{fc}$), and exits at $T_{hot}$. It then flows through the steam generator, loses heat ($Q_{sg}$) to the secondary (steam) side, and exits at $T_{cold}$. The cycle repeats continuously.

SimLab divides the primary loop volume into two equal halves:

- **Hot leg node:** Represents the core and hot leg piping volume
- **Cold leg node:** Represents the steam generator and cold leg piping volume

Each node has a thermal capacitance of $C_{coolant}/2$, where $C_{coolant}$ is the total primary loop heat capacity.

## 10.2 Hot Leg Energy Balance

The hot leg node tracks the coolant temperature at the core exit. Its energy balance is:

$$\frac{dT_{hot}}{dt} = \frac{W c_p (T_{cold} - T_{hot}) + Q_{fc}}{C_{coolant}/2}$$

where:

- $W c_p = W \cdot c_p$ is the flow transport term (W/degC): mass flow rate times specific heat
- $T_{cold} - T_{hot}$ is the temperature difference of coolant entering vs. leaving the core
- $Q_{fc} = h_{fc}(T_{fuel} - T_{ave})$ is the fuel-to-coolant heat transfer (from Chapter 9)
- $C_{coolant}/2$ is half the primary loop heat capacity for this node

**Physical interpretation:** Coolant enters the core volume at $T_{cold}$ and exits at $T_{hot}$. The flow transport term $W c_p (T_{cold} - T_{hot})$ captures how incoming cold coolant continuously refreshes the core volume -- it is negative when $T_{cold} < T_{hot}$ (which is normal during power operation), representing the cooling effect of the incoming colder water. The heat addition $Q_{fc}$ from the fuel raises the temperature. At steady state these two effects balance.

The term $W c_p (T_{cold} - T_{hot})$ can also be understood as a mixing term: at each instant, some fraction of the core volume is replaced by coolant at $T_{cold}$, diluting the temperature $T_{hot}$ toward $T_{cold}$. The heat source $Q_{fc}$ pushes the temperature back up.

## 10.3 Cold Leg Energy Balance

The cold leg node tracks the coolant temperature at the steam generator exit. Its energy balance is:

$$\frac{dT_{cold}}{dt} = \frac{W c_p (T_{hot} - T_{cold}) - Q_{sg}}{C_{coolant}/2}$$

where:

- $W c_p (T_{hot} - T_{cold})$ is the flow transport term (positive, since $T_{hot} > T_{cold}$ during operation)
- $Q_{sg}$ is the steam generator heat removal rate (from Chapter 11)
- $C_{coolant}/2$ is half the primary loop heat capacity for this node

**Physical interpretation:** Coolant enters the steam generator volume at $T_{hot}$ and exits at $T_{cold}$. The flow transport term $W c_p (T_{hot} - T_{cold})$ represents the warming effect of incoming hotter water from the core. The heat removal $Q_{sg}$ by the steam generator cools the volume. At steady state, the heat brought in from the core equals the heat removed by the SG.

## 10.4 The $C_{coolant}/2$ Split

The total primary loop heat capacity $C_{coolant}$ represents the thermal inertia of all the water in the primary system (reactor vessel, hot leg piping, steam generator primary side, cold leg piping, and reactor coolant pump):

$$C_{coolant} = 2.0 \times 10^7 \text{ J/degC}$$

Splitting this equally between the two nodes is a standard simplification for lumped 2-node coolant models. It assumes the primary loop volume is roughly evenly distributed between the core-to-SG path and the SG-to-core path. This gives each node a thermal capacitance of:

$$\frac{C_{coolant}}{2} = 1.0 \times 10^7 \text{ J/degC}$$

The coolant thermal time constant for each node is:

$$\tau_{coolant} = \frac{C_{coolant}/2}{W c_p} = \frac{1.0 \times 10^7}{18000 \times 5500} \approx 0.10 \text{ s}$$

This is fast (sub-second), meaning coolant temperatures respond quickly to changes in power or flow. In practice, the coupled system of fuel + coolant has a combined response that depends on the ratio of heat capacities and conductances.

## 10.5 Constant-Flow Assumption

SimLab models the reactor coolant pump as a single-speed device providing constant mass flow:

| Parameter | Symbol | Value | Unit |
|-----------|--------|-------|------|
| Coolant mass flow rate | $W$ | 18,000 | kg/s |
| Coolant specific heat | $c_p$ | 5,500 | J/(kg degC) |
| Total primary loop heat capacity | $C_{coolant}$ | $2.0 \times 10^7$ | J/degC |
| Flow transport term | $W c_p$ | $9.9 \times 10^7$ | W/degC |

The constant-flow assumption means:

- No pump coastdown after loss of power
- No variable pump speed control
- No natural circulation at reduced flow

This is acceptable for a training simulator focused on neutronics and thermal feedback. The key behavior -- temperature rise proportional to power divided by flow -- is correctly captured. Adding pump dynamics would be a future enhancement.

## 10.6 Average Coolant Temperature

The average coolant temperature is defined as:

$$T_{ave} = \frac{T_{hot} + T_{cold}}{2}$$

This quantity serves two purposes in the simulator:

1. **Fuel-to-coolant heat transfer:** $Q_{fc} = h_{fc}(T_{fuel} - T_{ave})$ uses $T_{ave}$ as the coolant-side temperature for the heat transfer calculation (Chapter 9).
2. **Moderator temperature feedback:** The moderator temperature coefficient $\alpha_{mod}$ multiplies the deviation of $T_{ave}$ from the reference temperature: $\rho_{mod} = \alpha_{mod} (T_{ave} - T_{ref})$ (Chapter 3).

$T_{ave}$ is the standard PWR indicator for the average in-core coolant temperature. Control systems in real plants often regulate $T_{ave}$ to maintain it on a programmed setpoint as a function of power.

## 10.7 Core Temperature Rise

The temperature rise across the core at any given power level is:

$$\Delta T_{core} = \frac{P}{W c_p} = \frac{n \cdot P_{rated}}{W \cdot c_p}$$

**Numerical example at full power** ($n = 1.0$):

$$\Delta T_{core} = \frac{3.4 \times 10^9}{18000 \times 5500} = \frac{3.4 \times 10^9}{9.9 \times 10^7} \approx 34.3 \text{ degC}$$

The coolant temperature rises by approximately 34 degC as it passes through the core at full power. At 50% power, the rise is approximately 17 degC. The relationship is linear with power (for constant flow).

## 10.8 Steady-State Temperatures

At steady state, all time derivatives are zero and the heat produced in the core equals the heat removed by the steam generator. The equilibrium temperatures are determined by three simultaneous constraints:

**1. SG energy balance** (sets $T_{hot}$):

The steam generator must remove all reactor power at steady state:

$$P = UA_{sg} \cdot f_{sg} \cdot (T_{hot} - T_{secondary})$$

Solving for $T_{hot}$:

$$T_{hot} = T_{secondary} + \frac{P}{UA_{sg} \cdot f_{sg}}$$

At full power with $f_{sg} = 1.0$:

$$T_{hot} = 260 + \frac{3.4 \times 10^9}{5.0 \times 10^7} = 260 + 68 = 328 \text{ degC}$$

**2. Core energy balance** (sets $T_{cold}$):

The coolant temperature rise across the core equals the power divided by flow:

$$T_{cold} = T_{hot} - \frac{P}{W \cdot c_p}$$

At full power:

$$T_{cold} = 328 - \frac{3.4 \times 10^9}{9.9 \times 10^7} \approx 328 - 34.3 = 293.7 \text{ degC}$$

**3. Fuel energy balance** (sets $T_{fuel}$):

$$T_{fuel} = T_{ave} + \frac{P}{h_{fc}}$$

At full power:

$$T_{ave} = \frac{328 + 293.7}{2} = 310.9 \text{ degC}$$

$$T_{fuel} = 310.9 + \frac{3.4 \times 10^9}{1.0 \times 10^7} = 310.9 + 340 = 650.9 \text{ degC}$$

These are exactly the equations implemented in `ReactorState.steady_state()`.

**Summary of full-power steady-state temperatures:**

| Variable | Value | Description |
|----------|-------|-------------|
| $T_{secondary}$ | 260 degC | SG secondary side (fixed) |
| $T_{cold}$ | ~294 degC | Core inlet / SG exit |
| $T_{ave}$ | ~311 degC | Average in-core coolant |
| $T_{hot}$ | 328 degC | Core exit / SG inlet |
| $T_{fuel}$ | ~651 degC | Lumped fuel temperature |

## 10.9 Physical Intuition

The coolant loop is the thermal **highway** connecting the heat source (fuel) to the heat sink (steam generator). Its behavior is governed by a simple principle:

> **The flow rate determines the temperature rise across the core.**

Higher flow means a smaller temperature difference between hot and cold legs for the same power level. This creates tighter coupling between the two nodes -- they move together. Conversely, lower flow would create a larger temperature difference and looser coupling.

At steady state, the entire temperature profile is anchored by the steam generator secondary temperature $T_{secondary}$. Everything else is an offset:

- $T_{hot} = T_{secondary} + P/(UA_{sg} \cdot f_{sg})$ -- offset by SG thermal resistance
- $T_{cold} = T_{hot} - P/(W c_p)$ -- offset by core temperature rise
- $T_{fuel} = T_{ave} + P/h_{fc}$ -- offset by fuel-to-coolant thermal resistance

When power changes, all temperatures shift proportionally. The time constants of these shifts determine the transient behavior -- fuel responds in ~0.5 s, coolant in ~0.1 s, and the steam generator acts as the thermal anchor that eventually determines where everything settles.

## 10.10 Code Traceability

| Equation / Concept | Code Location |
|---|---|
| $dT_{hot}/dt$ and $dT_{cold}/dt$ | `thermal_derivatives()` in `src/simlab/physics/thermal.py` |
| $W c_p$ (flow transport) | `params.coolant_flow * params.cp_coolant` in `thermal_derivatives()` |
| $C_{coolant}/2$ (half heat capacity) | `params.coolant_heat_capacity / 2.0` in `thermal_derivatives()` |
| $W$ (`coolant_flow`) | `ReactorParams.coolant_flow` in `src/simlab/models/parameters.py` |
| $c_p$ (`cp_coolant`) | `ReactorParams.cp_coolant` in `src/simlab/models/parameters.py` |
| $C_{coolant}$ (`coolant_heat_capacity`) | `ReactorParams.coolant_heat_capacity` in `src/simlab/models/parameters.py` |
| $T_{ave}$ property | `ReactorState.T_ave` in `src/simlab/models/reactor_state.py` |
| Steady-state $T_{hot}$, $T_{cold}$ | `ReactorState.steady_state()` in `src/simlab/models/reactor_state.py` |

---

*Chapter 10 of the SimLab Theory Manual*
*Requirement: THRY-09*
