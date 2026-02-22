# Chapter 3: Reactivity Feedback

This chapter derives the two temperature-dependent reactivity feedback mechanisms implemented in the simulator: the Fuel Temperature Coefficient (Doppler coefficient) and the Moderator Temperature Coefficient (MTC). Together, these feedback mechanisms create a self-regulating "natural thermostat" that is fundamental to the inherent safety of pressurized water reactors.

## 3.1 Reactivity Definition

Reactivity $\rho$ quantifies how far the reactor is from exact criticality. It is defined in terms of the effective neutron multiplication factor $k_{eff}$:

$$
\boxed{\rho = \frac{k_{eff} - 1}{k_{eff}}}
$$

where $k_{eff}$ is the ratio of neutron production to neutron loss (absorption + leakage) per generation:

- $k_{eff} = 1$: critical ($\rho = 0$) -- neutron population is constant
- $k_{eff} > 1$: supercritical ($\rho > 0$) -- neutron population is increasing
- $k_{eff} < 1$: subcritical ($\rho < 0$) -- neutron population is decreasing

### 3.1.1 Reactivity Units

The simulator works internally in **dk/k** (dimensionless). For display and discussion, reactivity is often expressed in **pcm** (parts per cent mille, or equivalently, "per hundred thousand"):

$$
\rho_{\text{pcm}} = \rho_{\text{dk/k}} \times 10^5
$$

| dk/k | pcm | Interpretation |
|------|-----|---------------|
| 0.00001 | 1 | Barely measurable |
| 0.001 | 100 | Typical small rod movement |
| 0.006502 | 650.2 | Exactly $\beta$ (prompt critical boundary) |
| 0.01 | 1000 | Core excess reactivity magnitude |
| 0.08 | 8000 | Full rod group 1 worth |

## 3.2 Fuel Temperature Coefficient (Doppler Coefficient)

### 3.2.1 Physical Mechanism: Doppler Broadening

The fuel temperature coefficient arises from a quantum mechanical phenomenon called **Doppler broadening** of neutron absorption resonances.

Uranium-238, which constitutes about 97% of the fuel in a PWR, has a large number of sharp resonance peaks in its neutron absorption cross section at epithermal energies (roughly 1 eV to 10 keV). At low temperatures, these resonances are narrow and tall. A neutron must have almost exactly the right energy to be absorbed.

As the fuel temperature increases, the U-238 nuclei vibrate more vigorously due to thermal motion. The relative velocity between neutrons and nuclei becomes more variable, which effectively broadens each resonance peak: the peak becomes wider (capturing neutrons over a broader energy range) and shorter (the peak cross section decreases). The area under each resonance peak (the resonance integral) increases with temperature because the broadening captures more neutrons from the 1/E slowing-down spectrum than are lost from the reduced peak height.

The net effect: **hotter fuel absorbs more neutrons in U-238 resonances, removing them from the fission chain and reducing reactivity**. This is a prompt, negative feedback mechanism -- it acts on the timescale of heat conduction within the fuel pellet (milliseconds to seconds), much faster than the delayed neutron timescale.

### 3.2.2 Mathematical Model

The simulator uses a linear feedback model for the Doppler reactivity:

$$
\boxed{\rho_{fuel} = \alpha_f \cdot (T_f - T_{f,ref})}
$$

where:
- $\alpha_f$ is the fuel temperature coefficient (dk/k per degC)
- $T_f$ is the current fuel temperature (degC)
- $T_{f,ref}$ is the reference fuel temperature (degC) at which $\rho_{fuel} = 0$

### 3.2.3 Simulator Parameters

| Parameter | Symbol | Value | Units |
|-----------|--------|-------|-------|
| Fuel temperature coefficient | $\alpha_f$ | $-3 \times 10^{-5}$ | dk/k per degC |
| Reference fuel temperature | $T_{f,ref}$ | 290 | degC |

In pcm: $\alpha_f = -3$ pcm/degC.

**Sign convention**: $\alpha_f < 0$ means higher fuel temperature reduces reactivity (stabilizing feedback).

### 3.2.4 Numerical Example

At full power, the fuel temperature rises approximately 50 degC above the reference temperature due to fission heat generation:

$$
\rho_{fuel} = (-3 \times 10^{-5}) \times (340 - 290) = -1.5 \times 10^{-3} \text{ dk/k} = -150 \text{ pcm}
$$

This 150 pcm of negative Doppler feedback partially offsets the rod worth needed to achieve criticality at power.

### 3.2.5 Why the Linear Model is Adequate

In reality, the Doppler coefficient depends on temperature approximately as $\alpha_f \propto 1/\sqrt{T}$ (from the resonance integral's temperature dependence). Over the simulator's operating range (290--400 degC), the variation is modest (about 15%), and the linear approximation captures the essential physics: a proportional, negative, prompt feedback. More sophisticated simulators use a polynomial fit or tabulated data, but the linear model is standard for training simulator fidelity.

## 3.3 Moderator Temperature Coefficient (MTC)

### 3.3.1 Physical Mechanism: Water Density Effect

The moderator temperature coefficient arises from the thermodynamic properties of pressurized water. In a PWR, the primary coolant water serves two critical roles:

1. **Moderator**: Slowing (thermalizing) fast fission neutrons to thermal energies where U-235 fission cross sections are highest
2. **Coolant**: Removing fission heat from the fuel

As the coolant temperature increases, the water density decreases (water expands). Less dense water means:
- Fewer hydrogen nuclei per unit volume for neutron moderation
- Neutrons travel further before being thermalized
- More neutrons are absorbed at epithermal energies (where parasitic absorption is higher relative to fission)
- More neutrons leak out of the core before being absorbed

The net effect in an **undermoderated** PWR (which all commercial PWRs are, by design): **hotter coolant reduces reactivity**. The reactor is designed to be undermoderated so that any temperature increase reduces the moderator-to-fuel ratio, moving further from the optimal moderation and reducing $k_{eff}$.

### 3.3.2 Mathematical Model

The simulator uses a linear feedback model for the moderator reactivity:

$$
\boxed{\rho_{mod} = \alpha_m \cdot (T_{coolant} - T_{c,ref})}
$$

where:
- $\alpha_m$ is the moderator temperature coefficient (dk/k per degC)
- $T_{coolant}$ is the current average coolant temperature (degC)
- $T_{c,ref}$ is the reference coolant temperature (degC) at which $\rho_{mod} = 0$

Note: In the simulator's `compute_reactivity()` function, $T_{coolant}$ is the average of the hot and cold leg temperatures: $T_{coolant} = T_{ave} = (T_h + T_c) / 2$.

### 3.3.3 Simulator Parameters

| Parameter | Symbol | Value | Units |
|-----------|--------|-------|-------|
| Moderator temperature coefficient | $\alpha_m$ | $-20 \times 10^{-5}$ | dk/k per degC |
| Reference coolant temperature | $T_{c,ref}$ | 290 | degC |

In pcm: $\alpha_m = -20$ pcm/degC.

The MTC is about 6.7 times stronger than the Doppler coefficient per degree of temperature change. However, the fuel temperature rise at power is larger than the coolant temperature rise, so the two feedback contributions are more comparable in magnitude.

### 3.3.4 Numerical Example

At full power, the average coolant temperature rises approximately 15 degC above the reference temperature:

$$
\rho_{mod} = (-20 \times 10^{-5}) \times (305 - 290) = -3.0 \times 10^{-3} \text{ dk/k} = -300 \text{ pcm}
$$

Combined with the Doppler feedback of -150 pcm, the total temperature feedback at full power is approximately -450 pcm.

### 3.3.5 Important Caveat: MTC and Boron

In a real PWR, dissolved boron (a neutron absorber) in the coolant complicates the MTC picture. At beginning of life (BOL) with high boron concentrations, the MTC can be **positive** (or nearly zero) because:
- Higher temperature reduces water density
- Less dense water means fewer boron atoms per unit volume
- Less boron absorption means higher reactivity
- This positive contribution can partially or fully offset the negative moderation effect

The simulator does not model boron, so this complication does not arise. The MTC is always negative in the simulator, which is the physically correct behavior for an unborated or lightly borated core.

## 3.4 Combined Temperature Feedback

The total temperature feedback reactivity is the sum of the Doppler and moderator contributions:

$$
\rho_{feedback} = \rho_{fuel} + \rho_{mod} = \alpha_f (T_f - T_{f,ref}) + \alpha_m (T_{coolant} - T_{c,ref})
$$

Both coefficients are negative, so any temperature increase (from a power increase) produces negative reactivity feedback, which opposes the power increase. This creates a **self-regulating system**.

### 3.4.1 The Natural Thermostat

Consider what happens when a small positive reactivity is inserted (e.g., by withdrawing a control rod slightly):

1. $\rho > 0$ causes $n$ to increase (from the point kinetics equations)
2. Higher $n$ means more fission power
3. More fission power heats the fuel ($T_f$ rises) and the coolant ($T_{coolant}$ rises)
4. Higher temperatures produce negative Doppler and moderator feedback
5. The negative feedback reduces $\rho$ back toward zero
6. The reactor settles at a new, slightly higher power level where $\rho = 0$ again

This is the "natural thermostat" behavior of a PWR. The operator inserts reactivity with the rods, and the reactor self-adjusts to a new equilibrium power. The temperatures increase just enough to produce feedback that exactly cancels the inserted rod reactivity.

The reverse is equally important: if power increases for any reason (e.g., a reactivity perturbation), the temperature feedback automatically reduces reactivity to limit the power excursion. This inherent stability is a fundamental safety feature of PWRs.

### 3.4.2 Why Negative Feedback is Essential

A reactor with positive temperature feedback would be inherently unstable: a power increase would cause a temperature increase, which would add more positive reactivity, causing more power increase -- a dangerous positive feedback loop. Nuclear regulatory authorities require that temperature feedback coefficients be negative (or at most slightly positive with strong administrative controls) at all operating conditions.

The simulator enforces this physically correct behavior with both $\alpha_f < 0$ and $\alpha_m < 0$, ensuring stable, self-regulating operation at all power levels.

## 3.5 Code Traceability

| Equation | Function | File |
|----------|----------|------|
| $\rho_{fuel} = \alpha_f (T_f - T_{f,ref})$ | `compute_reactivity()` (inline) | `src/simlab/physics/reactivity.py` |
| $\rho_{mod} = \alpha_m (T_{coolant} - T_{c,ref})$ | `compute_reactivity()` (inline) | `src/simlab/physics/reactivity.py` |
| $\rho_{total} = \rho_{core} + \rho_{rod1} + \rho_{rod2} + \rho_{fuel} + \rho_{mod} + \rho_{xenon}$ | `compute_reactivity()` | `src/simlab/physics/reactivity.py` |
| Individual contributions for diagnostics | `reactivity_breakdown()` | `src/simlab/physics/reactivity.py` |
| pcm conversion: $\rho_{pcm} = \rho_{dk/k} \times 10^5$ | `to_pcm()` | `src/simlab/physics/reactivity.py` |
| $\alpha_f$, $\alpha_m$ parameters | `ReactorParams.alpha_fuel`, `.alpha_mod` | `src/simlab/models/parameters.py` |
| $T_{f,ref}$, $T_{c,ref}$ parameters | `ReactorParams.T_fuel_ref`, `.T_cool_ref` | `src/simlab/models/parameters.py` |

---

*Previous: [Chapter 2 -- Point Kinetics Neutronics](02-point-kinetics.md)*
*Next: [Chapter 4 -- Subcritical Multiplication and Neutron Source](04-subcritical-multiplication.md)*
