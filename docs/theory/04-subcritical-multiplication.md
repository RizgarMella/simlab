# Chapter 4: Subcritical Multiplication and Neutron Source

This chapter derives the subcritical multiplication process that governs neutron behavior during reactor startup, when the reactor is subcritical ($k_{eff} < 1$, $\rho < 0$) and the neutron population is sustained only by an external source and the multiplying properties of the fuel.

## 4.1 Subcritical Equilibrium from Point Kinetics

Consider the point kinetics equations (Chapter 2) at steady state with a constant negative reactivity $\rho < 0$:

$$
\frac{dn}{dt} = 0 = \frac{\rho - \beta}{\Lambda} \, n + \sum_{i=1}^{6} \lambda_i C_i + S
$$

$$
\frac{dC_i}{dt} = 0 = \frac{\beta_i}{\Lambda} \, n - \lambda_i C_i
$$

From the precursor equation at equilibrium:

$$
C_{i,eq} = \frac{\beta_i \, n}{\Lambda \, \lambda_i}
$$

Substituting into the neutron equation:

$$
0 = \frac{\rho - \beta}{\Lambda} n + \sum_{i=1}^{6} \lambda_i \cdot \frac{\beta_i n}{\Lambda \lambda_i} + S
$$

$$
0 = \frac{\rho - \beta}{\Lambda} n + \frac{\beta}{\Lambda} n + S
$$

$$
0 = \frac{\rho}{\Lambda} n + S
$$

Solving for the equilibrium neutron population:

$$
\boxed{n_{eq} = -\frac{S \Lambda}{\rho} = \frac{S \Lambda}{|\rho|}}
$$

where the last form uses $\rho < 0$ (subcritical) so $|\rho| = -\rho$.

This is the fundamental result of subcritical multiplication: the equilibrium neutron population is proportional to the source strength and inversely proportional to the magnitude of the negative reactivity. As $|\rho|$ decreases (approaching criticality), $n_{eq}$ increases -- the core "amplifies" the source more and more.

## 4.2 The Subcritical Multiplication Factor

The same result can be expressed using the multiplication factor $M$. Starting from the definition of $k_{eff}$:

$$
k_{eff} = \frac{1}{1 - \rho}
$$

(valid for small $\rho$; more precisely $\rho = (k-1)/k$ gives $k = 1/(1-\rho)$), the subcritical multiplication factor is:

$$
\boxed{M = \frac{1}{1 - k_{eff}}}
$$

For a source emitting $S_{eff}$ neutrons per second, each generation of neutrons is multiplied by $k_{eff}$. The total steady-state population is the geometric series:

$$
n = S_{eff} + S_{eff} \cdot k_{eff} + S_{eff} \cdot k_{eff}^2 + \ldots = \frac{S_{eff}}{1 - k_{eff}} = M \cdot S_{eff}
$$

When $k_{eff} = 0.99$ ($\rho = -0.0101$): $M = 100$ -- the source is multiplied 100-fold.
When $k_{eff} = 0.999$ ($\rho = -0.001$): $M = 1000$ -- the source is multiplied 1000-fold.
When $k_{eff} = 1.0$ ($\rho = 0$): $M \to \infty$ -- the reactor is critical and the steady-state population is no longer determined by the source.

## 4.3 The 1/M Method for Criticality Approach

During reactor startup, operators use the **1/M plot** method to predict when criticality will be reached. The principle is simple: if $M = 1/(1 - k_{eff})$, then:

$$
\frac{1}{M} = 1 - k_{eff}
$$

As control rods are withdrawn (increasing $k_{eff}$), the measured count rate (proportional to $M$) increases, and $1/M$ decreases linearly toward zero. Operators plot $1/M$ vs. rod position after each rod withdrawal and extrapolate to find the position where $1/M = 0$ -- the estimated critical position.

In practice:
1. Record the source range count rate $CR_0$ before the first rod withdrawal
2. After each rod withdrawal step, record the new count rate $CR$
3. Plot $1/M = CR_0 / CR$ vs. rod position (in steps)
4. Extrapolate the trend to $1/M = 0$

The 1/M plot provides the operator with advance warning of how many more rod steps remain until criticality. This method is a fundamental safety procedure for reactor startups.

In the simulator, the source range detector reading during startup directly reflects the subcritical multiplication level. As the operator withdraws rods and approaches criticality, the CPS (counts per second) reading increases rapidly -- this IS the subcritical multiplication in action. Source range detector readings are the operator's primary indication of multiplication during the approach to critical.

## 4.4 Cold Shutdown Equilibrium in the Simulator

The simulator initializes at cold shutdown with all rods fully inserted. In this state, the only reactivity contribution is the core excess reactivity:

$$
\rho = \rho_{core} = -0.01 \text{ dk/k} \quad (-1000 \text{ pcm})
$$

Temperature feedback is zero (all temperatures at reference), xenon is zero (cold, clean core), and rod worth is zero (all rods at position 0 = fully inserted).

The normalized source strength is:

$$
S = \frac{P_{source}}{P_{rated}} = \frac{10^3}{3.4 \times 10^9} \approx 2.94 \times 10^{-7}
$$

Applying the subcritical equilibrium formula:

$$
n_{shutdown} = \frac{S \cdot \Lambda}{|\rho_{core}|} = \frac{2.94 \times 10^{-7} \times 10^{-4}}{0.01}
$$

$$
\boxed{n_{shutdown} = 2.94 \times 10^{-9}}
$$

This is an extraordinarily small neutron population -- about 3 billionths of rated power, or roughly 10 watts out of 3400 MW. Yet this is nonzero and detectable by the source range instruments, which read in counts per second (CPS) and can detect down to $n \sim 10^{-8}$ fractional power.

The subcritical multiplication factor at this point:

$$
M = \frac{n_{shutdown}}{S} = \frac{\Lambda}{|\rho_{core}|} = \frac{10^{-4}}{0.01} = 0.01
$$

Wait -- this seems low. The apparent low multiplication is because $S$ here is already normalized (it includes the effect of the source being expressed as fractional power). The actual multiplication of the physical neutron source is:

$$
M_{physical} = \frac{1}{1 - k_{eff}} \approx \frac{1}{|\rho|} = \frac{1}{0.01} = 100
$$

The source is being multiplied 100-fold by the subcritical core.

## 4.5 Why Core Excess Reactivity is Needed

The core excess reactivity parameter ($\rho_{core} = -0.01$ dk/k) plays a critical role in the simulator's physics. Without it, consider what happens with all rods fully inserted:

- Rod worth at position 0 = 0 dk/k (rods provide zero worth when fully inserted, by definition)
- Temperature feedback = 0 (at reference temperature)
- Xenon = 0 (cold, clean core)
- Total reactivity = 0 dk/k -- **exactly critical!**

This would mean the reactor is critical even with all rods in, which is:
1. **Physically unrealistic**: A real reactor is designed to be subcritical with all rods inserted (shutdown margin)
2. **Numerically problematic**: The subcritical equilibrium formula has $\rho$ in the denominator; $\rho = 0$ gives $n \to \infty$
3. **Operationally nonsensical**: There would be no meaningful startup procedure -- the reactor would be critical from the initial state

The core excess reactivity of $-1000$ pcm provides:
- **Realistic shutdown margin**: The reactor starts subcritical and must withdraw rods to reach criticality
- **Visible subcritical multiplication**: Operators can watch the CPS reading increase as rods come out
- **Meaningful SCRAM shutdown**: Inserting rods returns the reactor to a deeply subcritical state
- **Numerical stability**: The RK4 integrator has a well-defined equilibrium to converge to

In a real PWR, the core is loaded with **positive** excess reactivity (to sustain a full fuel cycle), which is held down by boron, control rods, and burnable absorbers. At cold shutdown with maximum boron and all rods in, the shutdown margin is typically 1000--5000 pcm. The simulator's $-1000$ pcm captures this concept directly as a single parameter.

## 4.6 Precursor Equilibrium at Shutdown

At cold shutdown, the precursors are at equilibrium for the very low shutdown neutron level:

$$
C_{i,shutdown} = \frac{\beta_i \, n_{shutdown}}{\Lambda \, \lambda_i}
$$

For group 1 (the slowest precursors):

$$
C_{1,shutdown} = \frac{0.000215 \times 2.94 \times 10^{-9}}{10^{-4} \times 0.0124} = 5.10 \times 10^{-7}
$$

These are extremely small values, reflecting the near-zero fission rate at shutdown. As the operator withdraws rods and approaches criticality, both $n$ and the precursor concentrations grow together, maintaining the equilibrium ratio until the reactor transitions to self-sustaining criticality.

## 4.7 Physical Intuition

**Subcritical multiplication is the canary in the coal mine.** During reactor startup, the operator cannot directly measure $k_{eff}$ -- it is a theoretical quantity. What the operator CAN measure is the neutron count rate from the source range detectors, and this count rate is directly proportional to the subcritical multiplication factor $M$.

As control rods are withdrawn step by step:
- Each step adds a small positive reactivity
- The subcritical multiplication increases
- The count rate rises accordingly
- The rate of count rate increase accelerates as criticality approaches

This accelerating increase is the operator's primary indication that criticality is near. If the count rate suddenly stops increasing after a rod withdrawal, something is wrong (e.g., the detector may have saturated or failed). If it increases much faster than expected, the core may be more reactive than predicted.

The 1/M plot extrapolation provides a quantitative prediction of the critical rod position, allowing the operator to proceed with confidence while maintaining safety margins.

## 4.8 Code Traceability

| Equation / Concept | Function | File |
|-------------------|----------|------|
| $n_{eq} = S \Lambda / |\rho|$ | `ReactorState.cold_shutdown()` | `src/simlab/models/reactor_state.py` |
| $S = \text{source} / \text{rated\_power}$ | `cold_shutdown()` (inline) | `src/simlab/models/reactor_state.py` |
| $C_{i,eq} = \beta_i n / (\Lambda \lambda_i)$ | `cold_shutdown()` (inline) | `src/simlab/models/reactor_state.py` |
| Core excess reactivity $\rho_{core}$ | `ReactorParams.core_excess` | `src/simlab/models/parameters.py` |
| Source strength | `ReactorParams.source` | `src/simlab/models/parameters.py` |
| Rated power (for normalization) | `ReactorParams.rated_power` | `src/simlab/models/parameters.py` |
| Prompt generation time $\Lambda$ | `ReactorParams.Lambda` | `src/simlab/models/parameters.py` |

---

*Previous: [Chapter 3 -- Reactivity Feedback](03-reactivity-feedback.md)*
*Next: Chapter 5 -- Neutron Detectors and Instrumentation (Plan 05-02)*
