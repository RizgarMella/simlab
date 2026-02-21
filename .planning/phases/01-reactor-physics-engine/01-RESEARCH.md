# Phase 1: Reactor Physics Engine - Research

**Researched:** 2026-02-21
**Domain:** Nuclear reactor point kinetics, lumped-parameter thermal-hydraulics, real-time simulation architecture
**Confidence:** HIGH

## Summary

Phase 1 builds the complete reactor physics engine: a coupled system of neutron kinetics ODEs, thermal-hydraulic energy balance equations, control rod reactivity models, and a steam generator heat sink -- all running in a fixed-timestep simulation loop. The physics domain is well-established (textbook-level nuclear engineering) and the computational approach (point kinetics + lumped parameters) is the standard simplification used in training simulators and educational tools worldwide.

The core implementation is a system of ~10 coupled ODEs (1 neutron population + 6 delayed precursor groups + fuel temperature + coolant temperatures) solved with a custom 4th-order Runge-Kutta integrator at a fixed timestep of 1-10 ms. Reactivity is computed each step as the sum of control rod worth (from position-dependent differential worth curves), Doppler feedback (fuel temperature coefficient), and moderator feedback (coolant temperature coefficient). The simulation loop follows the classic "Fix Your Timestep" accumulator pattern, with time warp implemented as multiple physics steps per display frame.

**Primary recommendation:** Implement a custom RK4 integrator (no scipy dependency) solving the full coupled ODE system as a single state vector. Use the prompt jump approximation only as a fallback if numerical stability issues arise with the full point kinetics equations at the chosen timestep.

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| ENGN-01 | Fixed-timestep simulation loop with physics decoupled from display refresh | Accumulator pattern from "Fix Your Timestep" (Fiedler). Physics thread runs at fixed dt (e.g. 5ms), display updates independently. |
| ENGN-02 | Real-time operation at 1x with smooth physics at sub-second intervals | RK4 at 5ms timestep = 200 steps/sec. Pure Python RK4 for ~10 ODEs is trivially fast (<1ms per step). |
| ENGN-03 | Time warp implemented as additional physics steps per frame (not larger dt) | At 10x warp: run 10 physics steps per wall-clock step. At 100x: run 100 steps. dt stays fixed for numerical stability. |
| NEUT-01 | Point kinetics model with 6 delayed neutron precursor groups solving coupled ODEs | Standard Keepin 6-group model. State vector: [n, C1..C6]. dn/dt = (rho-beta)/Lambda * n + sum(lambda_i * C_i) + S |
| NEUT-02 | Minor neutron source term enabling subcritical multiplication during startup | Source S added to dn/dt equation. S ~ 1e3 to 1e6 n/s (arbitrary for simulator). Drives M = 1/(1-keff) response. |
| NEUT-03 | Reactivity calculated as sum of rod worth, temperature feedback, and xenon contributions | rho = rho_rods(position) + alpha_fuel*(Tf-Tf_ref) + alpha_mod*(Tc-Tc_ref). Xenon term added in Phase 2. |
| RODS-01 | Two control rod groups -- Group 1 (startup/full shutdown) and Group 2 (partial insertion for load follow) | Two independent rod objects, each with position 0-228 steps, own worth curve, independently controllable. |
| RODS-02 | Nonlinear differential rod worth curves (bell-shaped, peaking near core midplane) | Gaussian or sin^2 shape for differential worth. Integral worth is S-curve (integral of bell). Peak at ~50% insertion. |
| RODS-03 | Discrete rod stepping (not continuous) at realistic step rate | 72 steps/min max = 1.2 steps/sec. Step size = 5/8 inch. 228 steps full travel. Quantized position only. |
| RODS-04 | Reactor trip (SCRAM) -- all rods drop by gravity in ~2-4 seconds | Model as rapid insertion: exponential or linear ramp from current position to 0 over 2-4 seconds. Bypass step rate limit. |
| THML-01 | Lumped fuel temperature model with heat generation and fuel-to-coolant transfer | dTf/dt = (P - h_fc*(Tf-Tc)) / (m_f * cp_f). Single lumped fuel node. |
| THML-02 | Primary coolant loop with hot leg, cold leg, and average temperature (Tave) | T_hot = Tc + deltaT/2, T_cold = Tc - deltaT/2, Tave = Tc. Or track T_hot and T_cold as separate nodes with flow transport. |
| THML-03 | Negative Moderator Temperature Coefficient (MTC) feedback on reactivity | alpha_mod ~ -5 to -50 pcm/degC. rho_mod = alpha_mod * (Tc - Tc_ref). Negative = stabilizing. |
| THML-04 | Negative Doppler/Fuel Temperature Coefficient (FTC) feedback on reactivity | alpha_fuel ~ -2 to -5 pcm/degC. rho_fuel = alpha_fuel * (Tf - Tf_ref). Instantaneous response (prompt coefficient). |
| THML-05 | Primary coolant mass flow (simplified constant-speed pump) | Constant mass flow rate W (kg/s). deltaT = P / (W * cp_coolant). Single-speed, always on. |
| STEM-01 | Primary-to-secondary heat transfer model (lumped steam generator) | Q_sg = UA_sg * (Tc - T_secondary). T_secondary held constant or slowly varying for Phase 1. Controllable via UA_sg or bypass fraction. |
</phase_requirements>

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python | 3.10+ | Runtime | Project constraint. Math operators and standard library sufficient for all physics. |
| (none -- custom RK4) | N/A | ODE integration | ~30 lines of code. No scipy overhead. Fixed timestep, deterministic, debuggable. |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| numpy | latest | Array math for state vector | Optional but helpful for vectorized ODE evaluation. If "no heavy dependencies" is strict, use plain Python lists. |
| dataclasses | stdlib | Model parameter containers | Clean parameter grouping without boilerplate. |
| typing | stdlib | Type annotations | Self-documenting physics interfaces. |
| time | stdlib | Wall clock for simulation loop | time.perf_counter() for high-resolution timing. |
| threading | stdlib | Physics/display decoupling | Physics thread + display thread pattern. |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Custom RK4 | scipy.integrate.solve_ivp (BDF/Radau) | scipy handles stiffness automatically but adds dependency, has significant overhead for small systems (~20x slower for simple ODEs), and adaptive stepping complicates fixed-timestep loop |
| Custom RK4 | Prompt jump approximation | Eliminates stiffness entirely by treating dn/dt=0 for prompt response, but loses prompt-critical transient dynamics; good fallback if RK4 has stability issues |
| numpy arrays | Plain Python lists | Lists avoid numpy dependency but vectorized numpy is cleaner for state vector math; numpy is very commonly available |
| threading | asyncio | Threading is simpler conceptually for physics+display split; asyncio adds complexity without benefit for CPU-bound physics |

**Installation:**
```bash
# Minimal -- no pip install needed if avoiding numpy
pip install numpy  # optional, for cleaner array math
```

## Architecture Patterns

### Recommended Project Structure
```
src/
  simlab/
    __init__.py
    main.py              # Entry point, simulation loop
    engine/
      __init__.py
      simulation.py      # Simulation loop, accumulator, time management
      integrator.py       # RK4 solver
    physics/
      __init__.py
      neutronics.py       # Point kinetics equations, delayed groups
      thermal.py          # Fuel temp, coolant temp, heat transfer
      control_rods.py     # Rod groups, worth curves, stepping, SCRAM
      steam_generator.py  # SG heat transfer model
      reactivity.py       # Reactivity summation (rods + feedback)
    models/
      __init__.py
      reactor_state.py    # Complete reactor state dataclass
      parameters.py       # Physical constants and configuration
    constants.py          # Delayed neutron data, reference temperatures
```

### Pattern 1: Single State Vector ODE System
**What:** Pack all dynamic variables into one flat array and solve the entire coupled system in a single RK4 call per timestep.
**When to use:** Always -- this is the standard approach for coupled ODE systems.
**Example:**
```python
# State vector layout:
# y[0]   = n       (neutron population, normalized to rated power)
# y[1:7] = C[1..6] (delayed neutron precursor concentrations)
# y[7]   = T_fuel  (lumped fuel temperature, degC)
# y[8]   = T_hot   (hot leg coolant temperature, degC)
# y[9]   = T_cold  (cold leg coolant temperature, degC)

def derivatives(t: float, y: list[float], params: ReactorParams) -> list[float]:
    n = y[0]
    C = y[1:7]
    T_fuel = y[7]
    T_hot = y[8]
    T_cold = y[9]
    T_coolant = (T_hot + T_cold) / 2.0

    # Reactivity from all sources
    rho = compute_reactivity(params, T_fuel, T_coolant)

    # Point kinetics
    dn_dt = (rho - params.beta_total) / params.Lambda * n \
            + sum(params.lambda_i[i] * C[i] for i in range(6)) \
            + params.source

    dC_dt = [params.beta_i[i] / params.Lambda * n - params.lambda_i[i] * C[i]
             for i in range(6)]

    # Thermal hydraulics
    power = n * params.rated_power  # watts
    dTf_dt = (power - params.h_fc * (T_fuel - T_coolant)) / params.fuel_heat_capacity
    dTh_dt = (params.h_fc * (T_fuel - T_coolant) - params.sg_heat_removal(T_hot)) \
             / params.coolant_heat_capacity_half
    dTc_dt = (params.sg_heat_removal_cold(T_cold) - <inlet_heat>) \
             / params.coolant_heat_capacity_half

    return [dn_dt] + dC_dt + [dTf_dt, dTh_dt, dTc_dt]
```

### Pattern 2: Fixed-Timestep Accumulator Loop
**What:** The classic "Fix Your Timestep" pattern where wall-clock time fills an accumulator, and physics steps drain it in fixed-size chunks.
**When to use:** Always -- for deterministic physics decoupled from display rate.
**Example:**
```python
# Source: Glenn Fiedler, "Fix Your Timestep!" (gafferongames.com)
DT = 0.005  # 5ms physics timestep
accumulator = 0.0
sim_time = 0.0
last_wall = time.perf_counter()

while running:
    now = time.perf_counter()
    frame_time = now - last_wall
    last_wall = now

    # Time warp: multiply incoming time
    frame_time *= time_warp_factor  # 1, 10, or 100

    # Clamp to prevent spiral of death
    frame_time = min(frame_time, MAX_FRAME_TIME)

    accumulator += frame_time

    while accumulator >= DT:
        # One physics step
        state = rk4_step(derivatives, sim_time, state, DT, params)
        sim_time += DT
        accumulator -= DT

    # Display update (independent rate)
    update_display(state)
```

### Pattern 3: RK4 Integrator
**What:** Classic 4th-order Runge-Kutta method as a standalone function operating on a state vector.
**When to use:** Every physics step.
**Example:**
```python
def rk4_step(f, t, y, dt, params):
    """Single RK4 step for system of ODEs.

    Args:
        f: derivative function f(t, y, params) -> dy/dt
        t: current time
        y: state vector (list of floats)
        dt: timestep
        params: additional parameters passed to f
    Returns:
        Updated state vector
    """
    k1 = f(t, y, params)
    k2 = f(t + dt/2, vadd(y, vscale(k1, dt/2)), params)
    k3 = f(t + dt/2, vadd(y, vscale(k2, dt/2)), params)
    k4 = f(t + dt, vadd(y, vscale(k3, dt)), params)

    return [y[i] + dt/6 * (k1[i] + 2*k2[i] + 2*k3[i] + k4[i])
            for i in range(len(y))]

def vadd(a, b):
    return [a[i] + b[i] for i in range(len(a))]

def vscale(v, s):
    return [v[i] * s for i in range(len(v))]
```

### Pattern 4: Bell-Shaped Differential Rod Worth
**What:** Model the nonlinear differential rod worth curve as a bell-shaped function peaking at core midplane.
**When to use:** Computing reactivity change from rod position.
**Example:**
```python
import math

def differential_worth(position: int, total_steps: int, total_worth: float) -> float:
    """Reactivity worth per step at given position.

    Uses sin^2 shape (common approximation for cosine flux distribution).
    Position 0 = fully inserted, total_steps = fully withdrawn.

    Args:
        position: current rod position in steps (0 to total_steps)
        total_steps: total number of steps (e.g., 228)
        total_worth: total integral rod worth when fully withdrawn (pcm)
    Returns:
        Differential worth at this position (pcm/step)
    """
    x = position / total_steps  # normalized position [0, 1]
    # sin^2(pi*x) peaks at x=0.5 (midplane)
    # Normalize so integral from 0 to 1 equals 1.0
    # integral of sin^2(pi*x) from 0 to 1 = 0.5
    return total_worth * 2.0 * math.sin(math.pi * x) ** 2 / total_steps


def integral_worth(position: int, total_steps: int, total_worth: float) -> float:
    """Total reactivity worth from 0 to position (S-curve).

    Integral of sin^2(pi*x) = x/2 - sin(2*pi*x)/(4*pi)
    """
    x = position / total_steps
    # Normalized integral of 2*sin^2(pi*x): x - sin(2*pi*x)/(2*pi)
    return total_worth * (x - math.sin(2 * math.pi * x) / (2 * math.pi))
```

### Anti-Patterns to Avoid
- **Adaptive timestep for real-time simulation:** Adaptive stepping (like RK45) makes time warp implementation complex and introduces non-determinism. Fixed timestep is simpler and sufficient.
- **Solving neutronics and thermal-hydraulics separately (operator splitting):** Decoupling the ODE systems introduces time-lag errors in feedback. Solve as one coupled system.
- **Continuous rod motion:** Real PWR rods move in discrete steps. Continuous motion looks wrong and eliminates the stepwise count rate increase during startup.
- **Normalizing neutron population to 1.0 at rated power:** Better to normalize to 1.0 at rated power (fractional power) rather than tracking absolute neutron counts. Avoids large number scaling issues.
- **Forgetting the source term at low power:** Without the source term S, the neutron population drops to exactly zero when subcritical, making startup impossible. The source is essential.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| ODE integration | Euler method | RK4 (still hand-rolled, but 4th order) | Euler is 1st order, accumulates large errors in oscillatory systems. RK4 is 4th order with minimal extra code (~30 lines). |
| Delayed neutron data | Made-up constants | Keepin 6-group data for U-235 thermal fission | Published, validated nuclear data. Wrong constants = wrong reactor behavior. |
| Rod worth curves | Linear approximation | sin^2 or Gaussian bell shape | Linear worth produces unrealistic behavior -- too much reactivity change near endpoints, too little at midplane. |
| Temperature feedback | Post-hoc correction | Coupled in the ODE system | Feedback must be evaluated at each RK4 sub-step (k1..k4) to be physically correct. Applying it after the step misses the self-limiting dynamics. |

**Key insight:** The physics equations are textbook-standard. The value is in getting the coupling, parameters, and numerical integration right -- not in inventing new physics models.

## Common Pitfalls

### Pitfall 1: Stiffness Crash with Large Timestep
**What goes wrong:** The point kinetics equations are stiff because prompt neutron generation time Lambda (~2e-5 s) is much smaller than delayed neutron timescales (~0.1-80 s). With too large a dt, RK4 becomes unstable and the solution explodes.
**Why it happens:** Stiffness ratio is Lambda/tau_delayed ~ 1e-5/10 ~ 1e-6. RK4 stability requires dt < ~2.8*Lambda for the fastest mode.
**How to avoid:** For Lambda = 2e-5 s, stability requires dt < ~5.6e-5 s, which is impractically small. **Solution: Use a larger effective Lambda.** Training simulators commonly use Lambda = 1e-4 to 1e-3 s, which is physically reasonable for a lumped PWR model and allows dt = 1-10 ms. Alternatively, use the prompt jump approximation to eliminate the stiff prompt mode entirely.
**Warning signs:** Neutron population oscillates wildly or goes negative. Power spikes to infinity on a single step.

### Pitfall 2: Neutron Population Goes Negative
**What goes wrong:** During large negative reactivity insertions (SCRAM), the ODE solver can produce negative neutron populations.
**Why it happens:** RK4 does not guarantee positivity. Large negative dn/dt * dt can exceed current n.
**How to avoid:** Clamp n to a small positive floor (e.g., 1e-15) after each step. This is physically correct -- there is always a source. Also ensure dt is small enough that the fastest transient is resolved.
**Warning signs:** Negative power readings, NaN propagation through temperature equations.

### Pitfall 3: Forgetting Precursor Steady-State Initialization
**What goes wrong:** Starting with C_i = 0 when the reactor should be at steady state (e.g., testing at power) causes a massive transient as precursors build up.
**Why it happens:** At steady state, C_i = (beta_i / (Lambda * lambda_i)) * n. Starting from zero means all delayed neutrons are missing.
**How to avoid:** Initialize precursors from steady-state formula: C_i_ss = beta_i * n_ss / (Lambda * lambda_i). Provide both "cold zero power" and "hot full power" initialization options.
**Warning signs:** Power drops immediately after starting a "steady state" scenario.

### Pitfall 4: Rod Worth Not Updating Between Steps
**What goes wrong:** Computing rod reactivity only at the beginning of a timestep, not within each RK4 sub-step.
**Why it happens:** Rod position changes discretely (per step command), so it seems constant during a physics step. But during SCRAM, the rod position changes continuously over 2-4 seconds.
**How to avoid:** During SCRAM, interpolate rod position at each sub-step time. During normal stepping, rod position is indeed constant between step commands.
**Warning signs:** SCRAM appears to happen instantaneously instead of over 2-4 seconds.

### Pitfall 5: Display Blocking Physics
**What goes wrong:** Terminal rendering (especially curses) takes too long and the physics accumulator overflows, causing the simulation to fall behind real-time.
**Why it happens:** Rendering and physics on the same thread, with rendering consuming most of the frame time.
**How to avoid:** Decouple physics and display onto separate threads, or limit display update rate (e.g., 10-20 Hz) while physics runs at 200+ Hz. Clamp accumulator to prevent spiral of death.
**Warning signs:** Simulation visibly slows down or stutters, time falls behind wall clock.

### Pitfall 6: Wrong Units
**What goes wrong:** Mixing up pcm, dk/k, and dollars for reactivity. Mixing degC and K for temperatures. Mixing W and MW for power.
**Why it happens:** Nuclear engineering uses many unit conventions. 1 dollar = beta_eff ~ 650 pcm = 0.0065 dk/k.
**How to avoid:** Define a single internal unit system (e.g., dk/k for reactivity, degC for temperature, W for power) and convert at display boundaries only. Document units in every variable name or docstring.
**Warning signs:** Feedback coefficients seem to have no effect (off by 1e4 if using pcm vs dk/k).

## Code Examples

### Delayed Neutron Group Data (Keepin, U-235 Thermal Fission)
```python
# Source: Keepin, G.R., "Physics of Nuclear Kinetics" (1965)
# Validated against: OECD-NEA NEACRP-A-764, Wikipedia "Delayed neutron"

# Decay constants (1/s) for 6 delayed neutron precursor groups
LAMBDA_I = [0.0124, 0.0305, 0.111, 0.301, 1.14, 3.01]

# Delayed neutron fractions for each group
BETA_I = [0.000215, 0.001424, 0.001274, 0.002568, 0.000748, 0.000273]

# Total delayed neutron fraction
BETA_TOTAL = sum(BETA_I)  # ~0.0065

# Prompt neutron generation time (s)
# Use 1e-4 to 1e-3 for training simulator (avoids extreme stiffness)
# Real PWR value is ~2e-5 s but requires very small dt
LAMBDA_GEN = 1e-4  # seconds -- simulator-friendly value

# Weighted mean precursor lifetime
TAU_MEAN = sum(BETA_I[i] / LAMBDA_I[i] for i in range(6)) / BETA_TOTAL  # ~13 s
```

### Typical PWR Simulator Parameters
```python
from dataclasses import dataclass

@dataclass
class ReactorParams:
    """Reference PWR parameters for simulator."""

    # Power
    rated_power: float = 3400e6      # watts (3400 MWt typical PWR)

    # Neutronics
    Lambda: float = 1e-4             # prompt neutron generation time (s)
    beta_i: list = None              # delayed fractions per group
    lambda_i: list = None            # decay constants per group (1/s)
    source: float = 1e3              # external neutron source (n/s equiv)

    # Temperature feedback (dk/k per degC)
    alpha_fuel: float = -3.0e-5      # Doppler coefficient (~-3 pcm/degC)
    alpha_mod: float = -20.0e-5      # Moderator temp coeff (~-20 pcm/degC)

    # Reference temperatures (degC, at steady state zero power)
    T_fuel_ref: float = 290.0
    T_cool_ref: float = 290.0

    # Thermal parameters
    fuel_heat_capacity: float = 5.0e6    # J/degC (effective lumped fuel)
    coolant_heat_capacity: float = 2.0e7 # J/degC (primary loop water)
    h_fc: float = 1.0e7                  # fuel-to-coolant conductance (W/degC)
    coolant_flow: float = 18000.0        # kg/s primary flow rate
    cp_coolant: float = 5500.0           # J/(kg*degC) water at PWR conditions

    # Steam generator
    UA_sg: float = 5.0e7                 # SG heat transfer coefficient (W/degC)
    T_secondary: float = 260.0           # Secondary side temperature (degC)

    # Control rods
    rod_steps: int = 228                 # steps per rod group full travel
    rod_step_rate: float = 72.0          # steps per minute (max)
    scram_time: float = 2.5              # seconds for full rod insertion on trip
    rod1_total_worth: float = 0.08       # dk/k (~8000 pcm, shutdown group)
    rod2_total_worth: float = 0.01       # dk/k (~1000 pcm, regulating group)
```

### Steady-State Initialization
```python
def initialize_steady_state(power_fraction: float, params: ReactorParams) -> list[float]:
    """Initialize state vector for steady-state at given power level.

    At steady state: dn/dt = 0, dC_i/dt = 0, dT/dt = 0
    This means: rho = 0, C_i = beta_i * n / (Lambda * lambda_i)
    """
    n = power_fraction  # normalized to rated power

    # Precursor equilibrium concentrations
    C = [params.beta_i[i] * n / (params.Lambda * params.lambda_i[i])
         for i in range(6)]

    # Thermal equilibrium: power in = power out
    power = n * params.rated_power
    # T_fuel - T_cool = power / h_fc
    T_cool = params.T_cool_ref  # will be adjusted by feedback iteration
    T_fuel = T_cool + power / params.h_fc

    # Hot leg / cold leg split
    delta_T = power / (params.coolant_flow * params.cp_coolant)
    T_hot = T_cool + delta_T / 2
    T_cold = T_cool - delta_T / 2

    return [n] + C + [T_fuel, T_hot, T_cold]
```

### SCRAM Model
```python
import math

def scram_rod_position(t_since_trip: float, initial_position: int,
                       scram_time: float) -> int:
    """Rod position during gravity drop (SCRAM).

    Models approximately exponential insertion (gravity + friction).
    Rod reaches bottom in scram_time seconds.

    Args:
        t_since_trip: seconds since trip signal
        initial_position: rod position at trip (steps)
        scram_time: time for full insertion (seconds)
    Returns:
        Current rod position (steps), clamped to 0
    """
    if t_since_trip >= scram_time:
        return 0

    # Fraction remaining = (1 - t/scram_time)^2  (approximate gravity profile)
    fraction = (1.0 - t_since_trip / scram_time) ** 2
    return max(0, int(initial_position * fraction))
```

### Reactivity Computation
```python
def compute_reactivity(rod1_pos: int, rod2_pos: int,
                       T_fuel: float, T_coolant: float,
                       params: ReactorParams) -> float:
    """Sum all reactivity contributions (dk/k).

    Returns total reactivity in dk/k units.
    """
    # Rod worth (positive when withdrawn, negative when inserted)
    rho_rod1 = integral_worth(rod1_pos, params.rod_steps, params.rod1_total_worth)
    rho_rod2 = integral_worth(rod2_pos, params.rod_steps, params.rod2_total_worth)

    # Temperature feedback (negative coefficients = stabilizing)
    rho_fuel = params.alpha_fuel * (T_fuel - params.T_fuel_ref)
    rho_mod = params.alpha_mod * (T_coolant - params.T_cool_ref)

    return rho_rod1 + rho_rod2 + rho_fuel + rho_mod
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Euler integration for reactor kinetics | RK4 or implicit methods | Always preferred | Euler causes large phase errors in oscillatory transients |
| Prompt jump approximation for all cases | Full point kinetics with appropriate Lambda | With faster computers | Full PKE gives correct prompt response for small reactivity changes |
| Separate solver calls for neutronics vs thermal | Single coupled ODE system | Standard practice in PyRK, RELAP | Avoids operator-splitting errors in feedback coupling |
| Fixed display rate tied to physics rate | Decoupled physics/display (accumulator pattern) | Game engine best practice since ~2004 | Stable physics regardless of display performance |

**Deprecated/outdated:**
- Euler method for time integration: Produces unacceptable errors for coupled oscillatory systems. Use RK4 minimum.
- scipy.integrate.odeint: Replaced by solve_ivp in scipy >= 1.0. But for this project, custom RK4 is preferred over both.

## Open Questions

1. **Exact value of Lambda (prompt neutron generation time) for simulator feel**
   - What we know: Real PWR Lambda ~ 2e-5 s. Training simulators use 1e-4 to 1e-3 s.
   - What's unclear: Which value gives the best balance between physical accuracy and numerical stability at a practical timestep (5-10ms).
   - Recommendation: Start with Lambda = 1e-4 s and dt = 5ms. Test stability. If unstable, either reduce dt or increase Lambda to 5e-4 s. Document the chosen value and rationale.

2. **Thermal-hydraulic node count: 2-node vs 3-node coolant**
   - What we know: Hot leg and cold leg are needed for display. A simple approach is Tave + deltaT. A more physical approach tracks T_hot and T_cold as separate ODE state variables with transport delay.
   - What's unclear: Whether transport delay matters for a lumped simulator at this fidelity level.
   - Recommendation: Start with a 2-node model (T_hot, T_cold) where fuel heats coolant in the "core" node and the SG cools it. If too complex, fall back to Tave + algebraic deltaT.

3. **Steam generator boundary condition for Phase 1**
   - What we know: Phase 1 needs STEM-01 (heat transfer model) but STEM-02 (throttle control) is Phase 3.
   - What's unclear: How to make the SG controllable in Phase 1 without the UI throttle.
   - Recommendation: Implement the SG heat transfer physics with a programmatic heat removal fraction (0-100%). Phase 3 will connect the throttle UI to this parameter. For Phase 1 testing, use fixed heat removal or simple scripted changes.

4. **Whether to use numpy or pure Python lists for state vector**
   - What we know: numpy makes vector math cleaner. Project says "no heavy dependencies" but numpy is near-universal.
   - What's unclear: Whether "no external physics engines" means all dependencies or just specialized physics libraries.
   - Recommendation: Implement with pure Python lists first (no dependency). Add numpy wrapper later if needed for performance or clarity. The state vector is only ~10 elements, so list comprehensions are fine.

## Sources

### Primary (HIGH confidence)
- Keepin, G.R., "Physics of Nuclear Kinetics" (1965) -- 6-group delayed neutron parameters (beta_i, lambda_i) for U-235 thermal fission. Cross-referenced with OECD-NEA NEACRP-A-764 evaluation.
- nuclear-power.com -- Point kinetics equations, subcritical multiplication, temperature coefficients, rod worth curves. Multiple pages cross-referenced.
- Glenn Fiedler, "Fix Your Timestep!" (gafferongames.com) -- Fixed timestep accumulator pattern for real-time simulation loops.
- SciPy v1.17.0 documentation -- solve_ivp API, BDF/Radau stiff solver options, dense_output for fixed evaluation.
- NRC/Westinghouse Technology Systems Manual Section 8.1 (ML11223A252) -- PWR control rod step rate (72 steps/min), 228 steps full travel, rod bank overlap patterns, SCRAM mechanism.

### Secondary (MEDIUM confidence)
- PyRK documentation (pyrk.github.io) and SciPy 2015 paper -- Coupled point kinetics + lumped capacitance thermal-hydraulics pattern, ODE solver approach. Verified against nuclear-power.com equations.
- Wikipedia "Delayed neutron", "Prompt neutron" -- Cross-referenced Keepin data values and prompt generation time ranges.
- scipy/scipy GitHub Issue #8257 -- solve_ivp overhead benchmarks (~20x slower than ode for small systems). Verified by multiple users.
- OECD-NEA NEACRP-A-764 -- Evaluation of delayed neutron data for thermal fission. Confirms Keepin values still used as reference.

### Tertiary (LOW confidence)
- Typical PWR thermal parameters (fuel heat capacity, coolant heat capacity, UA values) -- Assembled from multiple sources, order-of-magnitude correct but will need tuning for simulator feel. These are not critical-safety calculations, so approximate values are acceptable.
- SCRAM rod drop profile (exponential/quadratic) -- Simplified model. Real rod drop involves complex fluid dynamics. For a training simulator, any smooth 2-4 second insertion is sufficient.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - Python + custom RK4, no ambiguity about library choices
- Architecture: HIGH - Fixed-timestep accumulator pattern is well-established; single coupled ODE system is standard for point kinetics
- Physics equations: HIGH - Point kinetics + lumped thermal-hydraulics are textbook equations with published parameters
- Numerical parameters: MEDIUM - Lambda value, thermal capacitances, and SG parameters will need tuning; starting values are order-of-magnitude correct
- Pitfalls: HIGH - Stiffness, positivity, initialization, and unit errors are well-documented in nuclear engineering education literature

**Research date:** 2026-02-21
**Valid until:** 2026-06-21 (stable domain, 120-day validity -- nuclear physics and Python stdlib don't change)
