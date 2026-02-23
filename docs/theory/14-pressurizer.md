# Chapter 14: Pressurizer Model

This chapter derives the pressurizer pressure and level model used in the SimLab reactor simulator. The pressurizer is a key component of the primary coolant system in a pressurized water reactor -- it maintains subcooled conditions in the primary loop by controlling system pressure. The model presented here captures the operator-facing dynamics of pressure and level control without requiring two-phase steam table thermodynamics.

## 14.1 Overview: The Pressurizer in a PWR

In a real pressurized water reactor, the pressurizer is a large vertical vessel (approximately 50 m$^3$) connected to the primary coolant loop via a surge line. The vessel is partially filled with water and partially with steam, maintained at saturation conditions. This two-phase environment serves a critical function: it acts as the pressure reference for the entire primary system.

**Pressure control** is achieved through two active mechanisms:

1. **Electric heaters** at the bottom of the pressurizer vessel. Energizing the heaters boils water in the lower region, increasing steam volume and raising system pressure.
2. **Spray nozzle** at the top of the vessel. Cold-leg water sprayed into the steam space condenses steam, reducing steam volume and lowering system pressure.

The pressurizer also provides passive self-regulation: if pressure rises above the steam saturation point, steam condenses on the cooler water surface (lowering pressure); if pressure drops below saturation, water flashes to steam (raising pressure). This self-regulating behavior is modeled by the relaxation term in the pressure equation.

**Pressurizer level** (the water-steam interface height) tracks the thermal expansion and contraction of the primary coolant. As the average coolant temperature rises, the coolant volume expands, pushing more water into the pressurizer and raising the level. The reverse occurs during cooldown.

**Simulator simplification:** SimLab uses a first-order lumped model that captures these operator-facing dynamics -- pressure response to temperature changes, heater and spray control authority, and level as a function of coolant temperature -- without modeling the two-phase steam-water thermodynamics. Implementing a full two-phase model would require steam tables (pressure-temperature-enthalpy relationships for water and steam), which is explicitly out of scope for this training simulator. The simplified model preserves the qualitative behavior that operators need to understand and manage.

## 14.2 Pressure Model

### 14.2.1 Physical Mechanism

Pressurizer pressure tracks the average coolant temperature because hotter coolant expands, compressing the steam bubble in the pressurizer. This temperature coupling is the dominant natural driver of pressure changes during normal operation. When the reactor increases power, coolant temperatures rise, coolant expands into the pressurizer, and the steam space is compressed -- raising pressure. The reverse occurs during power reductions.

Operators intervene with heaters and spray to maintain pressure within the operating band, counteracting or supplementing the temperature-driven pressure changes.

### 14.2.2 Mathematical Model

The pressurizer pressure follows a first-order ordinary differential equation with four terms:

$$\boxed{\frac{dP}{dt} = K_{pT} \frac{dT_{ave}}{dt} + \dot{P}_{heater} \cdot H_{on} - \dot{P}_{spray} \cdot S_{on} - \frac{P - P_{ref}}{\tau}}$$

where:

| Symbol | Description | Units |
|--------|-------------|-------|
| $P$ | Pressurizer pressure | psi |
| $K_{pT}$ | Pressure-temperature coupling coefficient | psi/degC |
| $T_{ave}$ | Average coolant temperature, $(T_{hot} + T_{cold})/2$ | degC |
| $\dot{P}_{heater}$ | Heater pressurization rate | psi/s |
| $\dot{P}_{spray}$ | Spray depressurization rate | psi/s |
| $H_{on}$ | Heater toggle state (0 or 1) | dimensionless |
| $S_{on}$ | Spray toggle state (0 or 1) | dimensionless |
| $P_{ref}$ | Reference pressure | psi |
| $\tau$ | Relaxation time constant | s |

**Term-by-term explanation:**

1. **Temperature coupling** ($K_{pT} \, dT_{ave}/dt$): The dominant natural driver. When coolant temperature rises ($dT_{ave}/dt > 0$), thermal expansion compresses the steam space and pressure increases. The coefficient $K_{pT} = 50$ psi/degC means that a 1 degC increase in average coolant temperature produces a 50 psi pressure increase (before relaxation and operator actions).

2. **Heater term** ($\dot{P}_{heater} \cdot H_{on}$): When the operator energizes the electric immersion heaters ($H_{on} = 1$), energy is added to the steam space, boiling water and increasing steam pressure at a rate of $\dot{P}_{heater} \approx 0.833$ psi/s (~50 psi/min).

3. **Spray term** ($-\dot{P}_{spray} \cdot S_{on}$): When the operator activates spray ($S_{on} = 1$), cold-leg water is sprayed into the steam space, condensing steam and decreasing pressure at a rate of $\dot{P}_{spray} \approx 1.667$ psi/s (~100 psi/min). Note the spray rate is faster than the heater rate -- this asymmetry reflects the safety design philosophy that pressure reduction (toward safe conditions) should be faster than pressure increase.

4. **Relaxation term** ($-(P - P_{ref})/\tau$): Models the tendency of the pressurizer to return to equilibrium without active heater/spray intervention. See Section 14.2.3.

### 14.2.3 The Relaxation Term

The relaxation term $-(P - P_{ref})/\tau$ is a first-order decay toward the reference pressure $P_{ref}$. It approximates the natural self-regulation of the pressurizer steam-water interface.

**Physical basis:** In a real pressurizer, the steam-water interface provides natural pressure regulation through evaporation and condensation. When pressure rises above the saturation point, steam condenses on the cooler water surface, reducing pressure. When pressure drops below saturation, water at the interface flashes to steam, raising pressure. This mass transfer at the interface acts as a restoring force that always pushes pressure back toward the equilibrium.

**Why $\tau = 30$ s:** The time constant of 30 seconds represents the characteristic timescale of this self-regulation. It is fast enough to prevent pressure runaway during normal transients (temperature changes) but slow enough that the operator can meaningfully affect pressure with heaters and spray. Without the relaxation term, heater and spray effects would accumulate indefinitely -- each second of heater operation would permanently raise pressure by $\dot{P}_{heater}$, with no natural damping. The relaxation term provides the damping that a real pressurizer achieves through steam-water thermodynamics, without requiring steam table calculations.

**Mathematical behavior:** When $P > P_{ref}$, the term is negative (pressure decreases toward $P_{ref}$). When $P < P_{ref}$, the term is positive (pressure increases toward $P_{ref}$). The exponential decay has characteristic: $P(t) - P_{ref} \propto e^{-t/\tau}$. After 3$\tau$ = 90 seconds, a pressure deviation has decayed to about 5% of its initial value.

### 14.2.4 Pressure Clamping

The computed pressure is clamped to the range $[1800, 2500]$ psi:

$$P_{clamped} = \max(P_{min}, \min(P, P_{max}))$$

**Physical meaning of the bounds:**

- **$P_{min} = 1800$ psi:** Below this pressure, safety relief valves would actuate in a real PWR and voiding might begin in the primary coolant. The simulator clamps here because modeling low-pressure phenomena (flashing, two-phase flow) is outside the scope of the first-order model.

- **$P_{max} = 2500$ psi:** This represents the overpressure protection limit. In a real PWR, the pressurizer safety valves (PORVs and safety relief valves) would open at or below this pressure to protect the reactor coolant system pressure boundary.

Clamping prevents nonphysical pressure excursions that would occur if temperature transients or sustained heater operation drove the model beyond its valid range.

## 14.3 Level Model

### 14.3.1 Physical Mechanism

Pressurizer water level tracks the thermal expansion and contraction of the primary coolant. When the average coolant temperature rises, the coolant volume increases (water expands as it heats), pushing more water into the pressurizer through the surge line and raising the level. When coolant temperature drops, the coolant contracts, water drains from the pressurizer back into the loop, and the level falls.

This relationship is essentially instantaneous -- the coolant volume change due to thermal expansion propagates at the speed of sound in water and is complete within milliseconds, far faster than any thermal transient the simulator resolves.

### 14.3.2 Mathematical Model

Level is computed as an algebraic (instantaneous) function of average coolant temperature:

$$\boxed{L = L_{ref} + K_{level} (T_{ave} - T_{ave,ref})}$$

where:

| Symbol | Description | Value | Units |
|--------|-------------|-------|-------|
| $L$ | Pressurizer level | (computed) | % |
| $L_{ref}$ | Reference level at nominal $T_{ave}$ | 60 | % |
| $K_{level}$ | Level-temperature coupling coefficient | 1.5 | %/degC |
| $T_{ave}$ | Average coolant temperature | (dynamic) | degC |
| $T_{ave,ref}$ | Reference average coolant temperature | 305 | degC |

This is an algebraic relationship, not an ODE -- there are no time dynamics. The level responds instantaneously to temperature changes. This simplification is justified because thermal expansion of the coolant is essentially instantaneous relative to the pressure and temperature transients that students observe in the simulator. A time-dependent level model would add complexity without changing the observable behavior.

**The $K_{level}$ coefficient:** A value of 1.5 %/degC means that for every 1 degC increase in average coolant temperature, the pressurizer level rises by 1.5 percentage points. This coefficient encapsulates the volumetric thermal expansion coefficient of pressurized water and the geometry of the pressurizer vessel (cross-sectional area, surge line hydraulics).

### 14.3.3 Level Clamping

The computed level is clamped to the range $[10\%, 95\%]$:

$$L_{clamped} = \max(L_{min}, \min(L, L_{max}))$$

**Physical meaning of the bounds:**

- **$L_{min} = 10\%$:** Below this level, the heaters would be uncovered (loss of natural circulation in the pressurizer) and there is a risk of draining the pressurizer entirely -- a loss-of-coolant concern.

- **$L_{max} = 95\%$:** At this level, the pressurizer is nearly full ("going solid"). The spray nozzle would be submerged (spray ineffective), and the steam space that provides pressure regulation would be lost. In real PWR operations, going solid in the pressurizer is a serious concern because the system loses its pressure "shock absorber."

## 14.4 Simulator Parameters

The following parameter table lists all pressurizer model parameters as implemented in the simulator. All values are sourced directly from `constants.py` and `parameters.py`.

| Parameter | Symbol | Value | Units | Code Variable |
|-----------|--------|-------|-------|---------------|
| Reference pressure | $P_{ref}$ | 2235 | psi | `przr_pressure_ref` |
| Pressure-temperature coupling | $K_{pT}$ | 50 | psi/degC | `przr_K_p_T` |
| Relaxation time constant | $\tau$ | 30 | s | `przr_tau` |
| Heater pressurization rate | $\dot{P}_{heater}$ | 50/60 (~0.833) | psi/s | `przr_heater_rate` |
| Spray depressurization rate | $\dot{P}_{spray}$ | 100/60 (~1.667) | psi/s | `przr_spray_rate` |
| Reference level | $L_{ref}$ | 60 | % | `przr_level_ref` |
| Level-temperature coupling | $K_{level}$ | 1.5 | %/degC | `przr_K_level` |
| Reference $T_{ave}$ | $T_{ave,ref}$ | 305 | degC | `przr_T_ave_ref` |
| Minimum pressure | $P_{min}$ | 1800 | psi | `przr_pressure_min` |
| Maximum pressure | $P_{max}$ | 2500 | psi | `przr_pressure_max` |
| Minimum level | $L_{min}$ | 10 | % | `przr_level_min` |
| Maximum level | $L_{max}$ | 95 | % | `przr_level_max` |

## 14.5 Numerical Example

Consider the pressurizer at full power steady state.

**Step 1: Average coolant temperature.** From the coolant loop steady-state analysis (Chapter 10), $T_{hot} \approx 328$ degC and $T_{cold} \approx 294$ degC at full power with full throttle. The average coolant temperature is:

$$T_{ave} = \frac{T_{hot} + T_{cold}}{2} = \frac{328 + 294}{2} = 311 \text{ degC}$$

**Step 2: Steady-state pressure.** At steady state ($dP/dt = 0$) with no heaters or spray ($H_{on} = S_{on} = 0$) and stable temperature ($dT_{ave}/dt = 0$):

$$0 = K_{pT} \cdot 0 + 0 - 0 - \frac{P_{ss} - P_{ref}}{\tau}$$

$$P_{ss} = P_{ref} = 2235 \text{ psi}$$

The relaxation term drives pressure to $P_{ref}$ at equilibrium. This is physically correct: at steady state, the steam-water interface is at thermal equilibrium and pressure equals the saturation pressure for the prevailing conditions.

**Step 3: Level at full power.**

$$L = L_{ref} + K_{level} (T_{ave} - T_{ave,ref}) = 60 + 1.5 \times (311 - 305) = 60 + 9.0 = 69.0\%$$

The level is 9 percentage points above the reference because the full-power coolant temperature (311 degC) is 6 degC above the reference temperature (305 degC), and each degree raises level by 1.5%.

**Step 4: Effect of heaters for 10 seconds.** Suppose the operator toggles heaters on with $P = P_{ref} = 2235$ psi (so relaxation term is initially zero):

$$\frac{dP}{dt}\bigg|_{t=0} = \dot{P}_{heater} = 0.833 \text{ psi/s}$$

After 10 seconds (ignoring the growing relaxation opposition):

$$\Delta P \approx \dot{P}_{heater} \times 10 = 8.33 \text{ psi}$$

Pressure rises to approximately 2243 psi. This illustrates the heater's control authority -- about 50 psi/min.

**Step 5: Relaxation opposing the heater.** After 10 seconds with heaters on, $P \approx 2243$ psi. The relaxation term now opposes:

$$\frac{dP}{dt}\bigg|_{relax} = -\frac{2243 - 2235}{30} = -\frac{8}{30} \approx -0.27 \text{ psi/s}$$

The combined rate with heaters still on:

$$\frac{dP}{dt} = 0.833 - 0.27 = 0.56 \text{ psi/s}$$

The relaxation is already reducing the effective pressurization rate by about one-third. As pressure rises further, the relaxation opposition grows, and eventually the system reaches a new equilibrium where the heater input exactly balances the relaxation:

$$0.833 = \frac{P_{eq} - 2235}{30} \implies P_{eq} = 2235 + 0.833 \times 30 = 2260 \text{ psi}$$

With heaters continuously on, pressure would stabilize at 2260 psi -- only 25 psi above reference. This demonstrates the self-limiting effect of the relaxation term.

## 14.6 Physical Intuition

The pressurizer model captures several key operational concepts:

- **The pressurizer acts as a "shock absorber" for the primary system.** Just as a car's suspension absorbs road bumps, the pressurizer's steam space absorbs the pressure transients caused by temperature changes. Without the pressurizer, any coolant temperature change would produce large, rapid pressure swings that could challenge the reactor coolant system pressure boundary.

- **Heaters and spray are the operator's "gas pedal and brake" for pressure control.** The operator uses heaters to raise pressure and spray to lower it, keeping pressure within the operating band (typically $P_{ref} \pm 50$ psi). The spray rate is twice the heater rate, reflecting the safety asymmetry: it is always easier (faster) to reduce pressure than to increase it.

- **The relaxation term is like a spring that always pulls pressure back toward $P_{ref}$.** The operator works against this spring -- heaters push pressure up while the spring pulls it back, spray pushes pressure down while the spring pushes it up. This spring behavior is what makes the pressurizer "self-correcting" during small temperature transients that the operator does not actively manage.

- **Level is a direct thermometer for the average primary coolant temperature.** Because level responds instantaneously to $T_{ave}$, watching the pressurizer level tells the operator about thermal transients even before the temperature displays update. A rising level means the primary system is heating up; a falling level means it is cooling down. Experienced operators use level as an early indicator of developing thermal transients.

## 14.7 Integration Pattern: Auxiliary State

The pressurizer is **not** part of the 15-element ODE state vector integrated by the RK4 solver (described in Chapter 13). Instead, it is updated as **auxiliary state** each physics tick using simple Euler forward integration:

$$P_{new} = P_{old} + \frac{dP}{dt} \cdot \Delta t$$

The pressurizer update is computed **before** the RK4 step in each physics tick, using the same pattern as boron concentration tracking. The integration order within a physics tick is:

1. Update boron (auxiliary, Euler)
2. **Update pressurizer (auxiliary, Euler)**
3. Update SCRAM rod positions
4. RK4 sub-steps for the 15-element coupled system

**Why auxiliary state, not ODE-coupled:** The pressurizer pressure dynamics are slow ($\tau = 30$ s) and are decoupled from the neutron kinetics -- pressure does not appear in the reactivity balance and does not feed back into the coupled ODE system. There is no stiffness concern with Euler integration at the 5 ms physics timestep ($\Delta t / \tau = 0.005/30 \approx 0.0002$, far within Euler stability limits). Including the pressurizer in the RK4 state vector would increase the vector from 15 to 16+ elements without any numerical benefit, since the pressurizer is not coupled to any of the existing ODE variables.

This pattern -- simple Euler for slow, decoupled auxiliary quantities; RK4 for the stiff, coupled neutronics-thermal system -- keeps the integration efficient and the code simple.

## 14.8 Code Traceability

| Equation / Concept | Function / Variable | File |
|---|---|---|
| Pressure ODE ($dP/dt$) | `pressurizer_update()` | `src/simlab/physics/pressurizer.py` |
| Level computation ($L$) | `pressurizer_update()` | `src/simlab/physics/pressurizer.py` |
| Parameters (`przr_*` fields) | `ReactorParams` dataclass | `src/simlab/models/parameters.py` |
| Default parameter values | `przr_*` defaults in `ReactorParams` | `src/simlab/models/parameters.py` |
| Simulator integration (pre-RK4) | `Simulator.step()` | `src/simlab/engine/simulation.py` |
| Feature toggle | `SimConfig.enable_pressurizer` | `src/simlab/config.py` |

---

*Previous: [Chapter 13: The Coupled ODE System](13-coupled-ode-system.md) / Next: [Chapter 15: Alarm System and Hysteresis](15-alarm-hysteresis.md)*

*SimLab v2.0 Theory Manual*
