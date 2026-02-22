# Experiment 3: Emergency Shutdown and Decay Heat -- Student Lab Sheet

## Experiment Information

| Field | Detail |
|---|---|
| **Duration** | 30-45 minutes |
| **Simulator Command** | `python -m simlab --scenario 3` |
| **Objective** | SCRAM the reactor and reduce average coolant temperature (T_ave) below 200 C |
| **Success Criteria** | T_ave < 200 C AND reactor scrammed AND power < 1% |
| **Failure Conditions** | T_fuel > 1200 C (fuel safety limit) OR SCRAM not initiated within 300 sim-seconds |
| **Key Controls** | SPACE = SCRAM, T = cycle time warp, R/F = open/close throttle |
| **Controls Reference** | [Keyboard Controls](../user/02-controls.md) |

## Pre-Lab Questions

Answer these questions before starting the experiment. They will help you understand the physics you are about to observe.

**1.** Define "decay heat." What is its physical origin, and why can it not be turned off by inserting control rods?

> *Your answer:*
>
>

**2.** The simulator models 3 decay heat groups with time constants of approximately 20 seconds, 43 minutes, and 10 hours. Immediately after shutdown from prolonged full-power operation, the total decay heat is approximately 7% of rated power (3400 MW$_t$). Calculate the decay heat power in MW.

> *Your answer:*
>
>

**3.** In a SCRAM, both rod groups insert simultaneously with a total combined worth of about 9000 pcm. The reactor's delayed neutron fraction is $\beta = 650$ pcm. Is the reactor "prompt critical" in the negative direction? What does this imply about the speed of the power drop?

> *Your answer:*
>
>

**4.** The SCRAM rod insertion follows a quadratic gravity model: $P(t) = P_{initial} \times (1 - t/2.5)^2 \times N_{steps}$, where $P_{initial}$ is the starting fractional position and $N_{steps} = 228$ total steps. Starting from fully withdrawn (step 228), what fraction of travel is completed after 1 second? After 2 seconds?

> *Your answer:*
>
>

**5.** Why is maintaining steam generator cooling (throttle open) important after a SCRAM? What would happen if cooling were lost?

> *Your answer:*
>
>

## Procedure

### Step 1: Launch the Simulator

Open a terminal and run:

```
python -m simlab --scenario 3
```

The simulator starts at 100% power with equilibrium xenon, iodine, and decay heat. The throttle is fully open (100%).

### Step 2: Record Initial Conditions

Before initiating the SCRAM, record all initial conditions in **Data Table 1**. Calculate T_ave as the average of T_hot and T_cold: $T_{ave} = (T_{hot} + T_{cold}) / 2$.

### Step 3: Initiate SCRAM

Press **SPACE** to initiate the SCRAM immediately. Record the sim time of SCRAM initiation.

**SCRAM initiated at sim time: __________ s**

The event log will display `*** SCRAM INITIATED ***`. Both rod group gauges will turn red with a "SCRAM" suffix.

### Step 4: Observe the Rod Drop

Observe the rod positions as they drop. Use 1x time warp to watch the drop in real time (it completes in approximately 2.5 sim-seconds). Record rod positions in **Data Table 2** at the indicated times after SCRAM. If you cannot catch exact times, record the time when rods reach 0/228 (fully inserted).

### Step 5: Record Power Drop

Record the power reading at each time interval in **Data Table 3**. Note the detector range (Power Range, Intermediate Range, or Source Range) as power drops through the instrument ranges.

### Step 6: Verify Throttle Setting

Verify the throttle is at 100% (fully open). If not, press **R** repeatedly until the throttle reaches 100%. Maximum heat removal through the steam generator is essential for the fastest possible cooldown.

### Step 7: Engage Time Warp

Press **T** twice to engage 100x time warp. The cooldown phase is a passive waiting process -- there is no active control needed after SCRAM. Time warp accelerates the simulation so you can observe the full cooldown within a reasonable lab time.

### Step 8: Record Cooldown Data

Record data in **Data Table 4** every 120 sim-seconds (watch the simulation clock in the header). Calculate T_ave for each reading. Continue recording until either "MISSION COMPLETE" appears or you have at least 8 readings.

### Step 9: Record Final Conditions

When `*** MISSION COMPLETE ***` appears in the event log, record the sim time and all final conditions in **Data Table 5**.

**Mission complete at sim time: __________ s**

### Step 10: Calculate Cooldown Time

Calculate the total cooldown time from SCRAM initiation to mission complete:

**Total cooldown time = __________ sim-seconds**

## Data Tables

### Data Table 1: Initial Conditions (Before SCRAM)

| Parameter | Value |
|---|---|
| Sim Time (s) | |
| Power (%) | |
| T_fuel (C) | |
| T_hot (C) | |
| T_cold (C) | |
| T_ave (C) (calculated) | |
| Rod Group 1 Position | |
| Rod Group 2 Position | |
| Throttle (%) | |
| Decay Heat (%) | |

### Data Table 2: SCRAM Rod Drop

| Time After SCRAM (s) | Rod Group 1 Position | Rod Group 2 Position |
|---|---|---|
| 0 (at SCRAM) | | |
| 0.5 | | |
| 1.0 | | |
| 1.5 | | |
| 2.0 | | |
| 2.5 | | |

### Data Table 3: Power Drop After SCRAM

| Time After SCRAM (s) | Power (%) | Decay Heat (%) | Detector Range |
|---|---|---|---|
| 1 | | | |
| 5 | | | |
| 10 | | | |
| 30 | | | |
| 60 | | | |

### Data Table 4: Cooldown Time Series

| Sim Time (s) | T_fuel (C) | T_hot (C) | T_cold (C) | T_ave (C) (calculated) | Decay Heat (%) |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |

*Continue on additional rows if needed. Record every 120 sim-seconds.*

### Data Table 5: Final Conditions at Mission Complete

| Parameter | Value |
|---|---|
| Sim Time (s) | |
| Power (%) | |
| T_fuel (C) | |
| T_hot (C) | |
| T_cold (C) | |
| T_ave (C) (calculated) | |
| Rod Group 1 Position | |
| Rod Group 2 Position | |
| Throttle (%) | |
| Decay Heat (%) | |

## Analysis Questions

Answer these questions using the data you collected.

**1.** Using Data Table 3, describe the power drop profile after SCRAM. How quickly did power reach 1%? Is this consistent with delayed neutron decay (longest group half-life approximately 56 seconds)?

> *Your answer:*
>
>

**2.** Using Data Table 4, plot (or sketch) T_ave versus sim time. What is the shape of this cooling curve? Does it match a single exponential or a sum of exponentials? Relate this to the 3-group decay heat model.

> *Your answer:*
>
>

**3.** Calculate the average cooling rate (degrees C per sim-minute) from your Data Table 4. Did the cooling rate change over time? Why?

> *Your answer:*
>
>

**4.** Compare the decay heat percentage from Data Table 3 (shortly after SCRAM) with the last reading in Data Table 4. How much did decay heat decrease, and approximately what fraction of the initial decay heat remains?

> *Your answer:*
>
>

**5.** From your Data Table 1 and Data Table 5, compute the total temperature drop: $\Delta T_{fuel}$, $\Delta T_{hot}$, $\Delta T_{cold}$. Which dropped the most and why? (Consider the different thermal masses and heat transfer paths.)

> *Your answer:*
>
>

**6.** The total time from SCRAM to T_ave < 200 C is your cooldown time. If the scenario had required T_ave < 100 C instead, estimate how much longer the cooldown would take. (Hint: consider which decay heat group dominates at long times and how that affects the cooling rate.)

> *Your answer:*
>
>

## Post-Lab Discussion Prompts

Reflect on the following questions. Be prepared to discuss your answers with the class.

**1.** In a real PWR, emergency core cooling systems (ECCS) are designed to provide cooling water even if normal systems fail. Why are these systems considered the most critical safety feature of a nuclear power plant?

> *Your answer:*
>
>

**2.** The Fukushima Daiichi accident (2011) demonstrated what happens when decay heat cannot be removed after shutdown. Based on your experiment, explain in your own words why maintaining cooling is non-negotiable even hours after a reactor SCRAM.

> *Your answer:*
>
>

**3.** If you were designing a next-generation reactor, what passive safety features might you incorporate to ensure decay heat removal without relying on pumps or operator action?

> *Your answer:*
>
>

**4.** How does this experiment change your understanding of the phrase "the reactor is shut down"? Is a shut-down reactor truly "off"?

> *Your answer:*
>
>

## Navigation

---

*Previous: [Experiment 2: Xenon Transient -- Student Lab Sheet](student-02-xenon-transient.md) | This is the final student lab sheet in the series*
