# Chapter 8: Control Rod Worth Curves

## Overview

Control rods are the primary mechanism for adjusting reactivity in a nuclear reactor. They consist of neutron-absorbing materials (such as silver-indium-cadmium or boron carbide) that are inserted into or withdrawn from the reactor core. When inserted, they absorb neutrons that would otherwise sustain the chain reaction, reducing the effective multiplication factor $k_{eff}$. When withdrawn, they release those neutrons back to the chain reaction, increasing $k_{eff}$.

The reactivity worth of a control rod depends on its position within the core, because the neutron flux (and therefore the number of neutrons available for absorption) varies spatially. This position-dependent worth creates the characteristic curves derived in this chapter.

## 8.1 Rod Groups in the Simulator

The simulator models two independent control rod groups:

| Property | Group 1 (Shutdown) | Group 2 (Regulating) |
|----------|-------------------|---------------------|
| Purpose | Startup and shutdown | Fine power control |
| Total steps | 228 | 228 |
| Total worth | 0.08 dk/k (8000 pcm) | 0.01 dk/k (1000 pcm) |
| Step rate | 72 steps/min | 72 steps/min |
| SCRAM time | 2.5 s | 2.5 s |

**Position convention:** Step 0 = fully inserted (maximum negative reactivity). Step 228 = fully withdrawn (zero negative reactivity contribution from rods).

**Group 1 (shutdown rods)** carry the bulk of the rod worth and are used during startup to control the approach to criticality and during shutdown to ensure adequate shutdown margin. Their 8000 pcm of worth far exceeds the total delayed neutron fraction ($\beta \approx 650$ pcm), providing a large margin of subcriticality when fully inserted.

**Group 2 (regulating rods)** provide fine reactivity adjustments during power operation. Their 1000 pcm of total worth is enough for small power changes and temperature compensation without the coarse reactivity swings of the shutdown group.

## 8.2 Differential Rod Worth (sin$^2$ Curve)

### Physical Basis

The differential rod worth -- reactivity change per unit step of rod motion -- depends on the local neutron flux at the rod tip. In a typical cylindrical reactor core, the thermal neutron flux follows approximately a cosine distribution along the vertical axis, peaking at the core midplane and dropping to near-zero at the top and bottom reflector boundaries.

Since the rod absorbs neutrons primarily at its tip, the worth per step is proportional to the square of the local flux. The cosine flux shape squared gives a sin$^2$ distribution when re-parameterized in terms of normalized position $x = \text{position} / N_{\text{steps}}$:

### Derivation

$$
\frac{dW}{dx} = W_{total} \cdot 2 \sin^2(\pi x)
$$

where:
- $x = \text{position} / N_{\text{steps}}$ is the normalized position ($0$ = fully inserted, $1$ = fully withdrawn)
- $W_{total}$ is the total integral rod worth (dk/k)
- $N_{\text{steps}}$ is the total number of steps

In terms of discrete steps:

$$
\frac{dW}{d(\text{step})} = W_{total} \cdot \frac{2 \sin^2(\pi x)}{N_{\text{steps}}}
$$

### Normalization Verification

The factor of 2 ensures that the integral of differential worth over the full range equals the total worth. To verify:

$$
\int_0^1 2 \sin^2(\pi x) \, dx = 2 \int_0^1 \frac{1 - \cos(2\pi x)}{2} \, dx = \int_0^1 1 \, dx - \int_0^1 \cos(2\pi x) \, dx
$$

$$
= 1 - \left[ \frac{\sin(2\pi x)}{2\pi} \right]_0^1 = 1 - \frac{\sin(2\pi) - \sin(0)}{2\pi} = 1 - 0 = 1
$$

Therefore:

$$
\int_0^1 W_{total} \cdot 2\sin^2(\pi x)\, dx = W_{total} \cdot 1 = W_{total} \quad \checkmark
$$

### Key Properties

**Peak differential worth** occurs at the midplane ($x = 0.5$):

$$
\left.\frac{dW}{dx}\right|_{x=0.5} = W_{total} \cdot 2\sin^2\left(\frac{\pi}{2}\right) = 2 \cdot W_{total}
$$

For Group 1: $2 \times 0.08 / 228 \approx 7.02 \times 10^{-4}$ dk/k per step (~70 pcm/step at midplane).

**Zero differential worth** at the extremes ($x = 0$ and $x = 1$):

$$
\left.\frac{dW}{dx}\right|_{x=0} = W_{total} \cdot 2\sin^2(0) = 0
$$

$$
\left.\frac{dW}{dx}\right|_{x=1} = W_{total} \cdot 2\sin^2(\pi) = 0
$$

This means withdrawing or inserting the rod near the top or bottom of the core has very little reactivity effect -- the neutron flux is low there, so the rod tip intercepts few neutrons.

## 8.3 Integral Rod Worth (S-Curve)

### Derivation

The integral rod worth at position $x$ is the cumulative reactivity from fully inserted (position 0) to the current position:

$$
W(x) = \int_0^x W_{total} \cdot 2\sin^2(\pi u)\, du
$$

Using the identity $\sin^2(\theta) = \frac{1}{2}(1 - \cos(2\theta))$:

$$
W(x) = W_{total} \int_0^x (1 - \cos(2\pi u))\, du
$$

$$
W(x) = W_{total} \left[ u - \frac{\sin(2\pi u)}{2\pi} \right]_0^x
$$

$$
\boxed{W(x) = W_{total} \left( x - \frac{\sin(2\pi x)}{2\pi} \right)}
$$

### The S-Curve Shape

This analytical formula produces the classic S-shaped (sigmoid-like) curve:

```
Worth (dk/k)
  W_total |                              ___________
          |                         ____/
          |                      __/
          |                   __/
          |                 _/
          |               _/
          |             _/
          |          __/
          |       __/
          |  ____/
  0       |_/
          +----------------------------------------
          0      0.25     0.5      0.75     1.0
              Normalized Position (x = step/228)
           Inserted                    Withdrawn
```

The S-curve has three distinct regions:

1. **Near fully inserted** ($x \approx 0$): Slope is gentle. Withdrawing the rod adds little reactivity because the rod tip is in the low-flux region at the bottom of the core.

2. **Near midplane** ($x \approx 0.5$): Slope is steepest. Each step of withdrawal adds maximum reactivity because the rod tip is passing through the peak flux region.

3. **Near fully withdrawn** ($x \approx 1$): Slope is gentle again. The rod tip is in the low-flux region at the top of the core.

### Endpoint Verification

At the endpoints, the formula gives exact values with no numerical error:

$$
W(0) = W_{total} \left(0 - \frac{\sin(0)}{2\pi}\right) = 0 \quad \checkmark
$$

$$
W(1) = W_{total} \left(1 - \frac{\sin(2\pi)}{2\pi}\right) = W_{total} \quad \checkmark
$$

This exactness is an advantage of using the analytical integral rather than a numerical summation.

### Worth at Key Positions

For Group 1 ($W_{total} = 0.08$ dk/k):

| Position | $x$ | $W(x)$ (dk/k) | $W(x)$ (pcm) | % of Total |
|----------|-----|---------------|---------------|------------|
| Step 0 | 0.0 | 0.0000 | 0 | 0% |
| Step 57 | 0.25 | 0.0091 | 909 | 11.4% |
| Step 114 | 0.50 | 0.0400 | 4000 | 50.0% |
| Step 171 | 0.75 | 0.0709 | 7091 | 88.6% |
| Step 228 | 1.0 | 0.0800 | 8000 | 100% |

Note the symmetry: the worth gained in the first quarter (11.4%) mirrors the worth in the last quarter (11.4%). The middle half of rod travel accounts for about 77% of the total worth.

## 8.4 SCRAM (Emergency Rod Drop) Model

### Physical Basis

A SCRAM (Safety Control Rod Axe Man, or more precisely, an emergency reactor trip) causes all control rods to drop under gravity into the core. The rod drive mechanism releases the rod cluster, which falls freely under gravitational acceleration. In practice, the rods accelerate rapidly at first, then decelerate near the bottom as hydraulic dashpots or buffer mechanisms absorb the kinetic energy.

### Quadratic Drop Model

The SCRAM rod position is modeled with a quadratic decay in time:

$$
\text{fraction\_remaining} = \left(1 - \frac{t}{t_{scram}}\right)^2
$$

$$
P(t) = P_{initial} \cdot \left(1 - \frac{t}{t_{scram}}\right)^2
$$

where:
- $P(t)$ is the rod position at time $t$ (in steps)
- $P_{initial}$ is the rod position when the SCRAM was initiated
- $t_{scram} = 2.5$ s is the total time for full insertion
- For $t \geq t_{scram}$: $P(t) = 0$ (fully inserted)

### Behavior of the Quadratic Model

The quadratic form models the physics of gravity-driven rod drop:

**Initial velocity:** At $t = 0$, the velocity is:

$$
\frac{dP}{dt}\bigg|_{t=0} = P_{initial} \cdot \frac{-2}{t_{scram}} \cdot \left(1 - 0\right) = \frac{-2 \, P_{initial}}{t_{scram}}
$$

For $P_{initial} = 228$ steps and $t_{scram} = 2.5$ s: initial drop rate $= -182$ steps/s.

**Deceleration:** The rod slows as it approaches full insertion. At $t = t_{scram}/2 = 1.25$ s:

$$
P(1.25) = 228 \times (1 - 0.5)^2 = 228 \times 0.25 = 57 \text{ steps}
$$

So after half the SCRAM time, the rod is already at 25% of its initial position -- 75% of the travel is complete.

**SCRAM timeline** (from fully withdrawn, $P_{initial} = 228$):

| Time (s) | Position (steps) | Worth Inserted (dk/k) |
|----------|-----------------|----------------------|
| 0.0 | 228 | 0.0000 |
| 0.5 | 145 | 0.0168 |
| 1.0 | 82 | 0.0522 |
| 1.5 | 37 | 0.0718 |
| 2.0 | 10 | 0.0791 |
| 2.5 | 0 | 0.0800 |

**Reactivity insertion during SCRAM:** The rod worth during the SCRAM is computed by evaluating the integral worth function $W(x)$ at the time-varying position $P(t)$. The instantaneous negative reactivity contribution is:

$$
\rho_{rod}(t) = W\!\left(\frac{P(t)}{N_{\text{steps}}}\right)
$$

Because the rod moves fastest through the high-worth midplane region, the bulk of the negative reactivity is inserted in the first 1-2 seconds of the SCRAM.

## 8.5 Step Rate Limiter

Control rod stepping is limited to a maximum rate of **72 steps per minute** (1.2 steps per second). This is enforced by a time accumulator pattern:

$$
\text{seconds\_per\_step} = \frac{60}{\text{step\_rate}} = \frac{60}{72} \approx 0.833 \text{ s/step}
$$

The `ControlRodGroup` class accumulates elapsed time in an internal accumulator. When the accumulated time exceeds `seconds_per_step`, one step is taken and the accumulator is decremented. This enforces the physical limitation of real rod drive mechanisms (electric motor-driven lead screws), which have a maximum mechanical stepping speed.

**Operational significance:** At 72 steps/min and with the midplane differential worth of Group 1 (~70 pcm/step), the maximum reactivity insertion rate from rod withdrawal is approximately 84 pcm/min. Since the delayed neutron fraction $\beta \approx 650$ pcm, it would take roughly 8 minutes of continuous withdrawal at midplane to add one dollar of reactivity -- providing ample time for operator action and automatic protection systems.

## 8.6 Physical Intuition: Why the S-Curve Matters

The S-curve shape has direct operational consequences:

1. **Startup safety:** When the rods are nearly fully inserted (bottom of the S-curve), each step of withdrawal adds very little reactivity. This provides a safe, gradual approach to criticality.

2. **Midplane caution:** As rods approach the midplane, the reactivity effect per step increases dramatically. Operators must be especially careful during this phase of withdrawal, and rod withdrawal rate limits provide a safety buffer.

3. **Power operation:** During normal power operation, the regulating rods are typically positioned near the midplane where they have maximum control authority -- small movements produce the reactivity changes needed for fine power adjustments.

4. **SCRAM effectiveness:** The fast initial rod drop during a SCRAM moves the rods quickly through the high-worth midplane region, ensuring that most of the shutdown reactivity is inserted within the first 1-2 seconds. The S-curve shape front-loads the reactivity insertion.

## 8.7 Code Traceability

### Function Mapping

| Equation / Concept | Function | File |
|----|----------|------|
| $\frac{dW}{dx} = W_{total} \cdot 2\sin^2(\pi x) / N_{\text{steps}}$ | `differential_worth(position, total_steps, total_worth)` | `src/simlab/physics/control_rods.py` |
| $W(x) = W_{total}(x - \sin(2\pi x)/(2\pi))$ | `integral_worth(position, total_steps, total_worth)` | `src/simlab/physics/control_rods.py` |
| $P(t) = P_{initial}(1 - t/t_{scram})^2$ | `scram_rod_position(t_since_trip, initial_position, scram_time)` | `src/simlab/physics/control_rods.py` |
| Rod group state management | `ControlRodGroup` class | `src/simlab/physics/control_rods.py` |

### ControlRodGroup Class

The `ControlRodGroup` class encapsulates all rod-related state and behavior:

| Method | Description |
|--------|-------------|
| `step_out(dt)` | Withdraw one step (if rate limit allows) |
| `step_in(dt)` | Insert one step (if rate limit allows) |
| `scram()` | Initiate emergency SCRAM |
| `update_scram(dt)` | Advance SCRAM rod drop by $dt$ seconds |
| `reset_scram()` | Clear SCRAM state for recovery |
| `get_worth()` | Return integral worth at current position |
| `get_differential_worth()` | Return differential worth at current position |

### Parameters

Rod parameters are defined in `src/simlab/models/parameters.py` (`ReactorParams`):
- `rod_steps = 228` (total steps per group)
- `rod_step_rate = 72.0` (steps/min)
- `scram_time = 2.5` (seconds for full SCRAM insertion)
- `rod1_total_worth = 0.08` dk/k (Group 1, shutdown)
- `rod2_total_worth = 0.01` dk/k (Group 2, regulating)
