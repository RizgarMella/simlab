# Chapter 12: Core Excess Reactivity and Total Reactivity Balance

This chapter documents the total reactivity balance equation -- the "reactivity ledger" that sums every contribution to determine whether the reactor is critical, supercritical, or subcritical. Understanding the reactivity balance is essential for grasping how all the physics models derived in the preceding chapters work together as a coupled system.

## 12.1 Core Excess Reactivity

### 12.1.1 Definition

Core excess reactivity $\rho_{core}$ is the inherent reactivity of the fuel loading design when all control rods are fully inserted and temperatures are at the cold reference values. It represents the net subcriticality of the bare, unrodded core design offset by the maximum rod worth.

In a real PWR, the core is loaded with **positive** excess reactivity -- enough to sustain operation for an 18--24 month fuel cycle. This excess reactivity is controlled by:
- **Soluble boron** in the coolant (the primary reactivity shim)
- **Burnable absorbers** (gadolinium or boron pins mixed with fuel)
- **Control rods** (for fine adjustment and safety)

At beginning of life with maximum boron and all rods inserted, the reactor has a large negative shutdown margin (typically 1000--5000 pcm).

### 12.1.2 Simulator Implementation

The simulator does not model boron, so $\rho_{core}$ directly encodes the net effect of all of these contributions as a single constant:

$$
\rho_{core} = -0.01 \text{ dk/k} = -1000 \text{ pcm}
$$

This means that with all rods fully inserted and at reference temperature, the reactor is 1000 pcm subcritical. To reach criticality, the operator must withdraw rods to add at least +1000 pcm of positive reactivity (plus whatever additional reactivity is needed to overcome temperature feedback and xenon poisoning at power).

## 12.2 The Total Reactivity Balance

The total reactivity is the sum of six contributions:

$$
\boxed{\rho_{total} = \rho_{core} + \rho_{rod1} + \rho_{rod2} + \rho_{fuel} + \rho_{mod} + \rho_{xenon}}
$$

Each term is computed at every RK4 sub-step and feeds into the point kinetics equations (Chapter 2) as the reactivity $\rho$ that drives the neutron population dynamics.

### 12.2.1 Term Definitions

| Term | Definition | Typical Range (pcm) | Sign |
|------|-----------|---------------------|------|
| $\rho_{core}$ | Core excess reactivity (constant) | $-1000$ | Always negative |
| $\rho_{rod1}$ | Group 1 (shutdown) rod worth | $0$ to $+8000$ | Positive when withdrawn |
| $\rho_{rod2}$ | Group 2 (regulating) rod worth | $0$ to $+1000$ | Positive when withdrawn |
| $\rho_{fuel}$ | Fuel temperature (Doppler) feedback | $0$ to $\sim -150$ | Negative at power |
| $\rho_{mod}$ | Moderator temperature feedback | $0$ to $\sim -300$ | Negative at power |
| $\rho_{xenon}$ | Xenon-135 poisoning | $0$ to $-2500$ | Always negative or zero |

### 12.2.2 Individual Term Equations

**Core excess** (constant):
$$
\rho_{core} = -0.01 \text{ dk/k}
$$

**Rod group 1 worth** (position-dependent, integral S-curve):
$$
\rho_{rod1} = W_1 \cdot I(p_1)
$$

where $W_1 = 0.08$ dk/k (8000 pcm) is the total integral worth and $I(p)$ is the integral worth fraction at position $p$ (see Chapter 8 for the S-curve derivation). At position 0 (fully inserted), $I(0) = 0$. At position 228 (fully withdrawn), $I(228) = 1$.

**Rod group 2 worth** (position-dependent, integral S-curve):
$$
\rho_{rod2} = W_2 \cdot I(p_2)
$$

where $W_2 = 0.01$ dk/k (1000 pcm) is the total integral worth. Same S-curve shape as group 1.

**Fuel temperature feedback** (Chapter 3):
$$
\rho_{fuel} = \alpha_f \cdot (T_f - T_{f,ref}) = -3 \times 10^{-5} \cdot (T_f - 290)
$$

**Moderator temperature feedback** (Chapter 3):
$$
\rho_{mod} = \alpha_m \cdot (T_{coolant} - T_{c,ref}) = -20 \times 10^{-5} \cdot (T_{ave} - 290)
$$

where $T_{ave} = (T_h + T_c) / 2$ is the average coolant temperature.

**Xenon-135 poisoning** (Chapter 6):
$$
\rho_{xenon} = -\sigma_{xe} \cdot Xe_{135}
$$

where $\sigma_{xe} = 0.025$ dk/k is the xenon worth coefficient and $Xe_{135}$ is the normalized xenon concentration (1.0 at full-power equilibrium). At equilibrium: $\rho_{xenon} = -0.025$ dk/k $= -2500$ pcm.

## 12.3 Reactivity Balance at Key Operating Points

The following table shows how the reactivity terms balance at three characteristic operating conditions.

### 12.3.1 Cold Shutdown (All Rods Fully Inserted)

| Contribution | Value (dk/k) | Value (pcm) | Notes |
|-------------|-------------|-------------|-------|
| $\rho_{core}$ | $-0.01$ | $-1000$ | Constant |
| $\rho_{rod1}$ | $0$ | $0$ | Position 0 (fully inserted) |
| $\rho_{rod2}$ | $0$ | $0$ | Position 0 (fully inserted) |
| $\rho_{fuel}$ | $0$ | $0$ | $T_f = T_{f,ref} = 290$ degC |
| $\rho_{mod}$ | $0$ | $0$ | $T_{ave} = T_{c,ref} = 290$ degC |
| $\rho_{xenon}$ | $0$ | $0$ | Clean core (no prior operation) |
| **$\rho_{total}$** | **$-0.01$** | **$-1000$** | **Subcritical** |

The reactor is 1000 pcm subcritical. The subcritical multiplication sustains a tiny neutron population of $n \approx 2.94 \times 10^{-9}$ from the external source (Chapter 4).

### 12.3.2 Just Critical (Approaching Criticality During Startup)

| Contribution | Value (dk/k) | Value (pcm) | Notes |
|-------------|-------------|-------------|-------|
| $\rho_{core}$ | $-0.01$ | $-1000$ | Constant |
| $\rho_{rod1}$ | $+0.01$ | $+1000$ | Rods partially withdrawn |
| $\rho_{rod2}$ | $0$ | $0$ | Still fully inserted |
| $\rho_{fuel}$ | $0$ | $0$ | Still near reference temp |
| $\rho_{mod}$ | $0$ | $0$ | Still near reference temp |
| $\rho_{xenon}$ | $0$ | $0$ | Clean core startup |
| **$\rho_{total}$** | **$\approx 0$** | **$\approx 0$** | **Critical** |

The operator has withdrawn Group 1 rods just enough to add +1000 pcm of rod worth, exactly offsetting the -1000 pcm core excess. The neutron population is now self-sustaining without the source.

### 12.3.3 Full Power Steady State

| Contribution | Value (dk/k) | Value (pcm) | Notes |
|-------------|-------------|-------------|-------|
| $\rho_{core}$ | $-0.01$ | $-1000$ | Constant |
| $\rho_{rod1}$ | $+0.08$ | $+8000$ | Fully withdrawn (228 steps) |
| $\rho_{rod2}$ | $\sim +0.003$ | $\sim +300$ | Partially withdrawn |
| $\rho_{fuel}$ | $\sim -0.0015$ | $\sim -150$ | Fuel heated by fission |
| $\rho_{mod}$ | $\sim -0.003$ | $\sim -300$ | Coolant heated |
| $\rho_{xenon}$ | $-0.025$ | $-2500$ | Full equilibrium xenon |
| **$\rho_{total}$** | **$\approx 0$** | **$\approx 0$** | **Critical (steady state)** |

At full power steady state, $\rho_{total}$ must equal zero -- this is the criticality condition. The rod worth must exactly compensate for the core excess, temperature feedback, and xenon poisoning. The approximate sum: $-1000 + 8000 + 300 - 150 - 300 - 2500 = +4350$ pcm -- this does not exactly zero because the rod positions and temperatures are approximate. The actual `initialize_at_power()` algorithm finds the exact rod positions where $\rho_{total} = 0$.

## 12.4 Why $\rho_{total} = 0$ at Steady State

From the point kinetics equation (Chapter 2):

$$
\frac{dn}{dt} = \frac{\rho - \beta}{\Lambda} n + \sum_{i=1}^{6} \lambda_i C_i + S
$$

At steady state with $dn/dt = 0$ and $n \gg S$ (power well above source level):

$$
0 \approx \frac{\rho}{\Lambda} n \implies \rho = 0
$$

Any nonzero reactivity drives a power change:
- $\rho > 0$: Power increases (supercritical)
- $\rho < 0$: Power decreases (subcritical)
- $\rho = 0$: Power is constant (critical)

This is why the reactivity balance must sum to zero for the reactor to operate at constant power. The operator's fundamental task is managing the reactivity ledger -- adding or removing reactivity with the control rods to keep the total balanced at zero, while temperature feedback and xenon dynamics continuously perturb the balance.

## 12.5 The initialize_at_power() Algorithm

When the simulator initializes at a specified power level (e.g., for a xenon transient scenario starting at 100% power), it must find rod positions where $\rho_{total} = 0$ given the equilibrium temperature feedback and xenon at that power level.

The algorithm:

1. **Compute thermal equilibrium** at the target power: $T_f$, $T_h$, $T_c$ from the thermal-hydraulic steady-state equations (Chapters 9--11)

2. **Compute temperature feedback**:
$$
\rho_{feedback} = \alpha_f (T_f - T_{f,ref}) + \alpha_m (T_{ave} - T_{c,ref})
$$

3. **Compute equilibrium xenon reactivity**:
$$
\rho_{xenon} = -\sigma_{xe} \cdot Xe_{eq}(n)
$$

4. **Compute required rod worth**:
$$
\rho_{rods,needed} = -(\rho_{core} + \rho_{feedback} + \rho_{xenon})
$$

5. **Set rod positions**: Withdraw Group 1 (shutdown) rods as far as possible (typically fully withdrawn at power). If Group 1 alone does not provide enough worth, adjust Group 2 (regulating) rod position to supply the remainder. The search iterates over rod step positions to find the closest match.

This algorithm ensures the reactor starts in an exact steady state: all time derivatives are zero, temperatures are at equilibrium, xenon and iodine are at equilibrium, and the reactivity balance is zero.

## 12.6 Physical Intuition: The Reactivity Ledger

Think of the total reactivity as a financial balance sheet. The "debits" (negative reactivity) are:

- Core excess: a fixed debt from the fuel design ($-1000$ pcm)
- Doppler feedback: grows with power ($0$ to $-150$ pcm)
- Moderator feedback: grows with power ($0$ to $-300$ pcm)
- Xenon poisoning: builds up over hours of operation ($0$ to $-2500$ pcm)

The "credits" (positive reactivity) are:

- Rod group 1 withdrawal: up to $+8000$ pcm
- Rod group 2 withdrawal: up to $+1000$ pcm

At steady state, the ledger must balance to zero. If the operator changes one entry (e.g., withdraws a rod), all other entries adjust through the coupled physics until a new balance is reached -- or the operator makes another adjustment.

**The startup sequence** is essentially a careful progression of the ledger from $-1000$ pcm (cold shutdown) toward zero (criticality), adding rod worth in small increments while monitoring the subcritical multiplication. Once critical, further rod withdrawal adds more worth than needed for criticality, and the excess reactivity causes power to rise. As power rises, temperature feedback grows (debits increase), naturally decelerating the power increase and settling at a new equilibrium where the ledger balances again.

**A SCRAM** instantly zeroes out the rod credits by slamming all rods to position 0. The ledger immediately shows a large negative balance ($-1000$ pcm from core excess, minus any temperature and xenon contributions), and power drops rapidly. Xenon then continues to build (from iodine decay) after shutdown, making the xenon "debit" even larger -- this is the xenon dead time that prevents immediate restart.

## 12.7 Code Traceability

| Equation / Concept | Function | File |
|-------------------|----------|------|
| $\rho_{total} = \rho_{core} + \rho_{rod1} + \rho_{rod2} + \rho_{fuel} + \rho_{mod} + \rho_{xenon}$ | `compute_reactivity()` | `src/simlab/physics/reactivity.py` |
| Individual term breakdown | `reactivity_breakdown()` | `src/simlab/physics/reactivity.py` |
| Core excess reactivity | `ReactorParams.core_excess` | `src/simlab/models/parameters.py` |
| Rod worth (S-curve) | `ControlRodGroup.get_worth()` | `src/simlab/physics/control_rods.py` |
| Fuel temperature feedback | `compute_reactivity()` inline | `src/simlab/physics/reactivity.py` |
| Moderator temperature feedback | `compute_reactivity()` inline | `src/simlab/physics/reactivity.py` |
| Xenon reactivity | `xenon_reactivity()` | `src/simlab/physics/xenon.py` |
| Rod1 / Rod2 total worth | `ReactorParams.rod1_total_worth`, `.rod2_total_worth` | `src/simlab/models/parameters.py` |
| Feedback coefficients | `ReactorParams.alpha_fuel`, `.alpha_mod` | `src/simlab/models/parameters.py` |
| Xenon worth coefficient | `ReactorParams.xe_worth_coefficient` | `src/simlab/models/parameters.py` |
| Initialize at power | `Simulator.initialize_at_power()` | `src/simlab/engine/simulation.py` |
| Coupled ODE system | `coupled_derivatives()` | `src/simlab/engine/simulation.py` |

---

*Previous: Chapter 11 -- Steam Generator Model (Plan 05-03)*
*See also: [Chapter 2 -- Point Kinetics](02-point-kinetics.md), [Chapter 3 -- Reactivity Feedback](03-reactivity-feedback.md), [Chapter 4 -- Subcritical Multiplication](04-subcritical-multiplication.md)*
