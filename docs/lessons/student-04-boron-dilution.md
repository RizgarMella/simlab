# Experiment 4: Boron Dilution and Reactivity Management -- Student Lab Sheet

## Experiment Information

| Field | Detail |
|-------|--------|
| **Experiment** | 4: Boron Dilution and Reactivity Management |
| **Duration** | 30-45 minutes |
| **Prerequisite** | Experiment 1 (Startup to Power) completed |
| **Simulator command** | `python -m simlab` (sandbox mode, v2 features enabled) |
| **Simulator Mode** | Sandbox (v2 mode, all features enabled) |
| **Objective** | Perform a controlled boron dilution while managing reactor power, pressurizer pressure, and alarm response |
| **Controls reference** | [Keyboard Controls](../user/02-controls.md) |

## Pre-Lab Questions

Answer these questions **before** starting the simulator. You will need the answers to interpret your experimental observations.

**Q1.** What is the boron reactivity worth coefficient in the simulator? Express your answer in both dk/k per ppm and pcm/ppm. *(Hint: check the Theory Manual Section 3.6 or `src/simlab/models/parameters.py`)*

> *Your answer:*
>
>

**Q2.** If you dilute 15 ppm of boron from the primary coolant, how much positive reactivity (in pcm) will be inserted? Show your calculation.

> *Your answer:*
>
>

**Q3.** At what pressurizer pressure will a HIGH PRESSURE WARNING alarm trigger? At what pressure will it clear (accounting for the hysteresis deadband)? *(Hint: check the Theory Manual Chapter 15, Section 15.5 alarm setpoints table)*

> *Your answer:*
>
>

**Q4.** Why is the dilution rate (5 ppm/min) slower than the boration rate (10 ppm/min)? What safety principle does this reflect?

> *Your answer:*
>
>

## Procedure

Follow these steps carefully, recording data at each collection point.

### Step 1: Launch the Simulator

Open a terminal and run:

```
python -m simlab
```

This starts the simulator in sandbox mode with all v2 features enabled (boron, pressurizer, alarms). Verify the SYSTEMS panel shows boron and pressurizer readings.

### Step 2: Achieve Criticality

Press **G** to start the go-critical automation. Wait for the event log to display `AUTO: CRITICALITY ACHIEVED`. Press **T** once or twice to engage time warp (10x recommended) to speed up the startup.

### Step 3: Ramp to ~50% Power

Press **P** to start power ascension automation. Wait for the event log to display `[AUTO: POWER ASCENSION] complete` (or similar). The reactor should stabilize at approximately 50% power.

### Step 4: Record Initial Conditions

Before touching any boron controls, observe and record the initial state of the reactor in **Data Table 1**. Wait until power, temperature, and pressure have stabilized before recording.

### Step 5: Begin Boron Dilution

Press **Z** to begin boron dilution. Observe the event log message confirming dilution has started. **Note the simulator time** -- you will record parameters every 30 sim-seconds in Data Table 2.

### Step 6: Monitor the Dilution Transient

Every 30 seconds of simulator time, record reactor parameters in **Data Table 2**. Watch for:
- Boron PPM decreasing (displayed in SYSTEMS panel)
- Reactivity increasing (becoming more positive)
- Power beginning to rise
- Pressurizer pressure changing

### Step 7: Stop Dilution

When power has risen by approximately 5% above your initial value (e.g., from 50% to ~55%), press **X** to stop dilution. Record the time and boron PPM at the moment you stopped.

### Step 8: Manage Alarms

If any alarms triggered during the dilution, press **K** to acknowledge them. Record which alarms appeared in **Data Table 3**, including their severity (WARNING yellow / ALARM red).

### Step 9: Manage Pressurizer Pressure

If pressurizer pressure has risen significantly above 2235 psi, press **J** to toggle spray on. Spray reduces pressure at approximately 100 psi/min. Toggle spray off (press **J** again) when pressure returns near 2235 psi.

### Step 10: Compensate with Control Rods

Press **D** (lower Rod Group 2) a few steps at a time to insert negative reactivity and bring power back toward approximately 50%. Wait 10-15 seconds between adjustments for the reactor to respond. The rods compensate for the positive reactivity added by dilution.

### Step 11: Stabilize

Wait for steady state: power stable near 50%, pressurizer pressure near 2235 psi, no active alarms. Record final conditions in **Data Table 4**.

### Step 12: Save State (Optional)

Press **F5** to save the current simulator state for later analysis or continued experimentation.

## Data Tables

### Data Table 1: Initial Conditions

Record these values from the simulator display before starting the dilution.

| Parameter | Value |
|-----------|-------|
| Power (%) | |
| Boron (ppm) | |
| Boron Worth (pcm) | |
| Rod Group 1 Position (steps) | |
| Rod Group 2 Position (steps) | |
| Przr Pressure (psi) | |
| Przr Level (%) | |
| T_ave (degC) | |
| Sim Time | |

### Data Table 2: Dilution Transient (record every 30 sim-seconds)

| Sim Time | Boron (ppm) | Power (%) | Reactivity (pcm) | Przr Pressure (psi) | Notes |
|----------|-------------|-----------|-------------------|----------------------|-------|
| (start) | | | | | |
| +0:30 | | | | | |
| +1:00 | | | | | |
| +1:30 | | | | | |
| +2:00 | | | | | |
| +2:30 | | | | | |
| +3:00 | | | | | |
| (dilution stopped) | | | | | |

### Data Table 3: Alarm Log

Record any alarms that triggered during the experiment.

| Time | Alarm Name | Severity (WARNING/ALARM) | Action Taken |
|------|------------|--------------------------|--------------|
| | | | |
| | | | |
| | | | |

### Data Table 4: Final Conditions (after stabilization)

Record both initial values (from Table 1) and final values to calculate changes.

| Parameter | Initial (Table 1) | Final | Change |
|-----------|-------------------|-------|--------|
| Power (%) | | | |
| Boron (ppm) | | | |
| Boron Worth (pcm) | | | |
| Rod Group 2 Position (steps) | | | |
| Przr Pressure (psi) | | | |
| Przr Level (%) | | | |

## Analysis Questions

Answer these questions using the data you recorded in the tables above.

**A1.** Calculate the total reactivity change from the boron dilution. Use: delta_rho = boron_worth_coeff * delta_boron_ppm (where boron_worth_coeff = -1.0e-4 dk/k/ppm, or -10 pcm/ppm). Convert to pcm. Does this match the total reactivity change you observed during the transient?

> *Your answer:*
>
>

**A2.** How many steps of Rod Group 2 insertion did you need to compensate for the dilution? Estimate the rod worth inserted (using the sin^2 profile if you know the positions) and compare this to your calculated boron reactivity change from A1. Why might they differ slightly?

> *Your answer:*
>
>

**A3.** Plot (sketch) boron PPM vs. simulator time from Data Table 2. Is the slope constant? Why or why not? *(Consider: the dilution rate is fixed at 5 ppm/min, but did you stop and restart?)*

> *Your answer:*
>
>

**A4.** Plot (sketch) pressurizer pressure vs. simulator time from Data Table 2. Explain the shape in terms of the temperature-pressure coupling (K_p_T = 50 psi/degC). Why does pressure change lag behind the boron change?

> *Your answer:*
>
>

**A5.** If you had diluted twice as much boron (e.g., 40 ppm instead of 20 ppm), predict what would have happened to power and pressure. Would any additional alarm setpoints have been exceeded? Which ones?

> *Your answer:*
>
>

## Post-Lab Discussion Prompts

Reflect on the experiment and consider these broader questions.

**D1.** In a real PWR, operators dilute boron every day during normal operation. What is the reason for this gradual dilution over the fuel cycle? *(Consider: as fissile material is consumed, what happens to core reactivity? How does boron compensation address this?)*

> *Your answer:*
>
>

**D2.** Boron is called the "primary reactivity control" in a real PWR, while rods are the "fast reactivity control." Based on your experiment, why are these names appropriate? What does each do best?

> *Your answer:*
>
>

**D3.** What would happen if the dilution system malfunctioned and boron was removed faster than the design rate of 5 ppm/min? How would the alarm system help the operator detect and respond to this event?

> *Your answer:*
>
>

**D4.** Compare your experience managing reactivity with boron dilution (this experiment) to your experience with rod manipulation in Experiment 1. Which felt more challenging? Why? What additional skills does boron management require?

> *Your answer:*
>
>

---

*Previous: [Experiment 3: Emergency Shutdown and Decay Heat](student-03-emergency-shutdown.md)*

*This is the final student lab sheet in the series.*

*SimLab v2.0 Lab Curriculum*
