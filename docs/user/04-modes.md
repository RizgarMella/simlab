# Chapter 4: Operating Modes

SimLab has two operating modes -- **sandbox** and **scenario** -- and a **time warp** system that accelerates simulation speed. This chapter explains each mode's purpose, initial conditions, and behavior.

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
- **Time warp at 1x:** Real-time simulation

The event log shows "SIMLAB REACTOR CONTROL ONLINE" at startup.

### Full Operator Freedom

Sandbox mode imposes no constraints:

- **No objectives** -- there is nothing to achieve or fail
- **No win/lose conditions** -- you cannot "lose" in sandbox mode
- **No time limits** -- run as long as you want
- **All controls available** -- manual rod control (W/S/E/D), throttle (R/F), SCRAM (SPACE), go-critical automation (G), time warp (T). See the [Controls Reference](02-controls.md) for the complete key binding table.

### When to Use Sandbox Mode

- **First exploration:** Get familiar with the controls and display without pressure
- **Practicing maneuvers:** Try bringing the reactor critical, raising power, performing a SCRAM
- **Understanding reactor behavior:** Observe how temperature feedback works, how xenon builds up after power changes, how decay heat persists after shutdown
- **Experimenting freely:** What happens if you SCRAM at full power? What if you withdraw all rods and close the throttle? Sandbox mode lets you find out safely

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
- **SUCCESS** -- You met the objective. The event log shows `*** MISSION COMPLETE ***`
- **FAILED** -- You triggered a failure condition. The event log shows `*** MISSION FAILED ***`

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

### Go-Critical Automation and Time Warp

The go-critical automation operates in simulation time, not wall-clock time. Rod stepping within the automation uses `sim_dt` (wall_dt multiplied by time_warp), so the automation runs proportionally faster at higher warp factors. The 3 sim-second pause between bursts remains 3 sim-seconds regardless of warp.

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
