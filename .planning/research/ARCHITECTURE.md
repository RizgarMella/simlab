# Architecture Patterns

**Domain:** Real-time command-line PWR reactor simulator
**Researched:** 2026-02-21
**Confidence:** HIGH (simulation loop patterns and reactor modeling are well-established domains with decades of practice; Python terminal UI is mature)

## Recommended Architecture

### High-Level Overview

The simulator is a **fixed-timestep real-time loop** with three decoupled concerns: **input**, **physics**, and **display**. The reactor physics models form a directed acyclic graph (DAG) where each model reads state from its dependencies and writes its own outputs. A central `ReactorState` dataclass holds all simulation state, and is the single source of truth.

```
                    +------------------+
                    |   main.py        |
                    |  (entry point)   |
                    +--------+---------+
                             |
                    +--------v---------+
                    |   SimLoop        |
                    |  (fixed dt,      |
                    |   accumulator)   |
                    +--------+---------+
                             |
            +----------------+----------------+
            |                |                |
    +-------v------+  +-----v------+  +------v-------+
    | InputHandler |  | PhysicsEnginE|  | Display      |
    | (non-blocking|  | (step all   |  | (render at   |
    |  keyboard)   |  |  models)    |  |  frame rate) |
    +-------+------+  +-----+------+  +------+-------+
            |                |                |
            v                v                v
    +--------------------------------------------------+
    |              ReactorState (dataclass)             |
    |  neutron_pop, precursors[6], rod_positions,       |
    |  fuel_temp, coolant_temp_hot, coolant_temp_cold,  |
    |  xenon_conc, iodine_conc, throttle_pos,           |
    |  thermal_power, detector_readings, sim_time, ...  |
    +--------------------------------------------------+
```

### Component Boundaries

| Component | Responsibility | Reads From | Writes To |
|-----------|---------------|------------|-----------|
| **SimLoop** | Fixed-timestep accumulator, time warp scaling, orchestrates tick order | Wall clock, time warp setting | Calls physics.step(), display.render() |
| **InputHandler** | Non-blocking keyboard capture, maps keys to commands | Terminal stdin (raw mode) | Command queue (rod move, throttle change, time warp toggle, script trigger) |
| **PhysicsEngine** | Orchestrates physics models in correct order each tick | ReactorState, command queue | ReactorState (mutated in place) |
| **Neutronics** | Point kinetics ODE: neutron population + 6 precursor groups | rod_positions, fuel_temp, coolant_temp, xenon_conc | neutron_pop, precursors[], reactivity_total |
| **ControlRods** | Rod position tracking, rod worth calculation, step limits | rod commands from queue | rod_positions[], reactivity_rods, rod_speed_limited |
| **Xenon** | I-135/Xe-135 coupled ODEs with magic time scaler | neutron_pop (flux proxy), xenon_time_scale | iodine_conc, xenon_conc, reactivity_xenon |
| **ThermalHydraulics** | Fuel temp, coolant temps, heat transfer coefficients | thermal_power, coolant_flow, steam_removal | fuel_temp, coolant_temp_hot, coolant_temp_cold, coolant_temp_avg |
| **SteamGenerator** | Primary-to-secondary heat transfer, throttle valve | coolant_temp_hot, throttle_pos | coolant_temp_cold (via heat removal), steam_flow |
| **DecayHeat** | Post-fission decay heat contribution | fission_power_history | decay_heat_power |
| **Detectors** | Neutron flux to detector readings with range logic | neutron_pop | source_range, intermediate_range, power_range |
| **Display** | ASCII gauge rendering, layout, blinking alerts | ReactorState (read-only) | Terminal output |
| **ScriptEngine** | Automated procedures ("go critical") | ReactorState (read-only) | Command queue (same as keyboard input) |
| **ScenarioManager** | Initial conditions, objectives, win/fail checks | ReactorState (read-only) | Initial ReactorState, scenario status |

---

## The Simulation Loop (Fixed Timestep with Accumulator)

This is the most critical architectural decision. Use the **fixed-timestep accumulator pattern** (widely known from Gaffer on Games / Game Programming Patterns). This pattern ensures:

1. **Deterministic physics** -- same inputs always produce same outputs regardless of CPU speed
2. **Stable ODE integration** -- point kinetics equations are stiff and need consistent dt
3. **Clean time warp** -- just multiply the number of physics steps per wall-clock frame
4. **Decoupled display** -- render at whatever rate the terminal can handle

### The Loop

```python
PHYSICS_DT = 0.01          # 10ms fixed physics timestep (100 Hz)
DISPLAY_INTERVAL = 0.1     # 100ms between display refreshes (10 Hz)

def run(self):
    accumulator = 0.0
    last_wall_time = time.monotonic()
    last_display_time = 0.0

    while self.running:
        now = time.monotonic()
        wall_dt = now - last_wall_time
        last_wall_time = now

        # Cap wall_dt to prevent spiral of death after lag spike
        wall_dt = min(wall_dt, 0.25)

        # Time warp: scale how much sim-time we accumulate per wall-second
        accumulator += wall_dt * self.time_warp  # 1x, 10x, or 100x

        # Process input (non-blocking, every iteration)
        self.input_handler.poll()

        # Fixed-step physics: consume accumulator in PHYSICS_DT chunks
        while accumulator >= PHYSICS_DT:
            self.physics.step(self.state, PHYSICS_DT)
            self.state.sim_time += PHYSICS_DT
            accumulator -= PHYSICS_DT

        # Display: render at fixed interval (wall time, NOT sim time)
        if now - last_display_time >= DISPLAY_INTERVAL:
            self.display.render(self.state)
            last_display_time = now

        # Sleep briefly to avoid busy-wait (yield CPU)
        time.sleep(0.005)  # 5ms sleep keeps CPU usage low
```

### Why Fixed Timestep

**Point kinetics equations are stiff.** The prompt neutron lifetime is on the order of 10^-5 seconds while delayed neutron precursor half-lives are 0.2-55 seconds. Variable timesteps cause:

- Numerical instability (neutron population can go negative or explode)
- Non-reproducible behavior (makes debugging impossible)
- Incorrect delayed neutron behavior (precursor decay is exponential)

A fixed dt of 10ms (0.01s) is a good balance: small enough for stable Euler or RK4 integration of the kinetics equations, large enough that Python can handle 100 steps/second easily.

### How Time Warp Works

Time warp is elegant with this pattern. At 1x, we accumulate 1 second of sim-time per wall-second. At 100x, we accumulate 100 seconds of sim-time per wall-second. That means the physics loop runs 100 steps per wall-clock tick at 100x warp (100 * 0.01s steps = 1s sim-time per 0.01s wall-time... wait, let me be precise).

At 100x warp with a wall_dt of ~0.01s (between iterations):
- accumulator += 0.01 * 100 = 1.0 second of sim-time
- Physics loop runs 1.0 / 0.01 = 100 steps
- Each step is 0.01s of sim-time
- Total: 100 physics steps per outer loop iteration

At 100 Hz outer loop, that is 10,000 physics steps per wall-second. Python can handle this -- point kinetics is just a few multiplications and additions per step.

**CPU budget at 100x warp:** ~10,000 steps/sec * ~20 float operations/step = ~200,000 FLOP/s. Trivial for any modern CPU, even in pure Python.

### Spiral of Death Prevention

The `wall_dt = min(wall_dt, 0.25)` cap prevents a feedback loop where: slow physics -> large wall_dt -> even more physics steps -> even slower -> crash. If the sim can't keep up, it slows down gracefully rather than spiraling.

---

## Physics Engine: Model Execution Order

The physics models form a DAG. Each `step()` call must execute them in dependency order.

```
PhysicsEngine.step(state, dt):
    1. control_rods.step(state, dt)      # Process rod commands -> update positions
    2. neutronics.step(state, dt)         # Point kinetics ODE (needs: rods, temps, xenon)
    3. xenon.step(state, dt)              # I-135/Xe-135 ODEs (needs: neutron flux)
    4. decay_heat.step(state, dt)         # Decay heat (needs: fission power history)
    5. thermal.step(state, dt)            # Fuel + coolant temps (needs: total power)
    6. steam_generator.step(state, dt)    # Heat removal (needs: coolant temps, throttle)
    7. detectors.step(state, dt)          # Instrument readings (needs: neutron pop)
```

### Dependency Graph

```
  control_rods ----+
                   |
                   v
              neutronics ----+----> detectors
              (point kinetics)      (instrument readings)
                   |
          +--------+--------+
          |                  |
          v                  v
        xenon           decay_heat
   (I-135 / Xe-135)    (fission history)
                             |
                   +---------+
                   |
                   v
           thermal_hydraulics
           (fuel + coolant temps)
                   |
                   v
           steam_generator
           (heat removal -> cold leg temp)
                   |
                   v
           (coolant_temp feeds back
            into neutronics next tick
            via temperature coefficients)
```

### The Feedback Loop

This is where the physics gets interesting. There is a **one-tick-delayed feedback loop**:

1. Neutronics produces thermal power
2. Thermal-hydraulics converts power to temperatures
3. Steam generator determines heat removal (cold leg temp)
4. **Next tick:** temperatures feed back into neutronics via reactivity coefficients

This one-tick delay is physically acceptable because the feedback timescale (seconds for temperature changes) is much longer than the physics timestep (10ms). It also avoids the need for implicit coupling (iterating neutronics and thermal-hydraulics within a single timestep until they converge), which would be slower and more complex.

**Verdict: Loose coupling with one-tick delay.** This is standard practice in training simulators and is sufficient for point-kinetics-level fidelity. Tight coupling (implicit iteration) would be needed for spatial neutronics with thermal feedback, but overkill here.

---

## ReactorState: The Central Data Structure

A single flat dataclass. Not nested, not hierarchical. Every physics model reads what it needs and writes what it owns. This makes serialization trivial (save/load for scenarios) and debugging easy (print the whole state).

```python
@dataclass
class ReactorState:
    # Time
    sim_time: float = 0.0

    # Neutronics
    neutron_pop: float = 1.0          # Relative neutron population (1.0 = source level)
    precursors: list[float]           # 6 delayed neutron group concentrations
    reactivity_total: float = 0.0     # Total reactivity (rods + temp + xenon) in dollars

    # Control Rods
    rod_group1_pos: float = 0.0       # 0.0 = fully inserted, 1.0 = fully withdrawn
    rod_group2_pos: float = 0.0
    rod_group1_target: float = 0.0    # Target position (for smooth movement)
    rod_group2_target: float = 0.0

    # Xenon / Iodine
    iodine_conc: float = 0.0         # Relative I-135 concentration
    xenon_conc: float = 0.0          # Relative Xe-135 concentration
    xenon_time_scale: float = 1.0    # Magic xenon scaler (1.0 = real-time)

    # Thermal
    thermal_power: float = 0.0       # MW (thermal)
    fission_power: float = 0.0       # MW (fission only, no decay heat)
    decay_heat_power: float = 0.0    # MW (decay heat)
    fuel_temp: float = 300.0         # degC
    coolant_temp_hot: float = 300.0  # degC (core exit)
    coolant_temp_cold: float = 290.0 # degC (core inlet, after SG)
    coolant_temp_avg: float = 295.0  # degC

    # Steam Generator
    throttle_pos: float = 0.0        # 0.0 = closed, 1.0 = fully open
    steam_flow: float = 0.0          # Relative steam flow

    # Detectors
    source_range: float = 0.0        # counts per second (log scale)
    intermediate_range: float = 0.0  # amps (log scale)
    power_range: float = 0.0         # percent power (linear)

    # Operational
    reactor_tripped: bool = False
    scram_time: float | None = None
```

### Why Flat, Not Nested

Consider the alternative: `state.neutronics.neutron_pop`, `state.thermal.fuel_temp`. This creates artificial boundaries. The thermal-hydraulics model needs `neutron_pop` (to compute power). Neutronics needs `fuel_temp` (for feedback). With nested state, every model needs cross-references. With flat state, every model just reads `state.fuel_temp` directly.

Flat state also makes save/load trivial: `dataclasses.asdict(state)` gives you a dict ready for JSON serialization.

---

## Input Handling: Non-Blocking Keyboard in the Terminal

### The Problem

Python's `input()` blocks. The sim loop cannot wait for keyboard input -- it must keep ticking physics and refreshing the display.

### The Solution

Use the `curses` module (Unix) or `msvcrt` (Windows) for non-blocking key reads. Better yet, use a thin abstraction that works on both:

```python
class InputHandler:
    def __init__(self, command_queue: deque):
        self.queue = command_queue

    def poll(self):
        """Non-blocking: read any pending keypresses, enqueue commands."""
        key = self._get_key_nonblocking()  # Platform-specific
        if key is None:
            return
        command = KEY_MAP.get(key)
        if command:
            self.queue.append(command)
```

### Command Queue Pattern

Input produces **commands**, not direct state mutations. This is critical because:

1. Automated scripts produce the same commands as keyboard input
2. Scenario triggers can inject commands
3. Input rate-limiting is natural (process queue at physics tick rate)
4. Replay/recording becomes possible

```python
@dataclass
class Command:
    type: str          # "rod1_raise", "rod1_lower", "throttle_open", etc.
    value: float = 1.0 # Step size or target value
    source: str = "keyboard"  # "keyboard", "script", "scenario"
```

The PhysicsEngine (specifically the ControlRods and SteamGenerator models) dequeue and process commands at the start of each physics tick.

---

## Display Architecture

### Refresh Strategy

Display is **completely decoupled** from physics. It reads ReactorState (read-only) and renders at a fixed wall-clock interval (10 Hz / every 100ms). This means:

- At 100x time warp, physics runs 100 steps between display refreshes, but display still updates at 10 Hz (smooth, no flicker)
- Display never slows down physics
- Display can be replaced or disabled for headless testing

### Rendering Approach

Use `curses` for full-screen terminal control. The display owns the screen layout and redraws in-place (no scrolling, no print statements).

```
+================================================================+
|  S I M L A B   -   PWR  REACTOR  SIMULATOR     TIME: 00:45:23  |
|  MODE: SANDBOX                          TIME WARP: [  10X  ]   |
+================================================================+
|                                                                  |
|  NEUTRON POWER     [|||||||||||||||||||          ] 72.3%         |
|  THERMAL POWER     [||||||||||||||||||           ] 68.1 MW      |
|                                                                  |
|  FUEL TEMP         [|||||||||||||                ] 542 C        |
|  COOLANT (HOT)     [|||||||||||                  ] 315 C        |
|  COOLANT (COLD)    [||||||||||                   ] 289 C        |
|  COOLANT (AVG)     [||||||||||                   ] 302 C        |
|                                                                  |
|  STEAM FLOW        [|||||||||||||||              ] 65.2%        |
|  THROTTLE          [||||||||||||||||||||         ] 80.0%        |
|                                                                  |
|  ROD GROUP 1       [|||||||||||||||||||||||||||||] 100.0%  OUT  |
|  ROD GROUP 2       [||||||||||||||||             ] 55.3%        |
|                                                                  |
|  REACTIVITY        -0.12 $                                      |
|  XENON WORTH       -1.45 $     IODINE:  2.3E+15                |
|  PERIOD            +182.4 s                                     |
|                                                                  |
|  SOURCE RNG  1.2E+03 CPS    STARTUP RATE:  +0.3 DPM            |
|  INTERMED    4.7E-06 AMP                                        |
|  POWER RNG   72.3 %                                             |
|                                                                  |
+================================================================+
|  [W/S] ROD GRP 1   [E/D] ROD GRP 2   [O/L] THROTTLE   [T] WARP|
+================================================================+
```

### Display Layers

```python
class Display:
    def __init__(self, screen):  # curses screen
        self.screen = screen
        self.gauges = GaugeRenderer()
        self.layout = LayoutManager(screen)

    def render(self, state: ReactorState):
        self.layout.draw_header(state)
        self.layout.draw_gauges(state, self.gauges)
        self.layout.draw_instruments(state)
        self.layout.draw_status_bar(state)
        self.layout.draw_controls_bar()
        self.screen.refresh()
```

### Blinking Critical Values

For the 1970s aesthetic, critical/alarm values should blink. In curses, use `A_BLINK` attribute. Blink triggers:

- Reactor period < 10 seconds (prompt critical approach)
- Fuel temp > high limit
- Power > 100% rated
- Reactor tripped (SCRAM indicator)

---

## Reactor State Machine

The reactor has distinct operational regimes. Model these explicitly, not implicitly.

```
                  +-----------+
                  | SHUTDOWN  |  (rods in, subcritical, no fission power)
                  +-----+-----+
                        |
                  rod withdrawal begins
                        |
                  +-----v-----+
                  |  STARTUP  |  (subcritical multiplication, source range)
                  +-----+-----+
                        |
                  k_eff crosses 1.0
                        |
                  +-----v-----+
                  | CRITICAL  |  (k_eff ~ 1.0, low power, intermediate range)
                  +-----+-----+
                        |
                  power ascension via rod withdrawal
                        |
                  +-----v-----+
                  |  POWER    |  (operating power, power range instruments)
                  +-----+-----+
                        |
           SCRAM (all rods drop instantly)
                        |
                  +-----v-----+
                  |  TRIPPED  |  (rods in, power dropping, decay heat only)
                  +-----+-----+
                        |
                  power decays below threshold
                        |
                  +-----v-----+
                  | SHUTDOWN  |  (back to start)
                  +-----------+
```

### State Machine Implementation

The state machine does NOT control physics. Physics runs the same equations regardless of state. The state machine determines:

1. **Which detectors are active** (source range only in startup, power range in power operation)
2. **What alarms trigger** (high power alarm only meaningful in POWER state)
3. **What the display emphasizes** (startup rate vs. percent power)
4. **What automated scripts are allowed** ("go critical" only from SHUTDOWN/STARTUP)
5. **Scenario objective checking** ("reach 75% power" only checks in POWER state)

```python
class ReactorMode(Enum):
    SHUTDOWN = "SHUTDOWN"
    STARTUP = "STARTUP"
    CRITICAL = "CRITICAL"
    POWER = "POWER"
    TRIPPED = "TRIPPED"

def determine_mode(state: ReactorState) -> ReactorMode:
    if state.reactor_tripped:
        if state.thermal_power < SHUTDOWN_THRESHOLD:
            return ReactorMode.SHUTDOWN
        return ReactorMode.TRIPPED
    if state.power_range > POWER_THRESHOLD:
        return ReactorMode.POWER
    if abs(state.reactivity_total) < CRITICAL_BAND:
        return ReactorMode.CRITICAL
    if state.rod_group1_pos > 0.0:
        return ReactorMode.STARTUP
    return ReactorMode.SHUTDOWN
```

**Key insight:** The mode is *derived* from state, not a separate state variable. This means we never have inconsistent mode -- if neutron power is at 50%, we are in POWER mode, period. No bugs where mode says STARTUP but power is at 75%.

---

## Script Engine: Automated Procedures

Scripts are **coroutines that observe state and emit commands**. They do not bypass the command queue or directly mutate state.

```python
class GoToCritical:
    """Gently withdraw rods until reactor goes critical."""

    def step(self, state: ReactorState) -> list[Command] | None:
        if state.reactor_mode == ReactorMode.CRITICAL:
            return None  # Done -- reactor is critical

        # Check startup rate is safe
        if state.startup_rate > MAX_SAFE_STARTUP_RATE:
            return []  # Wait, don't withdraw further

        # Withdraw Group 1 in small steps
        if state.rod_group1_pos < 1.0:
            return [Command("rod1_raise", value=0.01)]

        return []  # Rods fully out, waiting
```

### Why Coroutine-Like, Not Sequential

A sequential script (`withdraw_rod(); wait_for_critical(); ...`) would block the sim loop. Instead, the script's `step()` is called every physics tick. It inspects state and returns commands (or None if finished). This means:

- The operator can interrupt/cancel at any time
- Physics keeps running during the script
- Display keeps updating
- Multiple scripts could theoretically run simultaneously
- Script behavior is deterministic and testable

---

## Scenario System

Scenarios layer on top of sandbox mode. They provide:

1. **Initial conditions** (ReactorState snapshot)
2. **Objectives** (predicates on ReactorState)
3. **Failure conditions** (predicates on ReactorState)
4. **Optional constraints** (disable certain controls, lock time warp)

```python
@dataclass
class Scenario:
    name: str
    description: str
    initial_state: ReactorState
    objectives: list[Objective]
    failures: list[FailureCondition]
    constraints: ScenarioConstraints | None = None

@dataclass
class Objective:
    description: str
    check: Callable[[ReactorState], bool]
    completed: bool = False

@dataclass
class FailureCondition:
    description: str
    check: Callable[[ReactorState], bool]
    message: str  # What to show when triggered
```

### Sandbox vs. Scenario

Sandbox mode is simply a scenario with no objectives and no failure conditions. The `ScenarioManager` runs in both modes -- in sandbox, it just never triggers win/lose.

```python
class ScenarioManager:
    def check(self, state: ReactorState) -> ScenarioStatus:
        # Check failures first
        for f in self.scenario.failures:
            if f.check(state):
                return ScenarioStatus.FAILED

        # Check all objectives met
        if all(o.check(state) for o in self.scenario.objectives):
            return ScenarioStatus.COMPLETED

        return ScenarioStatus.IN_PROGRESS
```

---

## Patterns to Follow

### Pattern 1: Immutable Constants, Mutable State

All reactor physics constants (delayed neutron fractions, decay constants, heat capacity, thermal conductivity) go in a `ReactorParams` dataclass that is set once at initialization and never modified. State changes; parameters don't.

```python
@dataclass(frozen=True)
class ReactorParams:
    # Neutronics
    prompt_neutron_lifetime: float = 2e-5     # seconds
    delayed_fractions: tuple = (0.000215, 0.001424, 0.001274,
                                 0.002568, 0.000748, 0.000273)
    delayed_lambdas: tuple = (0.0124, 0.0305, 0.111, 0.301, 1.14, 3.01)
    neutron_source: float = 1.0               # Source strength (relative)

    # Reactivity coefficients
    alpha_fuel: float = -2.5e-5               # dk/k per degC (fuel temp)
    alpha_moderator: float = -5.0e-4          # dk/k per degC (moderator temp)

    # Thermal
    fuel_heat_capacity: float = 300.0         # MJ/degC
    coolant_heat_capacity: float = 200.0      # MJ/degC
    fuel_to_coolant_htc: float = 5.0          # MW/degC
    coolant_flow_rate: float = 100.0          # kg/s (constant)

    # etc.
```

### Pattern 2: Each Physics Model Is a Pure Function (Nearly)

Each model's `step()` method reads from ReactorState and ReactorParams, does math, writes results back to ReactorState. No hidden state in the model objects. This makes them testable in isolation.

```python
class Neutronics:
    def __init__(self, params: ReactorParams):
        self.params = params

    def step(self, state: ReactorState, dt: float):
        # Read
        n = state.neutron_pop
        rho = state.reactivity_total
        # ... compute ...
        # Write
        state.neutron_pop = n_new
        state.precursors = precursors_new
```

### Pattern 3: Reactivity Budget

Total reactivity is the **sum** of independent contributions. Compute each contribution separately and sum them. This makes debugging trivial -- you can see exactly why the reactor is subcritical/supercritical.

```python
state.reactivity_rods = rods.compute_worth(state)
state.reactivity_fuel_temp = params.alpha_fuel * (state.fuel_temp - params.fuel_temp_ref)
state.reactivity_moderator = params.alpha_moderator * (state.coolant_temp_avg - params.coolant_temp_ref)
state.reactivity_xenon = xenon.compute_worth(state)
state.reactivity_total = (state.reactivity_rods
                         + state.reactivity_fuel_temp
                         + state.reactivity_moderator
                         + state.reactivity_xenon)
```

### Pattern 4: Logarithmic Neutron Population

Neutron population spans many decades (source level ~1 to full power ~10^10). Track it as a linear value internally but display on log scale. For the ODE solver, the neutron population should remain in linear space (the equations are linear in n).

---

## Anti-Patterns to Avoid

### Anti-Pattern 1: Variable Timestep Physics

**What:** Using `wall_dt` directly as the physics timestep.
**Why bad:** Point kinetics with large, variable dt causes numerical instability. A lag spike of 200ms could cause neutron population to go to infinity or negative. Delayed neutron precursors with decay constants up to 3.01 s^-1 require dt < ~0.3s for basic Euler stability, but smaller is better.
**Instead:** Fixed 10ms timestep with accumulator pattern.

### Anti-Pattern 2: Direct State Mutation from Input

**What:** Keypress directly changes `state.rod_group1_pos += 0.1`.
**Why bad:** Bypasses rate limiting, allows impossible rod speeds, breaks script system, makes replay impossible.
**Instead:** Input -> Command queue -> Physics model processes commands with rate limits.

### Anti-Pattern 3: Physics Models Calling Each Other

**What:** `neutronics.step()` calls `thermal.get_temp()` which calls `steam.get_removal()`.
**Why bad:** Creates hidden coupling, makes execution order implicit, circular dependencies possible, hard to test.
**Instead:** PhysicsEngine orchestrates order. Each model reads flat state. One-tick-delayed feedback is fine.

### Anti-Pattern 4: Display Logic in Physics

**What:** Physics code decides what color to show, or formats numbers for display.
**Why bad:** Can't run headless tests, display changes break physics, physics changes break display.
**Instead:** Physics writes raw values to state. Display reads state and applies formatting, colors, gauge rendering.

### Anti-Pattern 5: Implicit Reactor Mode

**What:** Sprinkling `if neutron_pop > 1e6:` checks throughout physics code to change behavior.
**Why bad:** Mode transitions become unpredictable, different parts of code disagree on current mode.
**Instead:** Derive mode from state in one place. Physics equations are the same regardless of mode (the equations naturally handle all regimes).

---

## Data Flow: Complete Tick Cycle

```
Wall Clock Tick
    |
    v
[1] InputHandler.poll()
    - Read keyboard (non-blocking)
    - Append Command to queue
    |
    v
[2] PhysicsEngine.step(state, dt)   <-- may run N times per wall tick (time warp)
    |
    +--[2a] ScriptEngine.step(state)
    |       - Running scripts emit Commands -> queue
    |
    +--[2b] Process command queue
    |       - Rod commands -> rod position targets
    |       - Throttle commands -> throttle target
    |       - Scram command -> set reactor_tripped, drop all rods
    |
    +--[2c] ControlRods.step(state, dt)
    |       - Move rods toward targets (rate-limited)
    |       - Compute rod reactivity worth
    |
    +--[2d] Compute reactivity budget
    |       - Sum: rods + fuel_temp + moderator + xenon = total
    |
    +--[2e] Neutronics.step(state, dt)
    |       - Point kinetics ODE (n, precursors)
    |       - Compute fission power from neutron population
    |
    +--[2f] Xenon.step(state, dt)
    |       - I-135 production/decay
    |       - Xe-135 production/decay/burnup
    |       - Apply magic time scaler to dt for xenon ODEs only
    |
    +--[2g] DecayHeat.step(state, dt)
    |       - Update fission power history
    |       - Compute cumulative decay heat
    |       - thermal_power = fission_power + decay_heat_power
    |
    +--[2h] ThermalHydraulics.step(state, dt)
    |       - fuel_temp from power deposition
    |       - coolant_temp_hot from fuel-to-coolant heat transfer
    |       - coolant_temp_avg = (hot + cold) / 2
    |
    +--[2i] SteamGenerator.step(state, dt)
    |       - Heat removal based on throttle position
    |       - coolant_temp_cold from heat removal
    |
    +--[2j] Detectors.step(state, dt)
            - source_range from neutron_pop (with noise, log scale)
            - intermediate_range from neutron_pop
            - power_range as % of rated
    |
    v
[3] ScenarioManager.check(state)
    - Check objectives, failure conditions
    |
    v
[4] Display.render(state)           <-- only at DISPLAY_INTERVAL, not every physics tick
    - Read state (read-only)
    - Render ASCII gauges
    - Render instruments
    - Render status/mode
    - Refresh terminal
```

---

## Module Structure (Recommended)

```
simlab/
    __init__.py
    main.py                    # Entry point, curses.wrapper, arg parsing

    core/                      # Physics models (no I/O, no display)
        __init__.py
        state.py               # ReactorState, ReactorParams dataclasses
        neutronics.py          # Point kinetics ODE solver
        control_rods.py        # Rod positions, worth curves
        xenon.py               # I-135/Xe-135 with magic scaler
        thermal.py             # Fuel/coolant temperatures
        steam_generator.py     # SG heat removal
        decay_heat.py          # Decay heat model
        detectors.py           # Neutron detector ranges
        physics_engine.py      # Orchestrates all models in correct order

    sim/                       # Simulation control (loop, scripts, scenarios)
        __init__.py
        loop.py                # SimLoop: fixed timestep accumulator
        commands.py            # Command dataclass, command types
        script_engine.py       # Script runner, built-in scripts
        scripts/
            __init__.py
            go_critical.py     # Automated startup procedure
        scenario_manager.py    # Scenario loading, objective checking
        scenarios/
            __init__.py
            startup.py         # "Start up the reactor" scenario
            xenon_transient.py # "Handle xenon oscillation" scenario
            emergency.py       # "Emergency shutdown" scenario

    ui/                        # Terminal display (curses-based)
        __init__.py
        display.py             # Main display class
        gauges.py              # ASCII bar gauge renderer
        layout.py              # Screen region management
        input_handler.py       # Non-blocking keyboard input
        theme.py               # Colors, blink attributes, retro styling

    utils/                     # Shared utilities
        __init__.py
        math_helpers.py        # Clamp, lerp, log-scale conversions
```

### Why This Structure

- **core/** has zero imports from **sim/** or **ui/**. It is pure physics math. You can test every model by constructing a ReactorState, calling `.step()`, and asserting outputs. No terminal needed.
- **sim/** imports from **core/** but not from **ui/**. You can run the simulation headless (for testing, benchmarking, or batch runs).
- **ui/** imports from **core/** (for ReactorState type) but physics never imports from ui.
- **main.py** wires everything together: creates state, creates models, creates loop, creates display, runs.

Dependency direction: `main -> sim -> core`, `main -> ui -> core`. Never `core -> sim`, never `core -> ui`.

---

## Build Order (Dependencies Between Components)

The build order follows the dependency graph. You cannot meaningfully test downstream components without upstream ones.

### Phase 1: Foundation

**Build:** `ReactorState`, `ReactorParams`, `SimLoop` (skeleton), `PhysicsEngine` (skeleton)

Without the state dataclass and the main loop, nothing else can exist. The sim loop should be testable with a no-op physics engine that just increments time.

### Phase 2: Core Neutronics

**Build:** `Neutronics` (point kinetics ODE), `ControlRods` (positions + worth)

This is the heart. With just these two, you can withdraw rods and watch neutron population respond. Add a simple print-based display to verify. No thermal feedback yet (temperatures constant).

### Phase 3: Thermal Coupling

**Build:** `ThermalHydraulics`, `SteamGenerator`, reactivity feedback coefficients

Now the reactor has self-regulation. Withdraw rods -> power rises -> temperature rises -> negative feedback -> power stabilizes. This is the first "it feels like a real reactor" moment.

### Phase 4: Terminal Display

**Build:** `Display`, `GaugeRenderer`, `InputHandler`, `Layout`

Now you can actually operate the reactor from the terminal. Before this phase, testing was via headless assertions or print statements.

### Phase 5: Xenon and Decay Heat

**Build:** `Xenon` (with magic time scaler), `DecayHeat`

These add realism but are not needed for basic operation. Xenon is the "signature" feature for experienced operators. Decay heat matters for shutdown scenarios.

### Phase 6: Detectors and Instruments

**Build:** `Detectors` (source, intermediate, power range)

Adds instrument realism. Source range with noise during startup. Log-scale intermediate range. Linear power range.

### Phase 7: Scripts and Scenarios

**Build:** `ScriptEngine`, `GoToCritical` script, `ScenarioManager`, scenario definitions

These depend on everything else working. Scripts need the command queue. Scenarios need initial state serialization and objective checking.

### Phase 8: Polish

**Build:** Blinking alerts, sound (bell character), help screen, parameter tuning for realistic feel

---

## Cross-Platform Terminal Considerations

### curses on Windows

Python's `curses` module is not available on Windows by default. Options:

1. **windows-curses** (`pip install windows-curses`) -- provides curses on Windows. This is the simplest path and works with Windows Terminal.
2. **blessed** -- a higher-level terminal library that wraps curses on Unix and uses Windows APIs on Windows. More Pythonic but another dependency.
3. **Raw ANSI escape codes** -- write directly to stdout. Works everywhere but you reimplement curses poorly.

**Recommendation:** Use `curses` with `windows-curses` as a dependency on Windows. It is the most well-documented approach for full-screen terminal apps in Python. The `windows-curses` package is a single pip install with no transitive dependencies.

### Input Handling Cross-Platform

```python
import sys
import os

if os.name == 'nt':
    import msvcrt
    def get_key():
        if msvcrt.kbhit():
            return msvcrt.getch().decode('ascii', errors='ignore')
        return None
else:
    import curses
    def get_key(screen):
        screen.nodelay(True)
        try:
            return screen.getkey()
        except curses.error:
            return None
```

However, if using curses for display (which handles input natively via `screen.nodelay(True)` and `screen.getkey()`), the cross-platform input problem is already solved by curses/windows-curses.

---

## Scalability Considerations

| Concern | This Project | If Extended |
|---------|-------------|-------------|
| Physics compute | Trivial (10K steps/s in Python) | If spatial kinetics needed, move to NumPy or C extension |
| State size | ~50 floats, negligible | Add spatial mesh -> use NumPy arrays |
| Display update | curses refresh at 10Hz, fine | If web UI needed, separate display into client/server |
| Save/load | JSON serialize ReactorState | Already supported via flat dataclass |
| Multiple reactors | Not needed | ReactorState per reactor, PhysicsEngine per reactor |

---

## Sources and Confidence

| Claim | Confidence | Basis |
|-------|------------|-------|
| Fixed-timestep accumulator pattern | HIGH | Industry standard for real-time simulation (Gaffer on Games, Game Programming Patterns); decades of use in game engines and training simulators |
| Point kinetics ODE stability at 10ms dt | HIGH | Well-studied numerical analysis; Euler/RK4 stability regions with these decay constants are textbook material |
| One-tick-delayed thermal coupling | HIGH | Standard in training simulators (RETRAN, RELAP simplified modes); acceptable when feedback timescale >> dt |
| Command queue for input | HIGH | Standard game architecture pattern; decouples input source from action processing |
| curses + windows-curses for cross-platform terminal | HIGH | Widely used, mature, well-documented; windows-curses is actively maintained |
| Reactor state machine transitions | MEDIUM | Based on actual PWR operational procedures; simplified from real plant procedures but captures essential modes |
| Module structure | MEDIUM | Follows standard Python project conventions; specific split informed by dependency analysis above |
