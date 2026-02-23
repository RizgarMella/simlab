# Chapter 6: Fission Product Poisoning: Xenon-135 and Samarium-149

## Overview

Xenon-135 is the most potent neutron absorber among all fission products, with a thermal microscopic absorption cross section of approximately $2.65 \times 10^6$ barns (where 1 barn = $10^{-24}$ cm$^2$). For comparison, the fission cross section of U-235 is about 580 barns -- xenon-135 is roughly 4,500 times more absorptive per atom. Even though xenon-135 is present in only trace quantities, its extraordinary cross section makes it the dominant fission product poison, responsible for roughly 2500 pcm of negative reactivity at full-power equilibrium.

Xenon-135 is produced through a two-step process: fission creates iodine-135 (among other products), which then beta-decays to xenon-135. This coupled production-decay chain creates time-dependent behavior that significantly affects reactor operations, particularly after power changes and shutdowns.

## 6.1 The I-135 / Xe-135 Decay Chain

### Physical Equations (Bateman Equations)

**Iodine-135** is produced directly from fission and removed only by radioactive decay to xenon-135:

$$
\frac{dI}{dt} = \gamma_I \Sigma_f \phi - \lambda_I I
$$

where:
- $\gamma_I = 0.0639$ is the cumulative I-135 fission yield (fraction of fissions producing I-135)
- $\Sigma_f \phi$ is the macroscopic fission rate (fissions per unit volume per second)
- $\lambda_I = \frac{\ln 2}{t_{1/2}^I} = \frac{0.693}{6.57 \text{ hr}} \approx 2.93 \times 10^{-5}$ s$^{-1}$ is the I-135 decay constant

**Xenon-135** has four terms in its rate equation -- two production mechanisms and two removal mechanisms:

$$
\frac{dXe}{dt} = \underbrace{\gamma_{Xe} \Sigma_f \phi}_{\text{direct from fission}} + \underbrace{\lambda_I I}_{\text{from I-135 decay}} - \underbrace{\lambda_{Xe} Xe}_{\text{radioactive decay}} - \underbrace{\sigma_a \phi \, Xe}_{\text{neutron absorption}}
$$

where:
- $\gamma_{Xe} = 0.0023$ is the direct Xe-135 fission yield
- $\lambda_{Xe} = \frac{\ln 2}{9.14 \text{ hr}} \approx 2.11 \times 10^{-5}$ s$^{-1}$ is the Xe-135 decay constant
- $\sigma_a \approx 2.65 \times 10^6$ barns is the Xe-135 microscopic absorption cross section
- $\phi$ is the neutron flux

**Note on the two removal pathways:** Xenon-135 is removed both by radioactive decay (to cesium-135, which is essentially stable) and by neutron absorption (which "burns out" the xenon by transmuting it to xenon-136). At high power, neutron absorption dominates; at low power or after shutdown, radioactive decay dominates. This power-dependent competition between removal pathways is what creates the complex post-shutdown xenon transient.

## 6.2 Normalized Form (Simulator Equations)

Working with absolute concentrations ($\Sigma_f \phi$ in atoms/cm$^3$/s, etc.) would require tracking core-average flux and macroscopic cross sections. Instead, the simulator uses a **normalized dimensionless formulation** where both $I_{135}$ and $Xe_{135}$ are calibrated so that at full-power equilibrium ($n = 1.0$), both equal exactly $1.0$.

### Calibration of Effective Rate Constants

**Step 1: Iodine production rate.** We want $I_{eq} = 1.0$ when $n = 1.0$. Setting $dI/dt = 0$:

$$
\gamma_I^{eff} \cdot n = \lambda_I \cdot I_{eq}
$$

With $I_{eq} = 1.0$ at $n = 1.0$:

$$
\boxed{\gamma_I^{eff} = \lambda_I \approx 2.93 \times 10^{-5} \text{ s}^{-1}}
$$

**Step 2: Direct xenon production rate.** The ratio of direct xenon yield to iodine yield is preserved:

$$
\boxed{\gamma_{Xe}^{eff} = \frac{\gamma_{Xe}}{\gamma_I} \cdot \gamma_I^{eff} = \frac{0.0023}{0.0639} \cdot \lambda_I \approx 1.055 \times 10^{-6} \text{ s}^{-1}}
$$

**Step 3: Effective absorption coefficient.** We want $Xe_{eq} = 1.0$ when $n = 1.0$. Setting $dXe/dt = 0$ at equilibrium:

$$
(\gamma_I^{eff} + \gamma_{Xe}^{eff}) \cdot n = (\lambda_{Xe} + \sigma^{eff} \cdot n) \cdot Xe_{eq}
$$

With $Xe_{eq} = 1.0$ at $n = 1.0$:

$$
\sigma^{eff} = \gamma_I^{eff} + \gamma_{Xe}^{eff} - \lambda_{Xe}
$$

$$
\boxed{\sigma^{eff} = \lambda_I + \frac{\gamma_{Xe}}{\gamma_I} \lambda_I - \lambda_{Xe} \approx 8.27 \times 10^{-6} \text{ s}^{-1}}
$$

### Normalized Rate Equations

With these effective constants, the simulator's xenon/iodine system is:

$$
\frac{dI}{dt} = \gamma_I^{eff} \cdot n - \lambda_I \cdot I
$$

$$
\frac{dXe}{dt} = \gamma_{Xe}^{eff} \cdot n + \lambda_I \cdot I - \lambda_{Xe} \cdot Xe - \sigma^{eff} \cdot n \cdot Xe
$$

These equations have the same mathematical structure as the physical Bateman equations but operate in normalized units. The neutron population $n$ is also normalized ($n = 1.0$ at full power), making all quantities dimensionless.

## 6.3 Equilibrium Concentrations

At steady state ($dI/dt = 0$ and $dXe/dt = 0$), the equilibrium concentrations are:

**Iodine equilibrium:**

$$
I_{eq} = \frac{\gamma_I^{eff} \cdot n}{\lambda_I}
$$

By calibration ($\gamma_I^{eff} = \lambda_I$), this simplifies to $I_{eq} = n$. At full power, $I_{eq} = 1.0$.

**Xenon equilibrium:**

$$
Xe_{eq} = \frac{(\gamma_I^{eff} + \gamma_{Xe}^{eff}) \cdot n}{\lambda_{Xe} + \sigma^{eff} \cdot n}
$$

At $n = 1.0$:

$$
Xe_{eq} = \frac{\gamma_I^{eff} + \gamma_{Xe}^{eff}}{\lambda_{Xe} + \sigma^{eff}} = \frac{\lambda_{Xe} + \sigma^{eff}}{\lambda_{Xe} + \sigma^{eff}} = 1.0
$$

where the numerator simplifies because $\gamma_I^{eff} + \gamma_{Xe}^{eff} = \lambda_{Xe} + \sigma^{eff}$ by the calibration of $\sigma^{eff}$.

**Power dependence:** Xenon equilibrium is not linear in $n$. At low power, the denominator is dominated by $\lambda_{Xe}$ (radioactive decay), giving nearly linear behavior. At high power, $\sigma^{eff} \cdot n$ dominates (neutron absorption burnout), and xenon equilibrium saturates. This saturation effect means that doubling power does not double xenon concentration -- the additional neutrons burn out the additional xenon.

## 6.4 Xenon Reactivity

The reactivity contribution of xenon-135 is proportional to its concentration:

$$
\rho_{xenon} = -\text{xe\_worth\_coefficient} \times Xe_{135}
$$

With the default coefficient:

$$
\rho_{xenon} = -0.025 \times Xe_{135} \quad \text{(dk/k)}
$$

At full-power equilibrium ($Xe_{135} = 1.0$):

$$
\rho_{xenon} = -0.025 \text{ dk/k} = -2500 \text{ pcm}
$$

This is a substantial negative reactivity -- for context, the total delayed neutron fraction $\beta$ for U-235 is only about 650 pcm. The xenon worth exceeds $\beta$ by nearly a factor of 4, meaning xenon dynamics can easily overwhelm the delayed neutron margin.

## 6.5 The Magic Time Scaler

### The Problem

Real xenon transients unfold over hours. After a reactor trip from full power, xenon peaks at roughly 11 hours and the "xenon dead time" (where restart is impossible) can last 20-30 hours. This timescale is completely impractical for interactive play in a training simulator.

### The Solution

All rate constants in the xenon/iodine system are multiplied by a single factor, `xenon_speed`:

$$
\frac{dI}{dt} = \gamma_I^{eff} \cdot S \cdot n - \lambda_I \cdot S \cdot I
$$

$$
\frac{dXe}{dt} = \gamma_{Xe}^{eff} \cdot S \cdot n + \lambda_I \cdot S \cdot I - \lambda_{Xe} \cdot S \cdot Xe - \sigma^{eff} \cdot S \cdot n \cdot Xe
$$

where $S$ = `xenon_speed` (default = 60).

### Proof: Equilibrium is Speed-Independent

At equilibrium, $dI/dt = 0$:

$$
\gamma_I^{eff} \cdot S \cdot n = \lambda_I \cdot S \cdot I_{eq}
$$

The factor $S$ appears on both sides and cancels:

$$
I_{eq} = \frac{\gamma_I^{eff} \cdot n}{\lambda_I}
$$

Similarly, at $dXe/dt = 0$:

$$
\gamma_{Xe}^{eff} \cdot S \cdot n + \lambda_I \cdot S \cdot I_{eq} = \lambda_{Xe} \cdot S \cdot Xe_{eq} + \sigma^{eff} \cdot S \cdot n \cdot Xe_{eq}
$$

Factor $S$ from every term:

$$
S \left[ \gamma_{Xe}^{eff} \cdot n + \lambda_I \cdot I_{eq} \right] = S \left[ (\lambda_{Xe} + \sigma^{eff} \cdot n) \cdot Xe_{eq} \right]
$$

Cancel $S$:

$$
Xe_{eq} = \frac{(\gamma_I^{eff} + \gamma_{Xe}^{eff}) \cdot n}{\lambda_{Xe} + \sigma^{eff} \cdot n}
$$

The equilibrium concentrations are identical regardless of the speed factor. Only the **rate of approach** to equilibrium changes.

### Why ALL Terms Must Be Scaled

**The critical pitfall:** If only the decay constants ($\lambda_I$, $\lambda_{Xe}$) were scaled while leaving production rates unscaled, the equilibrium would shift. Consider iodine with only $\lambda_I$ scaled:

$$
\frac{dI}{dt} = \gamma_I^{eff} \cdot n - \lambda_I \cdot S \cdot I
$$

At equilibrium: $I_{eq} = \frac{\gamma_I^{eff} \cdot n}{\lambda_I \cdot S}$ -- this depends on $S$, giving incorrect equilibrium.

By scaling **every** rate constant by the same factor, the speed multiplier is effectively a change of the time variable $\tau = S \cdot t$. The system evolves along the exact same trajectory in concentration space, just faster. This is mathematically equivalent to saying "1 second of simulator time represents $S$ seconds of real reactor time" for the xenon subsystem.

### Default Scaling

With `xenon_speed = 60`:
- The $\sim$11-hour xenon peak occurs at $\sim$11 minutes of simulator time
- The $\sim$24-hour return to baseline happens in $\sim$24 minutes
- Equilibrium concentrations and reactivity worth remain physically correct

## 6.6 Post-Shutdown Xenon Transient

After a reactor trip (power drops to $n \approx 0$), the xenon system exhibits characteristic transient behavior:

1. **Iodine decay begins immediately.** With no fission to produce new iodine ($n = 0$), the $\gamma_I^{eff} \cdot n$ production term vanishes and iodine decays exponentially with its 6.57-hour half-life.

2. **Xenon initially increases.** Although fission production of xenon stops, iodine continues decaying into xenon ($\lambda_I \cdot I$ term remains). Meanwhile, the neutron absorption removal term ($\sigma^{eff} \cdot n \cdot Xe$) vanishes because $n \approx 0$. With production continuing and one removal pathway gone, xenon concentration rises.

3. **Xenon peaks at about 11 hours** (real time). The peak concentration can reach 1.5-2.0 times the equilibrium value (depending on the prior power level), producing xenon reactivity worth that may significantly exceed 2500 pcm.

4. **"Xenon dead time."** During the peak, the negative xenon reactivity may exceed the positive reactivity available from withdrawing all control rods. The reactor cannot be restarted until xenon decays sufficiently -- this period is called the "xenon dead time" and can last many hours.

5. **Xenon eventually decays.** With no new production (iodine is depleted), xenon decays with its 9.14-hour half-life, eventually returning to zero.

This xenon transient is one of the most operationally significant phenomena in reactor physics. It constrains restart timing after a trip, affects load-following capability, and can cause spatial power oscillations in large reactor cores.

## 6.7 Code Traceability

### Function Mapping

| Equation / Concept | Function | File |
|----|----------|------|
| $dI/dt$, $dXe/dt$ (scaled) | `xenon_derivatives(n, I_135, Xe_135, params, xenon_speed)` | `src/simlab/physics/xenon.py` |
| $I_{eq}$, $Xe_{eq}$ | `xenon_equilibrium(n, params)` | `src/simlab/physics/xenon.py` |
| $\rho_{xenon}$ | `xenon_reactivity(Xe_135, params)` | `src/simlab/physics/xenon.py` |

### Parameter Calibration Chain

The xenon parameters flow through the codebase as follows:

1. **Physical constants** are defined in `src/simlab/constants.py`:
   - `LAMBDA_IODINE` ($\lambda_I$): computed from `IODINE_HALF_LIFE = 6.57 * 3600` s
   - `LAMBDA_XENON` ($\lambda_{Xe}$): computed from `XENON_HALF_LIFE = 9.14 * 3600` s
   - `GAMMA_IODINE = 0.0639` (cumulative I-135 yield)
   - `GAMMA_XENON = 0.0023` (direct Xe-135 yield)
   - `XENON_WORTH_FULL_POWER = 0.025` dk/k

2. **Effective rate constants** are calibrated in `src/simlab/models/parameters.py` (`ReactorParams`):
   - `gamma_I_eff = LAMBDA_IODINE` (so $I_{eq} = 1.0$ at $n = 1.0$)
   - `gamma_Xe_eff = (0.0023 / 0.0639) * LAMBDA_IODINE` (preserves yield ratio)
   - `sigma_eff = LAMBDA_IODINE + (0.0023 / 0.0639) * LAMBDA_IODINE - LAMBDA_XENON` (so $Xe_{eq} = 1.0$ at $n = 1.0$)
   - `xe_worth_coefficient = 0.025` (maps normalized Xe to dk/k)
   - `xenon_speed = 60.0` (default time compression factor)

3. **ODE integration** occurs in `xenon_derivatives()`, which scales all rate constants by `xenon_speed` before computing the derivatives. The function returns $(dI/dt, \, dXe/dt)$ for integration by the main simulation loop's RK4 solver.

## 6.8 Samarium-149 Overview

Samarium-149 is the **second most important fission product poison** in a nuclear reactor. While its thermal neutron absorption cross section ($\sigma_a \approx 40{,}140$ barns) is far smaller than xenon-135's ($\sim 2.65 \times 10^6$ barns), samarium-149 has a unique property that gives it outsized operational significance: **samarium-149 is a stable isotope**. It does not undergo radioactive decay.

This stability has profound consequences:
- Samarium-149 is produced by the beta decay of promethium-149 (half-life 53.08 hours), which is itself a fission product
- Once produced, samarium-149 is removed **only** by neutron absorption -- there is no radioactive decay term
- At equilibrium, samarium-149 contributes approximately $-700$ pcm of negative reactivity (compared to $-2500$ pcm for xenon-135)
- After shutdown, samarium-149 builds **monotonically** because the promethium-149 inventory decays into samarium-149 with no removal mechanism (no neutron flux, no radioactive decay)

This behavior contrasts sharply with xenon-135, which peaks and then decays after shutdown due to its 9.14-hour half-life.

## 6.9 The Pm-149 / Sm-149 Decay Chain

### Physical Equations (Bateman Equations)

**Promethium-149** is produced directly from fission and removed only by radioactive decay to samarium-149:

$$
\frac{dPm}{dt} = \gamma_{Pm} \Sigma_f \phi - \lambda_{Pm} \cdot Pm
$$

where:
- $\gamma_{Pm}$ is the cumulative Pm-149 fission yield
- $\Sigma_f \phi$ is the macroscopic fission rate
- $\lambda_{Pm} = \frac{\ln 2}{53.08 \text{ hr}} \approx 3.63 \times 10^{-6}$ s$^{-1}$ is the Pm-149 decay constant

**Samarium-149** has only two terms -- one production and one removal:

$$
\frac{dSm}{dt} = \underbrace{\lambda_{Pm} \cdot Pm}_{\text{from Pm-149 decay}} - \underbrace{\sigma_{Sm} \phi \cdot Sm}_{\text{neutron absorption}}
$$

**Critical difference from xenon:** There is **no** $\lambda_{Sm} \cdot Sm$ radioactive decay term. Samarium-149 is stable. Compare with the xenon equation (Section 6.1), which has both $\lambda_{Xe} \cdot Xe$ decay and $\sigma_a \phi \cdot Xe$ absorption removal terms. This single missing term is what gives samarium its distinctive behavior: power-independent equilibrium and monotonic post-shutdown buildup.

## 6.10 Normalized Form (Simulator Equations)

Following the same normalization strategy as xenon (Section 6.2), the simulator uses dimensionless variables calibrated so that at full-power equilibrium ($n = 1.0$), both $Pm_{149} = 1.0$ and $Sm_{149} = 1.0$.

### Calibration of Effective Rate Constants

**Step 1: Promethium production rate.** We want $Pm_{eq} = 1.0$ when $n = 1.0$. Setting $dPm/dt = 0$:

$$
\gamma_{Pm}^{eff} \cdot n = \lambda_{Pm} \cdot Pm_{eq}
$$

With $Pm_{eq} = 1.0$ at $n = 1.0$:

$$
\boxed{\gamma_{Pm}^{eff} = \lambda_{Pm} \approx 3.63 \times 10^{-6} \text{ s}^{-1}}
$$

**Step 2: Effective absorption coefficient.** We want $Sm_{eq} = 1.0$ when $n = 1.0$. Setting $dSm/dt = 0$ at equilibrium:

$$
\lambda_{Pm} \cdot Pm_{eq} = \sigma_{Sm}^{eff} \cdot n \cdot Sm_{eq}
$$

With $Pm_{eq} = 1.0$, $Sm_{eq} = 1.0$ at $n = 1.0$:

$$
\boxed{\sigma_{Sm}^{eff} = \lambda_{Pm} \approx 3.63 \times 10^{-6} \text{ s}^{-1}}
$$

### Normalized Rate Equations

With the magic time scaler $S_{Sm}$ = `samarium_speed` (default = 360):

$$
\frac{dPm}{dt} = \gamma_{Pm}^{eff} \cdot S_{Sm} \cdot n - \lambda_{Pm} \cdot S_{Sm} \cdot Pm
$$

$$
\frac{dSm}{dt} = \lambda_{Pm} \cdot S_{Sm} \cdot Pm - \sigma_{Sm}^{eff} \cdot S_{Sm} \cdot n \cdot Sm
$$

These are ODE-coupled state variables: $Pm_{149} = y[15]$ and $Sm_{149} = y[16]$ in the 17-element state vector.

The `samarium_speed` default of 360 (vs. xenon's 60) reflects the longer real-world timescale of samarium dynamics. The Pm-149 half-life (53.08 hours) is much longer than iodine-135's (6.57 hours), and samarium equilibrium takes approximately 500 hours (vs. xenon's ~40 hours). The 360x compression brings samarium equilibrium to approximately 1.4 hours of simulator time.

## 6.11 Equilibrium Concentrations

At steady state ($dPm/dt = 0$ and $dSm/dt = 0$):

**Promethium equilibrium:**

$$
Pm_{eq} = \frac{\gamma_{Pm}^{eff} \cdot n}{\lambda_{Pm}}
$$

By calibration ($\gamma_{Pm}^{eff} = \lambda_{Pm}$), this simplifies to $Pm_{eq} = n$. At full power, $Pm_{eq} = 1.0$. Promethium equilibrium is proportional to power, exactly like iodine-135.

**Samarium equilibrium:**

$$
\boxed{Sm_{eq} = \frac{\gamma_{Pm}^{eff}}{\sigma_{Sm}^{eff}} = \frac{\lambda_{Pm}}{\lambda_{Pm}} = 1.0}
$$

**KEY INSIGHT: Samarium equilibrium is INDEPENDENT of power level.** The power factor $n$ cancels because both the production path (fission $\rightarrow$ Pm $\rightarrow$ Sm) and the removal path (neutron absorption of Sm) scale with neutron flux. At 50% power, $Sm_{eq} = 1.0$. At 100% power, $Sm_{eq} = 1.0$. This is a direct consequence of having no radioactive decay term.

Contrast with xenon, where $Xe_{eq} = (\gamma_I^{eff} + \gamma_{Xe}^{eff}) \cdot n / (\lambda_{Xe} + \sigma^{eff} \cdot n)$ depends on $n$ because the $\lambda_{Xe}$ decay term does not scale with flux.

### Samarium Reactivity at Equilibrium

$$
\rho_{Sm} = -\omega_{Sm} \cdot Sm_{149}
$$

where $\omega_{Sm}$ = `sm_worth_coefficient` = $0.007$ dk/k. At equilibrium ($Sm_{149} = 1.0$):

$$
\boxed{\rho_{Sm} = -0.007 \text{ dk/k} = -700 \text{ pcm}}
$$

## 6.12 Post-Shutdown Behavior

After a reactor shutdown ($n \rightarrow 0$), the samarium system exhibits behavior fundamentally different from xenon:

**Promethium-149 decays away.** With no fission ($n = 0$), the production term $\gamma_{Pm}^{eff} \cdot n$ vanishes. Promethium decays exponentially with its 53.08-hour half-life:

$$
Pm(t) = Pm_0 \cdot e^{-\lambda_{Pm} t}
$$

**Samarium-149 builds monotonically.** After shutdown:

$$
\frac{dSm}{dt} = \lambda_{Pm} \cdot Pm - \sigma_{Sm}^{eff} \cdot \underbrace{n}_{= 0} \cdot Sm = \lambda_{Pm} \cdot Pm \geq 0
$$

With $n = 0$, the neutron absorption removal term vanishes entirely. And because samarium-149 is stable, there is no radioactive decay term. Samarium can only **increase** after shutdown.

All of the promethium-149 inventory eventually decays to samarium-149. The final samarium concentration after complete promethium decay is:

$$
Sm_{\infty} = Sm_0 + Pm_0
$$

At full-power equilibrium ($Sm_0 = 1.0$, $Pm_0 = 1.0$), the post-shutdown samarium rises to $Sm_{\infty} = 2.0$, representing $-1400$ pcm of samarium poisoning.

### Contrast with Xenon Post-Shutdown Behavior

| Property | Xenon-135 | Samarium-149 |
|----------|-----------|--------------|
| Post-shutdown behavior | Peak at ~11 hr, then decay | Monotonic buildup, no peak |
| Physical reason | Xe decays ($\lambda_{Xe} \cdot Xe$) | Sm is stable (no decay) |
| Maximum concentration | ~1.5--2.0x equilibrium (transient peak) | ~2.0x equilibrium (permanent) |
| Return to equilibrium | ~24--48 hours (decays away) | Only when reactor restarts (neutron absorption resumes) |
| Restart impact | Xenon dead time (~20--30 hr at peak) | Permanent poisoning until burnout |

This is why restart after a long shutdown requires dealing with **maximum samarium poisoning** -- unlike xenon, which eventually decays away, samarium stays at its elevated level indefinitely until the reactor produces neutrons again to burn it out.

## 6.13 Samarium Code Traceability

### Function Mapping

| Equation / Concept | Function | File |
|----|----------|------|
| $dPm/dt$, $dSm/dt$ (scaled) | `samarium_derivatives(n, Pm_149, Sm_149, params, samarium_speed)` | `src/simlab/physics/samarium.py` |
| $Pm_{eq}$, $Sm_{eq}$ | `samarium_equilibrium(n, params)` | `src/simlab/physics/samarium.py` |
| $\rho_{Sm}$ | `samarium_reactivity(Sm_149, params)` | `src/simlab/physics/samarium.py` |

### Parameter Calibration Chain

The samarium parameters flow through the codebase as follows:

1. **Physical constants** are defined in `src/simlab/constants.py`:
   - `LAMBDA_PM149` ($\lambda_{Pm}$): computed from `PM149_HALF_LIFE = 53.08 * 3600` s
   - `SM149_WORTH_FULL_POWER = 0.007` dk/k (700 pcm at equilibrium)

2. **Effective rate constants** are calibrated in `src/simlab/models/parameters.py` (`ReactorParams`):
   - `gamma_Pm_eff = LAMBDA_PM149` (so $Pm_{eq} = 1.0$ at $n = 1.0$)
   - `sigma_Sm_eff = LAMBDA_PM149` (so $Sm_{eq} = 1.0$ at $n = 1.0$)
   - `sm_worth_coefficient = 0.007` (maps normalized Sm to dk/k)
   - `samarium_speed = 360.0` (default time compression factor)

3. **ODE integration** occurs in `samarium_derivatives()`, which scales all rate constants by `samarium_speed` before computing the derivatives. The function returns $(dPm/dt, \, dSm/dt)$ for integration by the main simulation loop's RK4 solver as elements $y[15]$ and $y[16]$ of the 17-element state vector.

---

*Previous: [Chapter 5 -- Neutron Detectors and Instrumentation](05-neutron-detectors.md)*
*Next: [Chapter 7 -- Decay Heat](07-decay-heat.md)*
