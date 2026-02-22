# Experiment 2: Xenon Transient and Power Recovery -- Student Lab Sheet

## Experiment Information

| Field | Detail |
|---|---|
| **Duration** | 60-75 minutes |
| **Simulator Command** | `python -m simlab --scenario 2` |
| **Objective** | Reduce power to 45-55% and hold stable for 60 continuous sim-seconds |
| **Starting Conditions** | 100% power, equilibrium xenon, throttle fully open, xenon speed 120x |
| **Failure: Over-power** | Power exceeds 110% |
| **Failure: Under-power** | Power drops below 5% |

## Pre-Lab Questions

Answer these questions before beginning the experiment. Show your work.

**1.** Xe-135 has a half-life of 9.14 hours and I-135 has a half-life of 6.57 hours. Which isotope decays faster? Calculate the decay constant (lambda = ln(2) / t_half) for each in units of 1/s.

> *Your answer:*

**2.** At 100% power equilibrium, the xenon worth is -2500 pcm. What does this mean physically? How does this compare to the total delayed neutron fraction beta = 650 pcm? What does the ratio tell you about xenon's significance?

> *Your answer:*

**3.** Xe-135 is produced by two paths: directly from fission (yield = 0.0023) and from I-135 decay (yield = 0.0639). Which path dominates, and by what ratio? What fraction of total xenon production comes from iodine decay?

> *Your answer:*

**4.** After a sudden power reduction from 100% to 50%, describe qualitatively what happens to the xenon concentration in the first few hours. Why does xenon increase even though fission power has decreased?

> *Your answer:*

**5.** The scenario uses a xenon speed factor of 120x. If the real xenon transient peaks at approximately 11 hours after a power change, when will the peak occur in sim-time? Express your answer in minutes.

> *Your answer:*

**6.** Rod Group 2 has a total worth of 1000 pcm. If xenon worth changes by 2000 pcm during the transient, is Group 2 alone sufficient to compensate for the full xenon swing? What does this imply about your rod compensation strategy?

> *Your answer:*

## Procedure

Follow these steps carefully. Record data at each data collection point. See the [Keyboard Controls Reference](../user/02-controls.md) for a complete list of controls.

### Step 1: Launch Simulator

Launch the Xenon Transient scenario:

```
python -m simlab --scenario 2
```

### Step 2: Record Initial Conditions

Record all initial conditions in **Data Table 1** below. Read each value from the simulator display.

### Step 3: Reduce Throttle

Press **F** ten times to close the throttle to approximately 50%. Record the throttle reading.

### Step 4: Insert Rods to Reduce Power

Press **D** to insert Rod Group 2 (regulating rods). Make small adjustments -- 2-3 steps at a time. Watch power begin decreasing toward 50%.

### Step 5: Engage Time Warp

Press **T** for 10x warp. Record the time warp setting. The xenon transient takes several sim-minutes to develop at 120x xenon speed.

**Important:** Stay at 10x warp for the entire transient. Do not use 100x warp until after the xenon transient has settled -- the dynamics evolve too fast at 100x to respond effectively.

### Step 6: Record Transient Time Series

As the xenon transient develops, record data in **Data Table 2** at regular intervals. Every 60 sim-seconds (watch the simulation clock), record all columns. Continue for at least 10 readings, spanning the entire transient from initial power reduction through xenon peak and into recovery.

### Step 7: Compensate During Xenon Buildup

During the buildup phase (xenon worth becoming more negative), withdraw Rod Group 2 by pressing **E** in small increments (1-2 steps at a time) to compensate for the increasing negative reactivity. Record each rod adjustment in **Data Table 3**, including the sim time, the action taken, rod position before and after, xenon worth, and power at the time of each adjustment.

### Step 8: Identify the Xenon Peak

Watch for the moment when xenon worth stops becoming more negative and begins returning toward equilibrium. **Mark this time clearly in your data.** This is the xenon peak -- the inflection point where your compensation strategy must reverse.

### Step 9: Compensate During Xenon Decay

After the peak, xenon decays and its negative reactivity decreases. Power will tend to rise. Be prepared to re-insert Rod Group 2 by pressing **D** as power begins climbing above 50%. Continue recording rod adjustments in **Data Table 3**.

### Step 10: Stabilize and Complete

Stabilize power within the 45-55% band. The status bar shows `STABLE: X/60 SEC` while power remains in band. When the timer reaches 60 continuous sim-seconds, `*** MISSION COMPLETE ***` appears in the event log.

Record final conditions in **Data Table 4**.

**If MISSION FAILED:** Record the failure reason (over-power or under-power), the conditions at failure, and what you think went wrong. Press **Q** to quit, relaunch the scenario, and try again. Note what you would do differently on the second attempt.

## Data Tables

### Data Table 1: Initial Conditions (100% Power Equilibrium)

| Parameter | Value |
|---|---|
| Power (%) | |
| T_fuel (C) | |
| T_hot (C) | |
| T_cold (C) | |
| Rod Group 1 Position | |
| Rod Group 2 Position | |
| Xenon Worth (pcm) | |
| Throttle (%) | |
| Detector Range | |

### Data Table 2: Xenon Transient Time Series

Record at least 10 readings at approximately 60 sim-second intervals. Mark the xenon peak with an asterisk (*).

| Reading | Sim Time (s) | Power (%) | Xenon Worth (pcm) | Rod Group 2 Position | T_fuel (C) | T_hot (C) |
|---|---|---|---|---|---|---|
| 1 | | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |
| 4 | | | | | | |
| 5 | | | | | | |
| 6 | | | | | | |
| 7 | | | | | | |
| 8 | | | | | | |
| 9 | | | | | | |
| 10 | | | | | | |
| 11 | | | | | | |
| 12 | | | | | | |

### Data Table 3: Rod Compensation Log

Record every rod adjustment during the transient. Use "W" for withdraw and "I" for insert.

| Entry | Sim Time (s) | Action (W/I) | Rod Group 2 Before | Rod Group 2 After | Xenon Worth (pcm) | Power (%) |
|---|---|---|---|---|---|---|
| 1 | | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |
| 4 | | | | | | |
| 5 | | | | | | |
| 6 | | | | | | |
| 7 | | | | | | |
| 8 | | | | | | |
| 9 | | | | | | |
| 10 | | | | | | |
| 11 | | | | | | |
| 12 | | | | | | |
| 13 | | | | | | |
| 14 | | | | | | |
| 15 | | | | | | |

### Data Table 4: Final Steady State (~50% Power Equilibrium)

| Parameter | Value |
|---|---|
| Power (%) | |
| T_fuel (C) | |
| T_hot (C) | |
| T_cold (C) | |
| Rod Group 1 Position | |
| Rod Group 2 Position | |
| Xenon Worth (pcm) | |
| Throttle (%) | |
| Detector Range | |

## Analysis Questions

Answer these questions using the data you collected.

**1.** Using Data Table 2, plot (or sketch) xenon worth versus sim time. Mark the equilibrium value at the start, the peak value, and the time of the peak on your plot. Describe the shape of this curve.

> *Your answer:*

**2.** From your plot, how long after the initial power reduction did xenon reach its peak? Using the 120x speed factor, convert this to real-world hours. Compare your result to the expected ~11 hours. Explain any difference.

> *Your answer:*

**3.** Calculate the total change in xenon worth from the initial equilibrium to the peak (Delta_rho_xe = peak value - initial value). Compare this to Rod Group 2's total worth (1000 pcm). Was Group 2 sufficient to compensate for the full xenon swing? If not, what limited the impact?

> *Your answer:*

**4.** Using Data Table 3, count how many rod adjustments you made during the buildup phase (before the xenon peak) versus the decay phase (after the xenon peak). Which phase required more active intervention? Why?

> *Your answer:*

**5.** Compare Data Table 1 (initial state at 100% power) with Data Table 4 (final state at ~50% power). How does the equilibrium xenon worth differ between the two power levels? Is the new equilibrium xenon worth more negative or less negative than at 100% power? Explain why this is expected.

> *Your answer:*

**6.** If you experienced a MISSION FAILED, describe the failure mode. Was it over-compensation (power exceeded 110%) or under-compensation (power dropped below 5%)? At what point in the transient did the failure occur? How would you change your strategy on a subsequent attempt?

> *Your answer:*

**7.** Why is this experiment harder than Experiment 1 (which required only 30 seconds of stability)? What makes the 60-second stability requirement particularly challenging during a xenon transient, when the xenon worth is continuously changing?

> *Your answer:*

## Post-Lab Discussion Prompts

Reflect on these broader questions after completing the experiment.

**1.** In a real PWR, operators use detailed xenon worth predictions computed by the plant computer. These predictions show the expected xenon trajectory for the next 24-48 hours. How would having a predictive xenon display change your compensation strategy compared to the reactive approach you used in this experiment?

> *Your answer:*

**2.** Some reactor designs use chemical shim (boric acid dissolved in the primary coolant) in addition to control rods to manage xenon transients. What advantage might chemical shim provide over rods alone for compensating slow, large reactivity changes like the xenon transient?

> *Your answer:*

**3.** Explain in your own words why the xenon transient is considered the single largest operational challenge in PWR operations. Reference specific observations from your experiment (xenon worth magnitude, compensation difficulty, failure modes).

> *Your answer:*

## Navigation

*Previous: [Experiment 1 Student Lab Sheet](student-01-startup-to-power.md) | Next: [Experiment 3 Student Lab Sheet](student-03-emergency-shutdown.md)*

---

*SimLab Reactor Lab Experiments -- Experiment 2 Student Lab Sheet*
