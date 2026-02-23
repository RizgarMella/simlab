# Chapter 13: Coupled ODE System and Numerical Integration

This chapter documents the complete coupled ordinary differential equation (ODE) system that forms the mathematical core of the SimLab reactor simulator, and the numerical methods used to solve it. All physics subsystems derived in Chapters 2--11 are assembled here into a core 15-element state vector (v1) integrated by a 4th-order Runge-Kutta (RK4) method with adaptive sub-stepping and a fixed-timestep accumulator pattern. Section 13.11 documents the v2 extension to 17 elements.

## 13.1 The 15-Element State Vector

The core dynamic state of the reactor (v1) is represented by a vector $\mathbf{y}$ of 15 elements (extended to 17 in v2 -- see Section 13.11):

| Index | Symbol | Description | Chapter |
|-------|--------|-------------|---------|
| 0 | $n$ | Neutron population (normalized) | 2 |
| 1 | $C_1$ | Delayed neutron precursor group 1 | 2 |
| 2 | $C_2$ | Delayed neutron precursor group 2 | 2 |
| 3 | $C_3$ | Delayed neutron precursor group 3 | 2 |
| 4 | $C_4$ | Delayed neutron precursor group 4 | 2 |
| 5 | $C_5$ | Delayed neutron precursor group 5 | 2 |
| 6 | $C_6$ | Delayed neutron precursor group 6 | 2 |
| 7 | $T_{fuel}$ | Lumped fuel temperature (degC) | 9 |
| 8 | $T_{hot}$ | Hot leg coolant temperature (degC) | 10 |
| 9 | $T_{cold}$ | Cold leg coolant temperature (degC) | 10 |
| 10 | $I_{135}$ | Iodine-135 normalized concentration | 6 |
| 11 | $Xe_{135}$ | Xenon-135 normalized concentration | 6 |
| 12 | $D_1$ | Decay heat group 1 inventory (normalized) | 7 |
| 13 | $D_2$ | Decay heat group 2 inventory (normalized) | 7 |
| 14 | $D_3$ | Decay heat group 3 inventory (normalized) | 7 |

The state vector does not include simulation time ($t$), control rod positions, or operator inputs. These are tracked separately as external parameters that influence the derivative computation.

## 13.2 The Complete ODE System

The derivative function $\mathbf{f}(t, \mathbf{y})$ computes all time derivatives simultaneously. This section presents the core 15 equations (v1); the two additional v2 equations are in Section 13.11.2. Each equation was derived in the chapter indicated.

### Neutron Population (Chapter 2)

$$\frac{dn}{dt} = \frac{\rho - \beta}{\Lambda} n + \sum_{i=1}^{6} \lambda_i C_i + S$$

where $\rho$ is the total reactivity (from rod positions, temperature feedback, and xenon), $\beta = \sum \beta_i$ is the total delayed neutron fraction, $\Lambda$ is the prompt neutron generation time, $\lambda_i$ are the precursor decay constants, and $S$ is the external neutron source strength.

### Delayed Neutron Precursors (Chapter 2)

For each group $i = 1, \ldots, 6$:

$$\frac{dC_i}{dt} = \frac{\beta_i}{\Lambda} n - \lambda_i C_i$$

Each precursor group accumulates from fission (proportional to $n$) and decays with its characteristic time constant $1/\lambda_i$.

### Fuel Temperature (Chapter 9)

$$\frac{dT_{fuel}}{dt} = \frac{Q_{fission} + Q_{decay} - Q_{fc}}{C_{fuel}}$$

where:
- $Q_{fission} = n \cdot P_{rated}$
- $Q_{decay} = \left(\sum_i \lambda_i^{dh} D_i\right) \cdot P_{rated}$
- $Q_{fc} = h_{fc} \cdot (T_{fuel} - T_{ave})$
- $T_{ave} = (T_{hot} + T_{cold}) / 2$

### Hot Leg Temperature (Chapter 10)

$$\frac{dT_{hot}}{dt} = \frac{W c_p (T_{cold} - T_{hot}) + Q_{fc}}{C_{coolant}/2}$$

### Cold Leg Temperature (Chapter 10)

$$\frac{dT_{cold}}{dt} = \frac{W c_p (T_{hot} - T_{cold}) - Q_{sg}}{C_{coolant}/2}$$

where $Q_{sg}$ is the steam generator heat removal from Chapter 11.

### Iodine-135 (Chapter 6)

$$\frac{dI_{135}}{dt} = \xi \cdot \left(\gamma_I^{eff} \cdot n - \lambda_I \cdot I_{135}\right)$$

where $\xi$ is the magic xenon time scaler that compresses the xenon/iodine transient timescales without changing equilibrium values.

### Xenon-135 (Chapter 6)

$$\frac{dXe_{135}}{dt} = \xi \cdot \left(\gamma_{Xe}^{eff} \cdot n + \lambda_I \cdot I_{135} - \lambda_{Xe} \cdot Xe_{135} - \sigma^{eff} \cdot n \cdot Xe_{135}\right)$$

### Decay Heat Groups (Chapter 7)

For each group $i = 1, 2, 3$:

$$\frac{dD_i}{dt} = \alpha_i \cdot n - \lambda_i^{dh} \cdot D_i$$

Each decay heat group accumulates fission product inventory proportional to power and decays with its characteristic time constant.

## 13.3 Coupling Paths

The equations are not independent -- they are coupled through shared variables. These coupling paths create the feedback loops that give the reactor its characteristic dynamic behavior. (The v2 extension adds samarium and boron coupling paths -- see Section 13.11.5 for the updated diagram.)

### Coupling Diagram

```
                    Control Rods
                        |
                        v
 T_fuel, T_ave --> [Reactivity] <-- Xe_135
                        |
                     rho (dk/k)
                        |
                        v
 Source (S) ------> [Neutronics]
                     |       |
                     v       v
                   dn/dt   dC_i/dt
                     |
              n (power level)
              |      |      |
              v      v      v
     [Xenon/Iodine] | [Decay Heat]
       dI/dt        |   dD_i/dt
       dXe/dt       |      |
                    |      v
                    |   Q_decay
                    v      |
               Q_fission   |
                    \     /
                     v   v
                  [Thermal]
                  /   |   \
                 v    v    v
           dTf/dt dTh/dt dTc/dt
                         ^
                         |
                      Q_sg
                         |
                  [Steam Generator] <-- T_hot, f_sg
```

### Coupling Path Details

**Power to reactivity feedback loop** (the dominant feedback):

1. Neutron population $n$ determines fission power
2. Fission power heats the fuel ($T_{fuel}$ rises) and coolant ($T_{hot}$, $T_{cold}$ rise)
3. Higher fuel temperature provides Doppler feedback: $\rho_{Doppler} = \alpha_{fuel}(T_{fuel} - T_{fuel,ref})$
4. Higher average coolant temperature provides moderator feedback: $\rho_{mod} = \alpha_{mod}(T_{ave} - T_{cool,ref})$
5. Both feedbacks are negative, reducing reactivity $\rho$
6. Reduced $\rho$ slows neutron population growth via the point kinetics equation

This feedback loop is what makes the reactor inherently stable. It operates on the fuel thermal time constant (~0.5 s for Doppler) and the coolant thermal time constant (~0.1 s for moderator).

**Power to xenon feedback loop** (the slow feedback):

1. Neutron population $n$ drives iodine-135 production ($\gamma_I^{eff} \cdot n$)
2. Iodine decays to xenon-135 ($\lambda_I \cdot I_{135}$)
3. Xenon-135 absorbs neutrons: $\rho_{Xe} = -\omega_{Xe} \cdot Xe_{135}$
4. Xenon reactivity affects total $\rho$ and thus $n$

This loop operates on a timescale of hours (iodine half-life 6.57 hr, xenon half-life 9.14 hr), creating the characteristic xenon transient after power changes.

**Power to decay heat coupling** (one-directional):

1. Neutron population $n$ drives decay heat group accumulation ($\alpha_i \cdot n$)
2. Decay heat groups produce thermal power ($Q_{decay} = P_{rated} \sum \lambda_i^{dh} D_i$)
3. Decay heat adds to the fuel node heat source alongside fission power

This coupling is one-directional (power drives decay heat, but decay heat does not directly affect reactivity). However, decay heat indirectly affects reactivity through temperatures -- the heat it generates raises fuel and coolant temperatures, which provide feedback.

**Steam generator to temperatures** (the heat sink coupling):

1. Hot leg temperature $T_{hot}$ drives SG heat removal: $Q_{sg} = UA_{sg} \cdot f_{sg} \cdot (T_{hot} - T_{secondary})$
2. $Q_{sg}$ appears in the cold leg energy balance, cooling $T_{cold}$
3. $T_{cold}$ feeds back into the hot leg equation via the flow transport term

The SG provides the thermal anchor for the entire system. Without it ($f_{sg} = 0$), primary temperatures would rise without bound.

## 13.4 The RK4 Integration Method

SimLab integrates the coupled ODE system using the classic **4th-order Runge-Kutta** (RK4) method. Given the current state $\mathbf{y}$ at time $t$, the method computes the state at $t + \Delta t$:

$$\mathbf{k}_1 = \mathbf{f}(t, \mathbf{y})$$

$$\mathbf{k}_2 = \mathbf{f}\left(t + \frac{\Delta t}{2}, \mathbf{y} + \frac{\Delta t}{2} \mathbf{k}_1\right)$$

$$\mathbf{k}_3 = \mathbf{f}\left(t + \frac{\Delta t}{2}, \mathbf{y} + \frac{\Delta t}{2} \mathbf{k}_2\right)$$

$$\mathbf{k}_4 = \mathbf{f}(t + \Delta t, \mathbf{y} + \Delta t \, \mathbf{k}_3)$$

$$\mathbf{y}_{new} = \mathbf{y} + \frac{\Delta t}{6}\left(\mathbf{k}_1 + 2\mathbf{k}_2 + 2\mathbf{k}_3 + \mathbf{k}_4\right)$$

### Properties

| Property | Description |
|----------|-------------|
| **Order** | 4th order: local truncation error $O(\Delta t^5)$, global error $O(\Delta t^4)$ |
| **Type** | Explicit -- no matrix inversion or iterative solving required |
| **Evaluations** | 4 derivative evaluations per step |
| **Self-starting** | No history of previous steps needed (unlike multi-step methods) |
| **Stability** | Conditionally stable -- requires $\Delta t$ small enough for the system's eigenvalues |

### Why RK4 for SimLab

RK4 was chosen for this simulator for several reasons:

1. **Good accuracy for smooth ODEs:** The reactor dynamics are smooth (continuous derivatives), making RK4's 4th-order accuracy sufficient. The error is negligible at $\Delta t = 5$ ms for the eigenvalues present during normal operation.

2. **No external dependency:** The implementation uses pure Python list operations. No NumPy, SciPy, or other numerical library is required. This keeps the simulator self-contained and easy to install.

3. **Well-understood stability:** The stability region of RK4 on the real negative axis extends to $|\Delta t \cdot \lambda| \approx 2.785$, where $\lambda$ is the eigenvalue magnitude. This is straightforward to check at runtime (see Section 13.5).

4. **Simple implementation:** The method is ~10 lines of code, easy to audit, and has no hidden internal state.

An implicit method (e.g., backward Euler, BDF) would handle stiffness better but would require Jacobian computation and matrix inversion -- significant complexity for a training simulator. The adaptive sub-stepping approach (Section 13.5) handles the occasional stiff transient without the complexity of an implicit solver.

## 13.5 Adaptive Sub-Stepping for Stiff Transients

During certain transients -- most notably a reactor SCRAM -- the point kinetics equations become **stiff**. The fast eigenvalue of the neutron population equation is:

$$\lambda_{fast} \approx \frac{\rho - \beta}{\Lambda}$$

During a SCRAM, reactivity $\rho$ goes deeply negative (e.g., $\rho \approx -0.08$ dk/k with all rods inserted). With $\beta \approx 0.0065$ and $\Lambda = 10^{-4}$ s:

$$|\lambda_{fast}| = \frac{|-0.08 - 0.0065|}{10^{-4}} = \frac{0.0865}{10^{-4}} = 865 \text{ s}^{-1}$$

For RK4 stability on the real negative axis, the requirement is:

$$\Delta t \cdot |\lambda_{fast}| < 2.785$$

With $\Delta t = 0.005$ s:

$$0.005 \times 865 = 4.33 > 2.785 \quad \text{(unstable!)}$$

The physics timestep $\Delta t = 5$ ms is too large for the stiff SCRAM transient. Rather than reducing the global timestep (which would waste computation during normal operation), SimLab uses **adaptive sub-stepping**:

1. Compute the fast eigenvalue: $|\lambda_{fast}| = |\rho - \beta| / \Lambda$
2. Compute the required sub-step count: $n_{sub} = \lceil \Delta t \cdot |\lambda_{fast}| / 2.0 \rceil$
3. If $n_{sub} \leq 1$, take a single RK4 step of size $\Delta t$
4. Otherwise, take $n_{sub}$ steps of size $\Delta t / n_{sub}$

The safety factor of 2.0 (instead of 2.785) provides margin against eigenvalue variations within a step. For the SCRAM example above:

$$n_{sub} = \lceil 0.005 \times 865 / 2.0 \rceil = \lceil 2.16 \rceil = 3$$

Each sub-step is $\Delta t / 3 = 1.67$ ms, giving $\Delta t_{sub} \cdot |\lambda_{fast}| = 1.44 < 2.0$, well within the stability region.

During normal operation near criticality ($\rho \approx 0$):

$$|\lambda_{fast}| = \frac{0.0065}{10^{-4}} = 65 \text{ s}^{-1}$$

$$\Delta t \cdot |\lambda_{fast}| = 0.005 \times 65 = 0.325 < 2.0$$

No sub-stepping is needed -- $n_{sub} = 1$ for normal operation.

### Neutron Population Clamping

After each sub-step, the neutron population is clamped to a positive floor:

$$n \geq 10^{-15}$$

This prevents numerical underflow from driving $n$ negative during deep shutdown transients. The floor value $10^{-15}$ is many orders of magnitude below any physically meaningful neutron level but keeps the arithmetic well-defined.

## 13.6 Fix Your Timestep Accumulator Pattern

SimLab runs as a real-time application where the rendering frame rate varies. The physics engine must produce consistent, reproducible results regardless of how fast or slow frames are rendered. This is achieved through the **Fix Your Timestep** accumulator pattern.

### The Problem

Frame durations vary: one frame might take 16 ms (60 fps), the next might take 32 ms (lag spike). If physics simply advanced by the frame duration each tick, results would depend on frame rate -- a poor design for a physics simulator.

### The Solution

The accumulator decouples physics time from rendering time:

1. **Convert wall time to simulation time:** $\Delta t_{sim} = \Delta t_{wall} \times w$, where $w$ is the time warp factor (1x, 10x, or 100x)
2. **Clamp to prevent spiral of death:** $\Delta t_{sim} = \min(\Delta t_{sim}, \Delta t_{max})$ where $\Delta t_{max} = 0.25$ s
3. **Accumulate:** $\text{accumulator} \mathrel{+}= \Delta t_{sim}$
4. **Drain in fixed steps:** While $\text{accumulator} \geq \Delta t$: take one physics tick, $\text{accumulator} \mathrel{-}= \Delta t$

The fixed physics timestep is:

$$\Delta t = 0.005 \text{ s (5 ms)}$$

This gives 200 physics steps per simulation second at 1x warp.

### Time Warp

The time warp factor $w$ multiplies wall-clock time to accelerate the simulation:

| Warp | Effect | Use Case |
|------|--------|----------|
| 1x | Real time | Normal operation, startup, power changes |
| 10x | 10 seconds per wall second | Waiting for xenon buildup, temperature equilibration |
| 100x | 100 seconds per wall second | Full xenon transient (~11 hr compressed to ~7 min) |

At 100x warp with a 60 fps rendering rate, each frame contributes:

$$\Delta t_{sim} = 0.0167 \times 100 = 1.67 \text{ s}$$

The accumulator drains this in $1.67 / 0.005 = 334$ physics steps per frame. This is computationally tractable because each RK4 step involves only 4 evaluations of a 17-element derivative function (15 core + 2 samarium; see Section 13.11) with no matrix operations.

### Spiral-of-Death Prevention

If the physics takes longer to compute than the frame time, a naive implementation would fall further behind with each frame -- the accumulator grows without bound, requiring more physics steps, which take longer, causing the next frame to add even more time. This is the "spiral of death."

SimLab prevents this by clamping $\Delta t_{sim}$ to $\Delta t_{max} = 0.25$ s. If a frame takes exceptionally long (rendering stall, OS interrupt), the simulation advances by at most 0.25 s of simulation time rather than the full elapsed wall time. This caps the accumulator at $0.25 / 0.005 = 50$ physics steps per catch-up frame, preventing runaway.

## 13.7 Integration Order Within a Physics Tick

Each physics tick (one drain of $\Delta t$ from the accumulator) executes the following sequence:

1. **Update SCRAM rod positions** -- If a SCRAM is active, advance the gravity-driven rod insertion by $\Delta t$. This updates the rod positions before the physics step so the reactivity calculation sees the current rod positions.

2. **Compute sub-step count** -- Evaluate the fast eigenvalue and determine how many sub-steps are needed for numerical stability (Section 13.5).

3. **RK4 sub-steps** -- For each sub-step:
   - Evaluate `coupled_derivatives(t, y, ctx)` to get all 15 derivatives
   - Advance the state vector by one RK4 step of size $\Delta t / n_{sub}$
   - Clamp the neutron population: $n \geq 10^{-15}$

4. **Update ReactorState** -- Unpack the final state vector back into the `ReactorState` dataclass and advance the simulation clock by $\Delta t$.

The key ordering constraint is that rod positions must be updated **before** the RK4 step, so the reactivity computation within `coupled_derivatives` uses the current rod positions. This is especially important during a SCRAM, where rod positions change every tick.

## 13.8 Time Constants and Dynamic Response

The coupled system contains subsystems with vastly different characteristic time constants:

| Subsystem | Time Constant | Characteristic Behavior |
|-----------|---------------|------------------------|
| Prompt neutronics | $\Lambda / |\rho - \beta| \sim 0.002 \text{ s}$ | Fastest -- power response to reactivity changes |
| Delayed neutrons | $1/\lambda_i \sim 0.3 \text{ to } 80 \text{ s}$ | Shapes the power response after prompt jump |
| Fuel temperature | $C_{fuel}/h_{fc} \sim 0.5 \text{ s}$ | Doppler feedback time scale |
| Coolant temperature | $(C_{coolant}/2)/(W c_p) \sim 0.1 \text{ s}$ | Moderator feedback time scale |
| Decay heat (short) | $1/\lambda_1^{dh} \sim 29 \text{ s}$ | Fast decay heat response |
| Decay heat (medium) | $1/\lambda_2^{dh} \sim 43 \text{ min}$ | Medium-term decay heat |
| Decay heat (long) | $1/\lambda_3^{dh} \sim 14.4 \text{ hr}$ | Long-term residual heat |
| Iodine-135 | $1/\lambda_I \sim 9.5 \text{ hr}$ | Iodine production/decay |
| Xenon-135 | $1/\lambda_{Xe} \sim 9.1 \text{ hr}$ | Xenon poisoning dynamics |

This spread of time constants (from milliseconds to hours) is what creates the rich dynamic behavior operators experience:

- **Seconds:** Withdraw a control rod. Power rises, fuel temperature follows within ~0.5 s, Doppler feedback limits the rise. The operator sees the power change and temperature response almost immediately.

- **Minutes:** After a power change, the coolant loop settles to new steady-state temperatures. Decay heat groups begin adjusting. The operator watches temperature indicators stabilize.

- **Hours:** Xenon concentration evolves. After a power reduction, xenon peaks (due to iodine decay), then slowly decays. The operator must manage reactivity through the xenon transient -- the classic "xenon challenge" in nuclear operations.

The magic xenon time scaler ($\xi$) compresses the hours-scale xenon dynamics to minutes, allowing operators to experience the xenon challenge within a practical training session.

## 13.9 Physical Intuition

The coupled ODE system is what makes the simulator "feel real." Every operator action propagates through the coupling paths:

1. **Withdraw control rods** -- Positive reactivity inserted, power rises, fuel heats, Doppler feedback limits rise, coolant heats, moderator feedback provides additional limiting, SG removes more heat as $T_{hot}$ increases, system settles at a new higher power level.

2. **Open steam throttle** -- More heat removed by SG, $T_{cold}$ drops, then $T_{hot}$ drops, $T_{ave}$ drops, moderator feedback adds positive reactivity (coolant is denser), power rises slightly until a new equilibrium.

3. **SCRAM** -- Rods drop, deeply negative reactivity, power drops to decay heat level within seconds, fuel cools, coolant cools, xenon peaks over hours (driven by iodine decay), then slowly decays.

Each scenario involves multiple subsystems responding on different time scales, creating the layered transient behavior that characterizes real reactor operation. The coupled system (15 core elements + 2 v2 extensions = 17 total; see Section 13.11) captures this essential physics with the minimum complexity needed for a training simulator.

## 13.10 Code Traceability

| Equation / Concept | Code Location |
|---|---|
| 17-element state vector packing/unpacking | `ReactorState.to_vector()` and `ReactorState.from_vector()` in `src/simlab/models/reactor_state.py` |
| `coupled_derivatives()` -- full RHS function | `coupled_derivatives()` in `src/simlab/engine/simulation.py` |
| `rk4_step()` -- RK4 integrator | `rk4_step()` in `src/simlab/engine/integrator.py` |
| Vector math helpers (`vadd`, `vscale`) | `src/simlab/engine/integrator.py` |
| Adaptive sub-stepping | `Simulator._compute_substeps()` in `src/simlab/engine/simulation.py` |
| Accumulator pattern / `step()` | `Simulator.step()` in `src/simlab/engine/simulation.py` |
| Neutron clamping ($n \geq 10^{-15}$) | `Simulator.step()` inner loop |
| SCRAM rod update before physics | `Simulator.step()` -- `rod1.update_scram(dt)`, `rod2.update_scram(dt)` |
| $\Delta t = 0.005$ s | `DEFAULT_DT` in `src/simlab/constants.py` |
| $\Delta t_{max} = 0.25$ s | `MAX_FRAME_TIME` in `src/simlab/constants.py` |
| Time warp | `Simulator.time_warp` and `Simulator.set_time_warp()` |
| SimContext (params, rods, SG fraction, xenon speed) | `SimContext` dataclass in `src/simlab/engine/simulation.py` |

## 13.11 v2 Extensions: Expansion to 17 Elements

The v1 simulator used the 15-element state vector described in Section 13.1. The v2 extension appends two additional state variables for the samarium-149 / promethium-149 fission product system (Chapter 6, Sections 6.8--6.13), expanding the ODE vector to 17 elements while preserving complete backward compatibility.

### 13.11.1 New State Variables

| Index | Symbol | Description | Chapter |
|-------|--------|-------------|---------|
| 15 | $Pm_{149}$ | Promethium-149 normalized concentration | 6 (6.10) |
| 16 | $Sm_{149}$ | Samarium-149 normalized concentration | 6 (6.10) |

These are appended at the end of the vector -- **indices 0--14 are unchanged**. This append-only strategy preserves backward compatibility: any code that reads only `y[0:15]` continues to work correctly. The `to_vector()` and `from_vector()` methods in `ReactorState` handle packing and unpacking the full 17-element vector.

At cold shutdown: $Pm_{149} = 0.0$, $Sm_{149} = 0.0$ (clean core, no prior operation).
At full-power equilibrium: $Pm_{149} = 1.0$, $Sm_{149} = 1.0$ (by normalization calibration).

### 13.11.2 New Derivative Equations

The two additional equations added to `coupled_derivatives()`:

**Promethium-149** (Chapter 6, Section 6.10):

$$\frac{dPm_{149}}{dt} = \gamma_{Pm}^{eff} \cdot S_{Sm} \cdot n - \lambda_{Pm} \cdot S_{Sm} \cdot Pm_{149}$$

**Samarium-149** (Chapter 6, Section 6.10):

$$\frac{dSm_{149}}{dt} = \lambda_{Pm} \cdot S_{Sm} \cdot Pm_{149} - \sigma_{Sm}^{eff} \cdot S_{Sm} \cdot n \cdot Sm_{149}$$

where $S_{Sm}$ = `samarium_speed` (default 360).

These are computed by the `samarium_derivatives(n, Pm_149, Sm_149, params, samarium_speed)` function in `src/simlab/physics/samarium.py`, which returns the tuple $(dPm/dt, \, dSm/dt)$. The call is integrated into `coupled_derivatives()` alongside the existing xenon derivatives call:

```
# In coupled_derivatives():
dPm_dt, dSm_dt = samarium_derivatives(n, Pm_149, Sm_149, params, samarium_speed)
```

The samarium-149 concentration feeds into `compute_reactivity()` as $\rho_{Sm} = -\omega_{Sm} \cdot Sm_{149}$, adding a seventh and eighth negative reactivity term (along with boron) to the total reactivity balance (Chapter 12).

### 13.11.3 Auxiliary State (Not in ODE Vector)

Not all v2 state variables are part of the ODE vector. Two important subsystems use **auxiliary state** -- variables tracked outside the RK4 integrator:

**Boron concentration** (`boron_ppm`): Updated with a simple Euler step **pre-RK4** each physics tick:

$$
C_B(t + \Delta t) = C_B(t) + R_B \cdot \Delta t
$$

Boron is not ODE-coupled because:
- It changes on minute-long timescales (no stiffness concern with Euler integration)
- The boron rate $R_B$ is operator-commanded (not physics-driven)
- It couples INTO the ODE system through `compute_reactivity()` (the `boron_ppm` parameter)

**Pressurizer state** (`przr_pressure`, `przr_level`): Updated **pre-RK4** each tick with a first-order relaxation model:

$$
\frac{dP}{dt} = K_{pT} \frac{dT_{ave}}{dt} + R_{heater} - R_{spray} - \frac{P - P_{ref}}{\tau}
$$

$$
L = L_{ref} + K_L \cdot (T_{ave} - T_{ave,ref})
$$

Pressurizer uses auxiliary state because:
- Pressure is a first-order relaxation system with $\tau = 30$ s (stable with the 5 ms timestep)
- Level is a direct algebraic function of $T_{ave}$ (no differential equation, just thermal expansion)
- Neither variable feeds back into the ODE system -- they are read-only outputs for display and alarms

### 13.11.4 Integration Pattern Summary

The v2 simulator uses three distinct integration patterns for new physics:

| Pattern | Examples | In ODE Vector? | Update Timing | Coupling |
|---------|----------|----------------|---------------|----------|
| **ODE Extension** | Pm-149, Sm-149 | Yes ($y[15]$, $y[16]$) | Within RK4 | Bidirectional (Sm feeds reactivity, n drives production) |
| **Auxiliary State** | Boron, Pressurizer | No | Pre-RK4 Euler step | One-directional INTO ODE (boron) or independent (pressurizer) |
| **Read-Only Observer** | Alarms, Scoring | No | Post-physics tick | None -- takes immutable `ReactorSnapshot`, never modifies state |

**When to use each pattern:**
- **ODE Extension** for fast-coupled physics where the variable participates in feedback loops (production and removal both depend on ODE state)
- **Auxiliary State** for slow or decoupled variables that affect ODE inputs but don't need tight coupling (operator-controlled rates, simple relaxation dynamics)
- **Read-Only Observer** for monitoring and evaluation that must never influence the simulation (enforced at the API level by using immutable `ReactorSnapshot` NamedTuple)

### 13.11.5 Updated Coupling Paths

The v2 coupling diagram extends Section 13.3 with the samarium and boron paths:

```
                    Control Rods          Boron (auxiliary)
                        |                      |
                        v                      v
 T_fuel, T_ave --> [Reactivity] <-- Xe_135, Sm_149
                        |
                     rho (dk/k)
                        |
                        v
 Source (S) ------> [Neutronics]
                     |       |
                     v       v
                   dn/dt   dC_i/dt
                     |
              n (power level)
              |      |      |       |
              v      v      v       v
  [Xenon/Iodine]    |  [Decay Heat] [Samarium/Pm]
    dI/dt           |    dD_i/dt      dPm/dt
    dXe/dt          |       |         dSm/dt
                    |       v
                    |    Q_decay
                    v       |
              Q_fission     |
                    \      /
                     v    v
                   [Thermal]
                  /    |    \
                 v     v     v
           dTf/dt  dTh/dt  dTc/dt ----------> [Pressurizer]
                          ^                    (auxiliary)
                          |
                       Q_sg
                          |
                   [Steam Generator] <-- T_hot, f_sg
```

The key new coupling paths are:
- **n $\rightarrow$ Samarium**: Power drives Pm-149 production via `samarium_derivatives()`
- **Sm_149 $\rightarrow$ Reactivity**: Samarium concentration feeds negative reactivity via `samarium_reactivity()`
- **boron_ppm $\rightarrow$ Reactivity**: Boron auxiliary state feeds negative reactivity via `boron_worth_coeff * boron_ppm`
- **T_ave $\rightarrow$ Pressurizer**: Average coolant temperature drives pressurizer pressure and level (auxiliary, one-directional)

---

*Chapter 13 of the SimLab Theory Manual*
*Requirement: THRY-11*
