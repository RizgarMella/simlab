# Chapter 2: Point Kinetics Neutronics

This chapter derives the point kinetics equations that govern neutron population dynamics in the simulator. We begin from the Boltzmann neutron transport equation, reduce it through the diffusion approximation, and then integrate over space to arrive at the point kinetics equations with six delayed neutron groups.

## 2.1 The Neutron Transport Equation

The fundamental equation governing neutron behavior in a nuclear reactor is the Boltzmann neutron transport equation, also known as the linear transport equation. This equation describes how the angular neutron flux $\psi(\mathbf{r}, \hat{\Omega}, E, t)$ -- the density of neutrons at position $\mathbf{r}$, traveling in direction $\hat{\Omega}$, with energy $E$, at time $t$ -- evolves due to streaming, collisions, scattering, and fission.

The time-dependent transport equation is:

$$
\frac{1}{v} \frac{\partial \psi}{\partial t} + \hat{\Omega} \cdot \nabla \psi + \Sigma_t \psi = \int_{4\pi} \int_0^\infty \Sigma_s(E' \to E, \hat{\Omega}' \to \hat{\Omega}) \psi' \, dE' \, d\Omega' + \chi(E) \sum_{i=1}^{6} \lambda_i C_i + \chi_p(E) (1 - \beta) \nu \Sigma_f \phi + S_{ext}
$$

where:
- $\frac{1}{v} \frac{\partial \psi}{\partial t}$ is the time rate of change of the neutron density
- $\hat{\Omega} \cdot \nabla \psi$ is the streaming term -- neutrons moving through space
- $\Sigma_t \psi$ is the total collision rate (absorption + scattering)
- The scattering integral accounts for neutrons scattering from other energies and directions into $(E, \hat{\Omega})$
- $\chi(E)$ is the delayed neutron energy spectrum
- $\lambda_i C_i$ is the emission rate from delayed neutron precursor group $i$
- $\chi_p(E) (1 - \beta) \nu \Sigma_f \phi$ is the prompt fission source
- $S_{ext}$ is any external neutron source

The transport equation is a seven-dimensional integro-differential equation (3 spatial, 2 angular, 1 energy, 1 time) and is far too complex to solve in real time. Every practical reactor dynamics code makes approximations to reduce its dimensionality. The two key reductions used to arrive at point kinetics are the diffusion approximation (removing angular dependence) and spatial integration (removing spatial dependence).

## 2.2 The Neutron Diffusion Equation

The first major simplification is the **P1 or diffusion approximation**. This approximation assumes that the angular flux is only weakly anisotropic -- that is, neutrons travel in nearly all directions with roughly equal probability. This is valid far from boundaries and strong absorbers, which is a reasonable approximation for the bulk of a large PWR core.

By expanding the angular flux in spherical harmonics and keeping only the first two terms (the P1 approximation), the angular dependence is eliminated. The result is the neutron diffusion equation for the scalar flux $\phi(\mathbf{r}, t) = \int_{4\pi} \psi \, d\Omega$:

$$
\frac{1}{v} \frac{\partial \phi}{\partial t} = \nabla \cdot [D \nabla \phi] - \Sigma_a \phi + (1 - \beta) \nu \Sigma_f \phi + \sum_{i=1}^{6} \lambda_i C_i(\mathbf{r}, t) + S_{ext}
$$

where:
- $D = \frac{1}{3\Sigma_{tr}}$ is the diffusion coefficient
- $\Sigma_a$ is the macroscopic absorption cross section
- $\nu\Sigma_f$ is the fission neutron production rate
- $\beta = \sum_{i=1}^{6} \beta_i$ is the total delayed neutron fraction
- The energy dependence has been collapsed into one-group parameters

The precursor concentration for each delayed group evolves as:

$$
\frac{\partial C_i}{\partial t} = \beta_i \nu \Sigma_f \phi - \lambda_i C_i
$$

The diffusion equation retains spatial dependence (through $\nabla$) but has eliminated the angular variables, reducing the problem from 7 to 4 dimensions (3 spatial + time).

## 2.3 From Diffusion to Point Kinetics

The second major reduction eliminates spatial dependence entirely. This is the **point kinetics approximation**: the assumption that the spatial shape of the flux remains constant in time, and only the amplitude changes.

### 2.3.1 Factorization

We write the flux as a product of a time-dependent amplitude $T(t)$ and a fixed spatial shape function $\phi_0(\mathbf{r})$:

$$
\phi(\mathbf{r}, t) = T(t) \cdot \phi_0(\mathbf{r})
$$

The shape function $\phi_0(\mathbf{r})$ is the fundamental mode eigenfunction of the static diffusion equation:

$$
\nabla \cdot [D \nabla \phi_0] + (\nu \Sigma_f - \Sigma_a) \phi_0 = 0
$$

This is valid when reactivity perturbations are small (which they are in normal operation -- reactivity changes of a few hundred pcm on a total multiplication of $k \approx 1$).

### 2.3.2 Adjoint Weighting and Volume Integration

To rigorously derive the point kinetics equations, we introduce the adjoint flux $\phi_0^*(\mathbf{r})$ (the importance function) and take the inner product of the diffusion equation with $\phi_0^*$ over the reactor volume:

$$
\langle \phi_0^*, \frac{1}{v}\frac{\partial \phi}{\partial t} \rangle = \langle \phi_0^*, \nabla \cdot [D \nabla \phi] \rangle - \langle \phi_0^*, \Sigma_a \phi \rangle + (1-\beta) \langle \phi_0^*, \nu\Sigma_f \phi \rangle + \sum_i \lambda_i \langle \phi_0^*, C_i \rangle + \langle \phi_0^*, S_{ext} \rangle
$$

where $\langle f, g \rangle = \int_V f(\mathbf{r}) g(\mathbf{r}) \, dV$ denotes the volume integral.

Substituting $\phi = T(t) \cdot \phi_0$ and defining:

- **Neutron population**: $n(t) = \frac{\langle \phi_0^*, \frac{1}{v} \phi_0 \rangle}{\langle \phi_0^*, \frac{1}{v} \phi_0 \rangle} \cdot T(t) \equiv T(t)$ (normalized)
- **Prompt neutron generation time**: $\Lambda = \frac{\langle \phi_0^*, \frac{1}{v} \phi_0 \rangle}{\langle \phi_0^*, \nu\Sigma_f \phi_0 \rangle}$
- **Reactivity**: $\rho = \frac{\langle \phi_0^*, [\nabla \cdot D\nabla + \nu\Sigma_f - \Sigma_a] \phi_0 \rangle}{\langle \phi_0^*, \nu\Sigma_f \phi_0 \rangle} = \frac{k_{eff} - 1}{k_{eff}}$
- **Weighted precursors**: $\tilde{C}_i(t) = \frac{\langle \phi_0^*, C_i \rangle}{\langle \phi_0^*, \frac{1}{v} \phi_0 \rangle}$

all spatial dependence integrates out, yielding the point kinetics equations.

## 2.4 The Point Kinetics Equations

After the factorization and integration described above, the governing equations for neutron population and delayed neutron precursor concentrations are:

$$
\boxed{\frac{dn}{dt} = \frac{\rho - \beta}{\Lambda} \, n + \sum_{i=1}^{6} \lambda_i C_i + S}
$$

$$
\boxed{\frac{dC_i}{dt} = \frac{\beta_i}{\Lambda} \, n - \lambda_i C_i \qquad (i = 1, 2, \ldots, 6)}
$$

These seven coupled ODEs (one for $n$ and six for $C_i$) form the core of the simulator's neutronics model.

### 2.4.1 Term-by-Term Explanation

**Neutron population equation** ($dn/dt$):

| Term | Expression | Physical Meaning |
|------|-----------|-----------------|
| Prompt production/destruction | $\frac{\rho - \beta}{\Lambda} n$ | Net rate of prompt neutron population change. When $\rho > \beta$ (prompt supercritical), this term alone drives exponential growth on a timescale of $\Lambda$. When $\rho < \beta$ (the normal operating regime), prompt neutrons alone would cause the population to decrease. |
| Delayed neutron contribution | $\sum_{i=1}^{6} \lambda_i C_i$ | Precursors decaying and emitting delayed neutrons. This "delayed source" sustains the chain reaction in the normal operating regime ($0 < \rho < \beta$). |
| External source | $S$ | A small, constant neutron source that prevents the neutron population from reaching exactly zero during shutdown, enabling subcritical multiplication during startup. |

**Precursor equation** ($dC_i/dt$):

| Term | Expression | Physical Meaning |
|------|-----------|-----------------|
| Production | $\frac{\beta_i}{\Lambda} n$ | Precursors of group $i$ are created at a rate proportional to the fission rate (which is proportional to $n$). |
| Decay | $-\lambda_i C_i$ | Precursors decay with their characteristic half-life, emitting delayed neutrons. |

### 2.4.2 Symbol Definitions

| Symbol | Definition | Value in Simulator | Units |
|--------|-----------|-------------------|-------|
| $n$ | Neutron population, normalized to rated power | 0 (shutdown) to 1 (full power) | dimensionless |
| $\rho$ | Total reactivity (from all contributions) | Computed by `compute_reactivity()` | dk/k |
| $\beta$ | Total delayed neutron fraction | 0.006502 | dk/k |
| $\beta_i$ | Delayed neutron fraction for group $i$ | See table below | dk/k |
| $\Lambda$ | Prompt neutron generation time | $1 \times 10^{-4}$ | s |
| $\lambda_i$ | Decay constant for precursor group $i$ | See table below | 1/s |
| $C_i$ | Precursor concentration for group $i$ | State variable | 1/s |
| $S$ | External neutron source (normalized) | $\frac{\text{source}}{\text{rated\_power}} = \frac{10^3}{3.4 \times 10^9} \approx 2.94 \times 10^{-7}$ | 1/s |

## 2.5 Keepin 6-Group Delayed Neutron Parameters

The delayed neutron parameters are taken from Keepin's 1965 measurements for U-235 thermal fission, cross-referenced with OECD-NEA data (NEACRP-A-764).

| Group $i$ | $\beta_i$ (dk/k) | $\lambda_i$ (1/s) | Half-life $t_{1/2}$ (s) | Dominant Precursor |
|-----------|-----------------|-------------------|----------------------|-------------------|
| 1 | 0.000215 | 0.0124 | 55.9 | Br-87 |
| 2 | 0.001424 | 0.0305 | 22.7 | I-137 |
| 3 | 0.001274 | 0.111 | 6.24 | Br-89 |
| 4 | 0.002568 | 0.301 | 2.30 | I-138, Br-90 |
| 5 | 0.000748 | 1.14 | 0.608 | Various |
| 6 | 0.000273 | 3.01 | 0.230 | Various |
| **Total** | **0.006502** | — | — | — |

The half-life for each group is $t_{1/2,i} = \ln(2) / \lambda_i$.

**Physical meaning**: Each group represents a family of fission products that beta-decay to daughter nuclei in excited states, which then promptly emit a neutron. Group 1 precursors have the longest half-life (about 56 seconds) and produce a persistent "tail" of delayed neutrons that lasts for minutes after shutdown. Group 6 precursors decay in a fraction of a second, behaving nearly like prompt neutrons.

## 2.6 Prompt Neutron Generation Time

The prompt neutron generation time $\Lambda$ is the average time between a fission neutron being born and causing the next fission. For a real PWR:

$$
\Lambda_{\text{real}} \approx 2 \times 10^{-5} \text{ s} \quad (20 \ \mu\text{s})
$$

The simulator uses a larger value:

$$
\Lambda_{\text{sim}} = 1 \times 10^{-4} \text{ s} \quad (100 \ \mu\text{s})
$$

**Why the difference?** The prompt neutron lifetime sets the timescale of the fastest dynamics in the system. The eigenvalue of the prompt kinetics mode is approximately:

$$
\omega_{prompt} \approx \frac{\rho - \beta}{\Lambda}
$$

With $\Lambda = 2 \times 10^{-5}$ s and the simulator's physics timestep of $dt = 5$ ms, the ratio $dt / \Lambda = 250$, which creates extreme numerical stiffness that would require either an implicit integrator (adding complexity) or a much smaller timestep (reducing performance). Using $\Lambda = 10^{-4}$ s gives $dt / \Lambda = 50$, which is manageable with RK4 and adaptive sub-stepping.

The qualitative behavior is identical: in both cases, $\Lambda \ll 1/\lambda_i$ for all delayed groups, so the delayed neutrons still dominate the controllable reactor dynamics. The difference only matters for the exact shape of prompt jumps and the reactor period very close to prompt critical -- subtleties that are beyond the scope of a training simulator.

## 2.7 Steady-State Precursor Equilibrium

At steady state, all time derivatives are zero. Setting $dC_i/dt = 0$ in the precursor equation:

$$
0 = \frac{\beta_i}{\Lambda} n - \lambda_i C_i
$$

Solving for $C_i$:

$$
\boxed{C_{i,eq} = \frac{\beta_i \, n}{\Lambda \, \lambda_i}}
$$

This equilibrium is used to initialize the simulator at any power level. For example, at full power ($n = 1.0$), group 1 precursors:

$$
C_{1,eq} = \frac{0.000215}{10^{-4} \times 0.0124} = 173.4 \text{ (1/s)}
$$

At steady state, substituting $C_{i,eq}$ back into the neutron equation and neglecting the source:

$$
\frac{dn}{dt} = \frac{\rho - \beta}{\Lambda} n + \sum_i \lambda_i \cdot \frac{\beta_i n}{\Lambda \lambda_i} = \frac{\rho - \beta}{\Lambda} n + \frac{\beta}{\Lambda} n = \frac{\rho}{\Lambda} n
$$

For $dn/dt = 0$ with $n > 0$, this requires $\rho = 0$ -- the reactor must be exactly critical at steady state. This is a fundamental result: any nonzero reactivity drives a power change.

## 2.8 The External Neutron Source

The source term $S$ represents a physical neutron source (such as a startup source or spontaneous fission neutrons) that provides a baseline neutron population even when the reactor is deeply subcritical.

In the simulator, the source is normalized to the same units as $n$ (fraction of rated power):

$$
S = \frac{P_{source}}{P_{rated}} = \frac{10^3}{3.4 \times 10^9} \approx 2.94 \times 10^{-7}
$$

This is a very small number -- the source alone produces about $10^{-5}\%$ of rated power. Its importance lies not in its magnitude but in its role during startup: it provides the seed neutrons that are multiplied by the subcritical core (see Chapter 4).

At full power, the source term is negligible compared to the other terms in the neutron equation. The dominant terms are proportional to $n = 1.0$, making $S \sim 10^{-7}$ irrelevant. The source only matters when $n$ is very small (near shutdown).

## 2.9 The Prompt Jump Approximation

When a step change in reactivity $\delta\rho$ is inserted (with $\delta\rho \ll \beta$), the neutron population responds in two phases:

1. **Prompt jump** (timescale $\sim \Lambda$): The prompt neutron population adjusts nearly instantaneously to a new level. Because $\Lambda \sim 10^{-4}$ s, this happens in a fraction of a millisecond -- far faster than the delayed neutron timescale.

2. **Delayed response** (timescale $\sim 1/\lambda_i$): The precursor concentrations slowly adjust to the new power level, driving a gradual power change over seconds to minutes.

The prompt jump can be estimated by setting $dn/dt \approx 0$ on the prompt timescale (the prompt jump approximation), which gives:

$$
n_{after} \approx \frac{\beta}{\beta - \rho} \, n_{before}
$$

For example, a reactivity insertion of $\rho = +100$ pcm $= 0.001$ dk/k:

$$
n_{after} \approx \frac{0.006502}{0.006502 - 0.001} \times n_{before} \approx 1.18 \, n_{before}
$$

The power rises by about 18% almost instantly, then continues to rise slowly on the delayed neutron timescale.

**Why delayed neutrons make reactors controllable**: Without delayed neutrons ($\beta = 0$), the reactor period at $\rho = +100$ pcm would be:

$$
T_{prompt} = \frac{\Lambda}{\rho} = \frac{10^{-4}}{10^{-3}} = 0.1 \text{ s}
$$

-- an e-folding time of 100 ms, far too fast for human or mechanical control. With delayed neutrons, the effective period is:

$$
T_{delayed} \approx \frac{\ell_{eff}}{\rho} \approx \frac{\sum_i \beta_i / \lambda_i}{\rho}
$$

where $\ell_{eff} = \sum_i \beta_i / \lambda_i \approx 13$ s. This gives $T_{delayed} \approx 13000$ s at 100 pcm, or more precisely, a period of about 80 seconds -- well within human response time.

**Prompt critical** ($\rho = \beta$): If reactivity reaches the total delayed neutron fraction, the reactor becomes prompt critical. The prompt neutrons alone sustain the chain reaction, and the population grows on the $\Lambda$ timescale. In the simulator, $\beta \approx 650$ pcm. Reaching prompt critical would require withdrawing rods far beyond any normal operating range and is prevented by the negative temperature feedback coefficients (Chapter 3).

## 2.10 Code Traceability

| Equation | Function | File |
|----------|----------|------|
| $\frac{dn}{dt} = \frac{\rho - \beta}{\Lambda} n + \sum \lambda_i C_i + S$ | `neutronics_derivatives()` | `src/simlab/physics/neutronics.py` |
| $\frac{dC_i}{dt} = \frac{\beta_i}{\Lambda} n - \lambda_i C_i$ | `neutronics_derivatives()` | `src/simlab/physics/neutronics.py` |
| $C_{i,eq} = \frac{\beta_i n}{\Lambda \lambda_i}$ | `precursor_equilibrium()` | `src/simlab/physics/neutronics.py` |
| $S = \text{source} / \text{rated\_power}$ | `neutronics_derivatives()` (inline) | `src/simlab/physics/neutronics.py` |
| $\beta_i$, $\lambda_i$ constants | `BETA_I`, `LAMBDA_I` | `src/simlab/constants.py` |
| $\Lambda$ constant | `LAMBDA_GEN` | `src/simlab/constants.py` |
| Source and rated power | `ReactorParams.source`, `.rated_power` | `src/simlab/models/parameters.py` |

---

*Previous: [Chapter 1 -- Introduction](01-introduction.md)*
*Next: [Chapter 3 -- Reactivity Feedback](03-reactivity-feedback.md)*
