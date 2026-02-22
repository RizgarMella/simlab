# Chapter 7: Decay Heat Model

## Overview

When a nuclear reactor shuts down, the fission chain reaction stops within seconds -- but heat production does not. The radioactive fission products accumulated during operation continue to decay, emitting beta particles and gamma rays that deposit energy in the fuel. This residual energy source is called **decay heat**, and it represents one of the most important safety considerations in reactor design.

Immediately after shutdown from prolonged full-power operation, decay heat is approximately 6-7% of the rated thermal power. For a 3400 MW$_t$ reactor, that is roughly 240 MW -- enough thermal power to cause fuel damage if cooling is lost. Decay heat decreases over time as the fission product inventory decays, but it persists for days and requires continuous cooling.

The industry standard for decay heat prediction is the **ANS-5.1** standard (American Nuclear Society, "Decay Energy Release Rates Following Shutdown of Uranium-Fueled Thermal Reactors"), which provides tabulated decay heat curves and their uncertainties. The simulator uses a 3-group multi-exponential approximation derived from ANS-5.1 behavior.

## 7.1 The 3-Group Multi-Exponential Model

### Physical Model

The thousands of radioactive fission product nuclides are grouped into three representative "lumped" groups, each characterized by a single decay constant. Each group accumulates during reactor operation and decays exponentially after shutdown.

For each group $i$ ($i = 1, 2, 3$):

$$
\frac{dD_i}{dt} = \alpha_i \cdot n - \lambda_i \cdot D_i
$$

where:
- $D_i$ is the decay heat group inventory (dimensionless, normalized so that $\lambda_i \cdot D_i$ gives the fractional power contribution)
- $\alpha_i$ is the amplitude coefficient (fraction contributing to the decay heat accumulation rate)
- $\lambda_i$ is the decay constant (s$^{-1}$) governing exponential behavior
- $n$ is the normalized neutron population ($n = 1.0$ at full power)

**During operation** ($n > 0$): The $\alpha_i \cdot n$ term drives accumulation, building up fission product inventory proportional to the power level.

**After shutdown** ($n = 0$): The production term vanishes, and each group decays exponentially:

$$
D_i(t) = D_i(0) \cdot e^{-\lambda_i t}
$$

### 3-Group Parameters

| Group | Description | $\alpha_i$ | $\lambda_i$ (s$^{-1}$) | $t_{1/2}$ | Physical Analog |
|-------|-------------|-----------|----------------------|-----------|-----------------|
| 1 | Short-lived | 0.0025 | 0.035 | ~20 s | Fast-decaying fission products (short-lived isotopes) |
| 2 | Medium-lived | 0.023 | $3.85 \times 10^{-4}$ | ~30 min | Medium-lived fission products |
| 3 | Long-lived | 0.044 | $1.93 \times 10^{-5}$ | ~10 hr | Long-lived fission products and actinides |

The parameters are derived from fitting the ANS-5.1 decay heat curve to a sum of three exponentials. The fit captures the essential multi-timescale behavior while keeping the ODE system small and fast to integrate.

## 7.2 Total Decay Heat

The total decay heat as a fraction of rated power is the sum of contributions from all groups:

$$
f_{decay} = \sum_{i=1}^{3} \lambda_i \cdot D_i
$$

**Units analysis:** Each group inventory $D_i$ has units such that $\lambda_i \cdot D_i$ is dimensionless -- it represents the fraction of rated thermal power contributed by that group. The total decay heat power is:

$$
Q_{decay} = f_{decay} \times P_{rated}
$$

where $P_{rated}$ is the rated thermal power (e.g., 3400 MW$_t$).

## 7.3 Equilibrium (Infinite Prior Operation)

At steady state ($dD_i/dt = 0$), each group has reached equilibrium with the operating power:

$$
\alpha_i \cdot n = \lambda_i \cdot D_{i,eq}
$$

$$
D_{i,eq} = \frac{\alpha_i \cdot n}{\lambda_i}
$$

The equilibrium decay heat fraction is:

$$
f_{decay,eq} = \sum_{i=1}^{3} \lambda_i \cdot D_{i,eq} = \sum_{i=1}^{3} \lambda_i \cdot \frac{\alpha_i \cdot n}{\lambda_i} = \sum_{i=1}^{3} \alpha_i \cdot n
$$

$$
f_{decay,eq} = (\alpha_1 + \alpha_2 + \alpha_3) \cdot n = (0.0025 + 0.023 + 0.044) \cdot n
$$

$$
\boxed{f_{decay,eq} = 0.0695 \cdot n \approx 7\% \text{ of operating power}}
$$

At full power ($n = 1.0$), the equilibrium decay heat is approximately **7% of rated thermal power**. This is consistent with the ANS-5.1 standard's prediction for a reactor operating at steady state for a long period.

**Equilibrium group inventories at $n = 1.0$:**

| Group | $D_{i,eq}$ | $\lambda_i \cdot D_{i,eq}$ | Fraction of Total |
|-------|-----------|--------------------------|-------------------|
| 1 | $0.0025 / 0.035 = 0.0714$ | 0.0025 | 3.6% |
| 2 | $0.023 / 3.85 \times 10^{-4} = 59.74$ | 0.023 | 33.1% |
| 3 | $0.044 / 1.93 \times 10^{-5} = 2280.$ | 0.044 | 63.3% |

Note that the long-lived group (Group 3) dominates the equilibrium decay heat contribution at about 63% of the total, even though it has the smallest decay constant. This is because the large $\alpha_3 / \lambda_3$ ratio means Group 3 accumulates a very large inventory over long operation.

## 7.4 Operating History Tracking

A key advantage of the ODE-based model is that **operating history is automatically tracked** by the state variables $D_i$. Consider two scenarios:

**Scenario A:** Reactor operates at full power for 48 hours then trips. All three groups are near equilibrium, and decay heat starts at ~7%.

**Scenario B:** Reactor operates at full power for only 2 minutes then trips. Group 1 (20s half-life) is near equilibrium, but Groups 2 and 3 have barely begun accumulating. Decay heat is much lower.

The ODE state naturally captures this difference -- there is no need for a separate "operating history" calculation or lookup table. Each group's current value $D_i$ encodes how long and at what power level the reactor has been operating.

## 7.5 Three-Timescale Behavior After Shutdown

After a trip from full-power equilibrium, the three groups decay at dramatically different rates, creating a characteristic multi-exponential heat curve:

**Group 1 (short-lived, $t_{1/2} \approx 20$ s):** Drops to 50% of its contribution in 20 seconds. Within 2 minutes ($\sim 6$ half-lives), it has essentially vanished. This group is critical for the **prompt shutdown thermal response** -- it governs the initial rapid decrease in heat production.

**Group 2 (medium-lived, $t_{1/2} \approx 30$ min):** Decays over tens of minutes. After 1 hour ($\sim 2$ half-lives), it has dropped to about 25% of its initial value. This group determines the **early cooldown** heat load and influences the rate at which coolant temperatures decrease.

**Group 3 (long-lived, $t_{1/2} \approx 10$ hr):** Persists for hours. Even after 10 hours, 50% of its contribution remains. This group dominates the **long-term cooling requirements** and determines how long active cooling must be maintained after shutdown.

**Post-shutdown timeline (from full-power equilibrium):**

| Time After Trip | Group 1 | Group 2 | Group 3 | Total $f_{decay}$ |
|-----------------|---------|---------|---------|-------------------|
| 0 s | 0.0025 | 0.023 | 0.044 | 0.0695 (7.0%) |
| 1 min | ~0.0003 | 0.0225 | 0.044 | ~0.067 (6.7%) |
| 30 min | ~0 | 0.0115 | 0.0435 | ~0.055 (5.5%) |
| 1 hr | ~0 | 0.0058 | 0.0430 | ~0.049 (4.9%) |
| 10 hr | ~0 | ~0 | 0.022 | ~0.022 (2.2%) |

These values illustrate why cooling must be maintained long after shutdown. Even 10 hours later, decay heat is over 2% of rated power -- still tens of megawatts in a large reactor.

## 7.6 Code Traceability

| Equation / Concept | Function | File |
|----|----------|------|
| $dD_i/dt = \alpha_i \cdot n - \lambda_i \cdot D_i$ | `decay_heat_derivatives(n, decay_groups, params)` | `src/simlab/physics/decay_heat.py` |
| $f_{decay} = \sum \lambda_i \cdot D_i$ | `total_decay_heat_fraction(decay_groups, params)` | `src/simlab/physics/decay_heat.py` |
| $D_{i,eq} = \alpha_i \cdot n / \lambda_i$ | `decay_heat_equilibrium(n, params)` | `src/simlab/physics/decay_heat.py` |

**Parameters** are defined in `src/simlab/constants.py` as the `DECAY_HEAT_GROUPS` list (containing $\alpha_i$ and $\lambda_i$ for each group) and propagated to `ReactorParams` fields `dh_alpha` and `dh_lambda` in `src/simlab/models/parameters.py`. The number of groups (`n_decay_groups = 3`) is also carried through `ReactorParams`.
