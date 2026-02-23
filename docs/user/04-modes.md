# Chapter 4: Operating Modes

SimLab has two primary operating modes -- **sandbox** and **scenario** -- plus a **v1 compatibility mode**, **save and load** for state persistence, **scoring** for performance evaluation, and a **time warp** system that accelerates simulation speed. This chapter explains each feature's purpose, initial conditions, and behavior.

## Sandbox Mode

Sandbox mode is the default mode when you run SimLab with no arguments:

```
python -m simlab
```

### Initial Conditions

The reactor starts at **cold shutdown**:

- **All rods fully inserted:** Group 1 at 0/228, Group 2 at 0/228
- **Neutron population near zero:** Only subcritical multiplication from the external neutron source produces a small, stable count
- **Temperatures at cold standby:** Approximately 280 C for fuel and coolant (equilibrium with the secondary side)
- **Throttle closed:** Steam generator heat removal fraction at 0% -- you must open it manually with the **R** key
- **No xenon:** At shutdown, xenon-135 has decayed away (or was never produced)
- **Boron at initial concentration:** Boron PPM starts at cold shutdown levels (computed for equilibrium)
- **Pressurizer at reference conditions:** Pressure at ~2235 psi, level at ~60%
- **Time warp at 1x:** Real-time simulation

The event log shows "SIMLAB REACTOR CONTROL ONLINE" at startup.

### Full Operator Freedom

Sandbox mode imposes no constraints:

- **No objectives** -- there is nothing to achieve or fail
- **No win/lose conditions** -- you cannot "lose" in sandbox mode
- **No time limits** -- run as long as you want
- **All controls available** -- manual rod control (W/S/E/D), throttle (R/F), boron (A/Z/X), pressurizer (H/J), alarm acknowledgment (K), automation (G/P/L), save (F5), time warp (T), SCRAM (SPACE). See the [Controls Reference](02-controls.md) for the complete key binding table.

### When to Use Sandbox Mode

- **First exploration:** Get familiar with the controls and display without pressure
- **Practicing maneuvers:** Try bringing the reactor critical, raising power, performing a SCRAM
- **Understanding reactor behavior:** Observe how temperature feedback works, how xenon builds up after power changes, how decay heat persists after shutdown
- **Learning v2 features:** Experiment with boron chemistry, pressurizer control, and alarm response
- **Experimenting freely:** What happens if you SCRAM at full power? What if you dilute boron while at high power? Sandbox mode lets you find out safely

## Scenario Mode

Scenario mode launches a guided mission with specific initial conditions, objectives, and success/failure criteria:

```
python -m simlab --scenario N
```

Where `N` is the scenario number (1, 2, or 3).

### Scenario Display

In scenario mode, the header's second row shows the scenario name, objective text, and current status:

```
SCENARIO: STARTUP TO POWER  |  ACHIEVE 50% POWER AND HOLD STABLE FOR 30 SEC  |  TARGET: 45-55% POWER
```

### Objective Checking

The scenario system checks your progress every frame (approximately 10 times per second):

- **IN_PROGRESS** -- You have not yet met the success criteria and have not triggered a failure condition
- **SUCCESS** -- You met the objective. The event log shows `*** MISSION COMPLETE ***` followed by a performance score report
- **FAILED** -- You triggered a failure condition. The event log shows `*** MISSION FAILED ***` followed by a performance score report

**The simulation continues after success or failure.** You can keep experimenting with the reactor in its current state or press **Q** to quit. There is no automatic restart -- if you want to try again, quit and relaunch the scenario.

### Available Scenarios

SimLab includes three predefined scenarios. Detailed step-by-step walkthroughs are provided in Chapters 5-7.

#### Scenario 1: Startup to Power

```
python -m simlab --scenario 1
```

- **Name:** STARTUP TO POWER
- **Objective:** Achieve 50% power and hold stable for 30 seconds
- **Starting conditions:** Cold shutdown (all rods in, near-zero power, cold temperatures, throttle closed)
- **Xenon speed:** 60x (xenon effects visible but not glacially slow)
- **Success:** Power between 45% and 55% for 30 continuous sim-seconds
- **Failure:** None -- you cannot fail this scenario, but you can take as long as you need

This scenario teaches basic reactor startup: withdrawing rods to achieve criticality, managing power ascent, opening the throttle, and stabilizing at a target power level.

#### Scenario 2: Xenon Transient

```
python -m simlab --scenario 2
```

- **Name:** XENON TRANSIENT
- **Objective:** Reduce power from 100% to 50% and hold stable for 60 seconds
- **Starting conditions:** 100% power with equilibrium xenon and iodine, throttle fully open
- **Xenon speed:** 120x (compresses the multi-hour xenon transient to minutes)
- **Success:** Power between 45% and 55% for 60 continuous sim-seconds
- **Failure:** Power exceeds 110% or drops below 5%

This scenario teaches xenon transient management. When you reduce power, iodine-135 decays into xenon-135 faster than xenon is burned away, causing a xenon buildup that adds negative reactivity. You must compensate by withdrawing rods while avoiding overshoot.

#### Scenario 3: Emergency Shutdown

```
python -m simlab --scenario 3
```

- **Name:** EMERGENCY SHUTDOWN
- **Objective:** SCRAM the reactor and reduce average coolant temperature below 200 C
- **Starting conditions:** 100% power with equilibrium xenon, throttle fully open
- **Success:** T_ave below 200 C, reactor scrammed, and power below 1%
- **Failure:** Fuel temperature exceeds 1200 C, or SCRAM not initiated within 300 sim-seconds

This scenario teaches emergency procedures: initiating a SCRAM, understanding the power drop from rod insertion, managing decay heat with the throttle, and waiting for temperatures to decrease.

### Invalid Scenario Numbers

If you provide an invalid scenario number, the simulator prints the available scenarios and exits:

```
$ python -m simlab --scenario 5
Error: scenario 5 does not exist. Valid range: 1-3
Available scenarios:
  1  STARTUP TO POWER
  2  XENON TRANSIENT
  3  EMERGENCY SHUTDOWN
```

## v1 Compatibility Mode

v1 compatibility mode runs the simulator with all v2 physics features disabled, producing behavior identical to SimLab v1.0:

```
python -m simlab --v1
```

### What v1 Mode Disables

The `--v1` flag disables four v2 physics systems:

| Feature | Effect When Disabled |
|---------|---------------------|
| Boron control | No boron PPM tracking, A/Z/X keys inactive, boron reactivity term zeroed |
| Samarium dynamics | No Pm-149/Sm-149 tracking, samarium reactivity term zeroed |
| Pressurizer tracking | No pressure/level dynamics, H/J keys show "PRESSURIZER DISABLED" |
| Alarm monitoring | No alarm evaluation, K key shows "ALARMS DISABLED", ALARMS panel shows "DISABLED" |

The SYSTEMS panel shows only throttle, xenon worth, and decay heat (the original v1 display). The key legend and display adapt to the reduced feature set.

### When to Use v1 Mode

- **Comparing v1 and v2 behavior:** Run the same scenario in both modes to see how v2 features affect reactor operation
- **Running legacy experiments:** Reproduce v1.0 simulation results exactly
- **Simplifying for beginners:** Remove v2 complexity while learning basic reactor dynamics
- **Isolating physics effects:** Disable specific systems to study others in isolation

### Granular Feature Toggles

For intermediate configurations between full v1 and full v2, use per-feature flags:

```
python -m simlab --no-boron         # Disable only boron control
python -m simlab --no-samarium      # Disable only samarium dynamics
python -m simlab --no-pressurizer   # Disable only pressurizer tracking
python -m simlab --no-alarms        # Disable only alarm monitoring
```

Flags can be combined: `python -m simlab --no-alarms --no-pressurizer` runs with boron and samarium active but without pressurizer or alarm systems.

The `--v1` flag is equivalent to specifying all four `--no-*` flags simultaneously.

## Save and Load

SimLab supports saving and loading complete reactor state for session persistence and experimentation.

### Saving State (F5 Key)

Press **F5** at any time during simulation to save the complete reactor state:

- Saves to a timestamped JSON file in the current directory (e.g., `reactor_20260223_143052.json`)
- The save includes all 35 mutable state fields: ODE vector (neutron population, precursors, temperatures, fission products), rod positions, boron concentration, pressurizer state, throttle position, time warp, configuration flags, and simulation clock
- The event log shows `STATE SAVED:` followed by the file name
- A version field is included for forward compatibility

### Loading State (--load Flag)

```
python -m simlab --load reactor_20260223_143052.json
```

Loading restores the exact reactor state from the save file. Important notes:

- **Loading always forces sandbox mode** -- any active scenario is cleared, regardless of whether a `--scenario` flag was provided
- **The save file's feature configuration takes precedence over CLI flags** -- if the save was created with boron enabled, loading will enable boron regardless of `--no-boron` on the command line
- **Save files include a version field** -- v1-era saves loaded into v2 will have new fields (samarium, boron, pressurizer, alarms) initialized to default values
- The event log shows `STATE LOADED:` followed by the file name

### Save/Load Workflow

A common workflow for experimentation:

1. Bring the reactor to an interesting state (e.g., 50% power with equilibrium xenon)
2. Press **F5** to save
3. Experiment freely (try aggressive maneuvers, trigger alarms, SCRAM)
4. Quit and reload the save to return to the pre-experiment state: `python -m simlab --load <file>`

## Scoring

When completing a scenario (either success or failure), the simulator displays a performance score report in the event log. Scoring is an educational tool -- it helps you understand what "good" reactor operation looks like.

### Score Report Format

The score report appears in the event log immediately after the mission complete or mission failed message:

```
--- PERFORMANCE SCORE ---
  TIME TO CRITICAL        85.0 / 100  145s
  POWER CONTROL           90.0 / 100  MAX 52.3%
  STABILITY               75.0 / 100  12 / 30 SEC
  TOTAL                   83.5 / 100
----------------------------------------
```

Each line shows:
- **Category name**: What aspect of operation is being evaluated
- **Score**: 0 to 100 points for that category
- **Detail**: Specific metric value that determined the score

The **TOTAL** is a weighted average of all category scores.

### Per-Scenario Scoring Categories

**Scenario 1 -- Startup to Power:**

| Category | Weight | What It Measures | High Score | Low Score |
|----------|--------|-----------------|------------|-----------|
| TIME TO CRITICAL | 30% | Time to achieve criticality | Under 60s | Over 300s |
| POWER CONTROL | 35% | Maximum power overshoot above target | Stayed under 55% | Large overshoot |
| STABILITY | 35% | Time held within the 45-55% band | Full 30s in band | Minimal time in band |

**Scenario 2 -- Xenon Transient:**

| Category | Weight | What It Measures | High Score | Low Score |
|----------|--------|-----------------|------------|-----------|
| POWER EXCURSION | 35% | Minimum power during the transient | Stayed above 40% | Deep power dip |
| ROD MANIPULATION | 30% | Number of rod position changes | Fewer changes (smooth operation) | Excessive changes |
| STABILITY | 35% | Time held within the 45-55% band | Full 60s in band | Minimal time in band |

**Scenario 3 -- Emergency Shutdown:**

| Category | Weight | What It Measures | High Score | Low Score |
|----------|--------|-----------------|------------|-----------|
| SCRAM RESPONSE | 40% | Time from scenario start to SCRAM | Immediate (< 5s) | Delayed |
| COOLDOWN RATE | 30% | How quickly T_ave reaches target | Fast cooldown | Slow cooldown |
| FUEL TEMP MARGIN | 30% | Maximum fuel temperature during scenario | Well under 1200 C limit | Close to limit |

### Scoring Notes

- Scores are displayed on both **success and failure** for educational value -- even a failed attempt provides useful feedback
- Scoring uses **simulation time**, not wall-clock time, so time warp settings do not affect scores
- Scores are purely informational -- they do not affect scenario pass/fail conditions

## Time Warp

The time warp system multiplies the simulation time step, making the simulated reactor run faster than real time. Press **T** to cycle through the available warp factors.

### Warp Cycle

```
1x  -->  10x  -->  100x  -->  1x  -->  ...
```

- **1x (default):** Real-time simulation. One real second equals one simulated second.
- **10x:** Moderate acceleration. One real second equals 10 simulated seconds.
- **100x:** Maximum acceleration. One real second equals 100 simulated seconds.

For a full list of all keyboard controls, see the [Controls Reference](02-controls.md).

### Display Indicators

- The header shows the current factor: `WARP: 1X`, `WARP: 10X`, or `WARP: 100X`
- Each warp change is logged in the event log: `TIME WARP 10X`

### Physics Accuracy at All Speeds

The physics engine maintains accuracy at all warp speeds through adaptive sub-stepping. The RK4 integrator breaks each wall-clock frame into smaller simulation time steps as needed, ensuring that the same physical behavior occurs regardless of warp factor. A reactor startup at 1x produces the same results as one at 100x -- just faster.

### Automation and Time Warp

All automation scripts (go-critical, power ascension, load follow) operate in simulation time, not wall-clock time. Rod stepping within the automation uses `sim_dt` (wall_dt multiplied by time_warp), so automation runs proportionally faster at higher warp factors.

### When to Use Each Warp Factor

| Warp | Use Case |
|------|----------|
| **1x** | Precise manual rod control, observing fast transients (SCRAM), initial startup |
| **10x** | Moderate acceleration for power ascent, waiting for temperatures to stabilize |
| **100x** | Long transients: xenon buildup/decay (~hours of sim-time), cooldown after SCRAM, waiting for decay heat to decrease |

### Caution at High Warp

At 100x warp, manual rod control is effectively 100 times faster than intended. A single held keypress at the rod rate limit of 72 steps per minute becomes effectively 7200 steps per minute in simulation time. This means:

- Rod positions can change rapidly with minimal key input
- Fine power adjustments become difficult
- It is best to reduce warp to 1x or 10x before making manual rod changes

The throttle is not rate-limited, so throttle adjustments work the same at any warp factor (each keypress still changes by 5%).

## Navigation

- **Previous:** [Chapter 3: Display Elements Reference](03-display.md)
- **Next:** [Chapter 5: Scenario 1 -- Startup to Power](05-startup-to-power.md)

---

*SimLab User Manual -- Chapter 4: Operating Modes*
