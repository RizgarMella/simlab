# Experiment 1: Cold Startup to Full Power -- Student Lab Sheet

## Experiment Information

| Field | Detail |
|-------|--------|
| **Duration** | 45-60 minutes |
| **Simulator command** | `python -m simlab --scenario 1` |
| **Objective** | Bring the reactor from cold shutdown to 45-55% power and hold stable for 30 continuous sim-seconds |
| **Success indicator** | `*** MISSION COMPLETE ***` appears in the event log |
| **Controls reference** | [Keyboard Controls](../user/02-controls.md) |

## Pre-Lab Questions

Answer these questions **before** starting the simulator. You will need the answers to interpret your experimental observations.

**Q1.** Define subcritical multiplication. If k_eff = 0.95, what is the multiplication factor M?

> *Your answer:*
>
>

**Q2.** The simulator uses 6 delayed neutron groups with a total delayed fraction beta = 0.0065. What is the significance of beta for reactor control? What would happen if beta were zero?

> *Your answer:*
>
>

**Q3.** Rod Group 1 has a total worth of 8000 pcm and Group 2 has 1000 pcm. The core excess reactivity (all rods fully inserted) is -1000 pcm. Approximately how far must Group 1 be withdrawn to reach criticality? *(Hint: the rods follow an S-curve (sin^2) worth profile -- the integral worth at position x out of 228 steps is W(x) = W_total * [x/228 - sin(2*pi*x/228)/(2*pi)]. Criticality occurs when total reactivity = 0, i.e., the rod worth inserted equals 1000 pcm.)*

> *Your answer:*
>
>

**Q4.** What are the fuel temperature coefficient (FTC) and moderator temperature coefficient (MTC)? Are they positive or negative in a PWR, and why does this matter for safety?

> *Your answer:*
>
>

**Q5.** Why must you open the steam throttle before beginning a power ascension?

> *Your answer:*
>
>

## Procedure

Follow these steps carefully, recording data at each collection point.

### Step 1: Launch the Simulator

Open a terminal and run:

```
python -m simlab --scenario 1
```

The scenario header should display: `SCENARIO: STARTUP TO POWER`

### Step 2: Record Initial Conditions

Before touching any controls, observe and record the initial state of the reactor in **Data Table 1**.

### Step 3: Open Steam Throttle

Press **R** ten times to open the throttle to approximately 50%. Each press adds 5%. Record the throttle reading after adjustment.

**Throttle after adjustment:** _____%

### Step 4: Begin Rod Withdrawal

Choose one approach:

- **Option A -- Go-Critical Automation:** Press **G** to start the automated startup. Watch the event log for `AUTO: GO CRITICAL INITIATED`.
- **Option B -- Manual Withdrawal:** Hold **W** to raise Rod Group 1. Watch the CPS reading climb on the Source Range detector.

**Method chosen (circle one):** Automation / Manual

### Step 5: Engage Time Warp

Press **T** once to engage 10x time warp. The header should display `WARP: 10X`.

**Time warp setting:** _____x

### Step 6: Record Approach to Criticality

As Rod Group 1 withdraws, record data in **Data Table 2** at these five rod position checkpoints: 50, 100, 150, 180, and 200 steps. If using automation, you may need to watch the rod position gauge and record quickly as it passes each checkpoint.

### Step 7: Record Criticality Point

When the reactor achieves criticality (self-sustaining power rise, automation announces `AUTO: CRITICALITY ACHIEVED` if applicable), record the conditions in **Data Table 3**.

### Step 8: Monitor Power Ascension

Watch the POWER gauge as power rises from criticality toward the target band. Record data in **Data Table 4** at these five power levels: 1%, 10%, 25%, 40%, and 50%.

### Step 9: Fine-Tune at Target Power

When power approaches 45-55%:

- Use **E** (raise) / **D** (lower) for Rod Group 2 to make fine power adjustments
- Use **R** (open) / **F** (close) to adjust the throttle for temperature control
- Make small, deliberate adjustments -- a single keypress is often enough
- The status bar shows `STABLE: X/30 SEC` when power is within the target band

### Step 10: Hold Stable and Record Final State

When `*** MISSION COMPLETE ***` appears in the event log, record the final steady-state conditions in **Data Table 5**.

## Data Tables

### Data Table 1: Initial Conditions

Record these values from the simulator display before making any control changes.

| Parameter | Value |
|-----------|-------|
| Power (% or CPS) | |
| Detector range | |
| T_fuel (degC) | |
| T_hot (degC) | |
| T_cold (degC) | |
| Rod Group 1 (steps) | |
| Rod Group 2 (steps) | |
| Throttle (%) | |

### Data Table 2: Approach to Criticality

Record these values as Rod Group 1 passes each position checkpoint.

| Rod 1 Position (steps) | CPS or Power (%) | Detector Range | Total Reactivity (pcm) | Notes |
|------------------------|-------------------|----------------|------------------------|-------|
| 50 | | | | |
| 100 | | | | |
| 150 | | | | |
| 180 | | | | |
| 200 | | | | |

### Data Table 3: Criticality Point

Record the exact conditions when the reactor achieves criticality.

| Parameter | Value |
|-----------|-------|
| Rod Group 1 position (steps) | |
| Sim time at criticality (s) | |
| Detector range | |
| Power level (% or CPS) | |

### Data Table 4: Power Ascension

Record these values as power passes each level during the ascension.

| Power (%) | T_fuel (degC) | T_hot (degC) | T_cold (degC) | Rod Group 1 (steps) | Rod Group 2 (steps) | Throttle (%) |
|-----------|---------------|--------------|---------------|---------------------|---------------------|-------------|
| 1 | | | | | | |
| 10 | | | | | | |
| 25 | | | | | | |
| 40 | | | | | | |
| 50 | | | | | | |

### Data Table 5: Final Steady State

Record the stable conditions after `MISSION COMPLETE`.

| Parameter | Value |
|-----------|-------|
| Power (%) | |
| Detector range | |
| T_fuel (degC) | |
| T_hot (degC) | |
| T_cold (degC) | |
| Rod Group 1 (steps) | |
| Rod Group 2 (steps) | |
| Throttle (%) | |

## Analysis Questions

Answer these questions using the data you recorded in the tables above.

**A1.** Plot (or sketch) the relationship between Rod Group 1 position and neutron count/power from Data Table 2. Is this relationship linear? Explain why or why not using the S-curve (sin^2) rod worth profile.

> *Your answer:*
>
>

**A2.** Compare Data Table 1 (initial conditions) with Data Table 5 (final steady state). Which parameters changed the most? Relate each major change to the underlying physics (e.g., why did T_fuel change by that amount? What determines the final T_hot?).

> *Your answer:*
>
>

**A3.** At what rod position did criticality occur (Data Table 3)? Is this consistent with the core excess reactivity of -1000 pcm and Rod Group 1's total worth of 8000 pcm? Show your reasoning. *(Hint: use the S-curve integral worth formula from Pre-Lab Q3 to estimate the rod worth at the critical position.)*

> *Your answer:*
>
>

**A4.** Using Data Table 4, describe how T_fuel and T_hot changed during power ascension. What is the physical relationship between power level and fuel temperature? Why does T_hot increase more than T_cold?

> *Your answer:*
>
>

**A5.** Did you need to adjust Rod Group 2 to stabilize at 50%? If so, why was this necessary? What would happen if you only had Group 1 (8000 pcm total worth) available for fine control?

> *Your answer:*
>
>

**A6.** If the FTC (Doppler coefficient) is -3 pcm/degC and the fuel temperature rose by approximately 300 degC from cold shutdown to 50% power, estimate the total Doppler reactivity feedback in pcm. How does this compare to the total rod worth you inserted during the startup? What compensates for this negative feedback to maintain criticality at power?

> *Your answer:*
>
>

## Post-Lab Discussion Prompts

Reflect on the experiment and consider these broader questions.

**D1.** In a real PWR, the startup process takes several hours and involves extensive procedural checks at each step. What safety considerations would exist in a real plant that the simulator does not model? *(Consider: technical specifications, administrative controls, redundant safety systems, regulatory requirements.)*

> *Your answer:*
>
>

**D2.** How does the go-critical automation compare to manual rod withdrawal? What advantages and limitations does each approach have? In what situations might an operator prefer one method over the other?

> *Your answer:*
>
>

**D3.** If you were designing a control system for an actual reactor, what automatic protection features would you add beyond the manual SCRAM? *(Consider: automatic SCRAM triggers, rod withdrawal interlocks, power rate limiters, temperature alarms.)*

> *Your answer:*
>
>

**D4.** The simulator uses a time warp feature to compress hours of real-time reactor behavior into minutes. What are the tradeoffs of using time warp for training? Are there aspects of reactor operation that are lost when time is compressed?

> *Your answer:*
>
>

---

*Previous: [Lesson Plan Index](README.md) | Next: [Experiment 2: Xenon Transient -- Student Lab Sheet](student-02-xenon-transient.md)*
