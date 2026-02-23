# Scenario 1: Startup to Power

## Mission Briefing

| Field | Detail |
|---|---|
| **Launch** | `python -m simlab --scenario 1` |
| **Starting conditions** | Cold shutdown, all rods fully inserted (0/228), near-zero power, temperatures at cold standby (~280 C), throttle closed (0%), xenon speed 60x |
| **Objective** | Achieve 45-55% power and hold stable for 30 continuous sim-seconds |
| **Success criteria** | Power remains in the 45-55% band for 30 uninterrupted sim-seconds (timer resets if power leaves the band) |
| **Failure conditions** | None -- there is no fail state. Take as long as you need. |

## What You Will Learn

- **Subcritical multiplication**: how withdrawing rods increases the neutron population even before the reactor reaches criticality
- **Criticality**: the transition point where the chain reaction becomes self-sustaining
- **Power ascension**: controlling the rate of power increase through rod position and throttle
- **Reactor self-regulation**: how Doppler and moderator temperature feedback naturally limit power changes

## Step-by-Step Walkthrough

### 1. Observe Initial State

Note the starting conditions on the display:

- **POWER**: The SOURCE RANGE detector is active, showing a very low CPS (counts per second). The power gauge is near the bottom of the log scale.
- **CONTROL RODS**: Both groups read 0/228 (fully inserted).
- **TEMPERATURES**: T_fuel, T_hot, and T_cold are all near 280 C (cold standby).
- **THROTTLE**: Shows 0.0% (closed).

### 2. Open Steam Throttle

Press **R** repeatedly until THROTTLE shows approximately 50% (10 presses, each adds 5%). This opens the steam generator to provide a heat sink *before* you raise power. Without a heat sink, temperatures will rise uncontrolled when power increases.

### 3. Begin Rod Withdrawal

You have two options:

**Option A -- Manual Withdrawal:**

Hold **W** to raise Rod Group 1. Watch the CPS reading climb in the Source Range detector. As rods withdraw, subcritical multiplication increases the neutron population. Rods are rate-limited to 72 steps/min, so full withdrawal takes approximately 190 seconds at 1x warp.

**Option B -- Go-Critical Automation:**

Press **G** to start the automated startup sequence. The automation withdraws Rod Group 1 in adaptive bursts:

- Watch the event log for `AUTO: GO CRITICAL INITIATED`
- The automaton uses large bursts (15 steps) when far from criticality, medium bursts (5 steps) when getting closer, and single steps when very close
- It pauses for 3 sim-seconds between bursts to let the neutron population respond
- When criticality is achieved, the event log shows `AUTO: CRITICALITY ACHIEVED`

> **Note:** Pressing any rod key (W, S, E, D) or SPACE during automation will abort it (operator interlock). Press G again to restart.

### 4. Observe Criticality

When the reactor reaches criticality (approximately step 160-180 for Rod Group 1), several things happen:

- The detector transitions from Source Range through Intermediate Range to Power Range
- Power begins rising steadily on its own
- Total reactivity approaches zero (the chain reaction is self-sustaining)

If using manual control, stop withdrawing rods when power begins increasing noticeably on its own.

### 5. Use Time Warp

Press **T** once or twice to engage time warp (10x or 100x). At 1x real-time, reaching 50% power requires patience. At 10x, the ascension is much faster. The WARP indicator in the header shows the current multiplier.

### 6. Monitor Power Ascension

Watch the POWER gauge as power rises. As it increases:

- T_fuel and T_hot increase as heat production rises
- Reactivity feedback (Doppler and moderator temperature coefficients) provides self-regulation
- The power rise naturally slows as temperatures increase, adding negative feedback

### 7. Adjust Rods for Target Power

- If power is climbing past 55%, insert Rod Group 2 slightly by pressing **D**
- If power stalls below 45%, withdraw Rod Group 2 slightly by pressing **E**
- Rod Group 2 (regulating rods) provides fine control with smaller total worth than Group 1

### 8. Adjust Throttle

- If temperatures are climbing too high, open throttle further with **R**
- If temperatures are dropping too low, close throttle slightly with **F**
- The throttle balances heat production (from fission) with heat removal (through the steam generator)

### 9. Stabilize at 45-55%

The scenario status bar shows `STABLE: X/30 SEC` when power is within the target band. If power drifts outside 45-55%, the timer resets to zero. Make small, deliberate adjustments with Rod Group 2 and the throttle to keep power in band.

### 10. Mission Complete

When the stability timer reaches 30 continuous sim-seconds, `*** MISSION COMPLETE ***` appears in the event log. Congratulations -- you have successfully brought the reactor from cold shutdown to stable power operation.

## Tips

- **Use go-critical automation** for the tedious startup phase -- it handles the careful approach to criticality automatically
- **Use 10x warp** during the power ascension phase, then drop to 1x for fine control near the 45-55% target
- **Open throttle BEFORE raising power** -- the steam generator must be ready to remove heat before you produce it
- **Rod Group 2 is for fine-tuning** -- it has smaller total worth than Group 1, making it ideal for small power adjustments around the target
- **Small adjustments** are key to stability -- a single rod step or throttle press is often enough

## What to Expect

| Stage | Power | T_fuel | T_hot/T_cold | Detector |
|---|---|---|---|---|
| Cold shutdown | ~0% (1e-8) | ~280 C | ~280 C / ~280 C | Source Range, very low CPS |
| Approaching criticality | ~0% (rising CPS) | ~280 C | ~280 C / ~280 C | Source Range, CPS climbing |
| Just critical | ~0.001% | ~280 C | ~280 C / ~280 C | Transitioning to Intermediate Range |
| Power ascension | 1-40% | 300-600 C | 290-310 C / ~280 C | Power Range |
| Stable at 50% | 45-55% | ~500-600 C | ~305-315 C / ~280-285 C | Power Range |

## v2 Features During This Scenario

When running with v2 features enabled (the default), you will notice additional information on the display:

- **SYSTEMS panel** shows boron concentration (PPM), samarium worth, and pressurizer pressure/level in addition to the throttle, xenon, and decay heat displays from v1
- **ALARMS panel** is active and may trigger if power overshoots significantly or temperatures exceed warning thresholds
- **Boron concentration** is visible but does not need active management for this scenario -- the initial boron level is appropriate for cold startup
- **Pressurizer** pressure and level will change as temperatures rise during power ascension -- this is normal thermal expansion behavior and does not require manual intervention

These v2 systems are informational during the startup scenario. Focus on rod control and throttle management as described in the walkthrough above.

## Performance Scoring

After completing the scenario (success or failure), a performance score is displayed in the event log. The Startup to Power scenario evaluates three categories:

| Category | Weight | What Earns a High Score |
|----------|--------|------------------------|
| **TIME TO CRITICAL** | 30% | Reaching criticality quickly (best under 60s, using go-critical automation and time warp helps) |
| **POWER CONTROL** | 35% | Keeping maximum power within the 45-55% target band (avoiding overshoot past 55%) |
| **STABILITY** | 35% | Sustaining power within the target band for the full 30 seconds without interruption |

A total score of 80+ indicates proficient operation. The score report appears regardless of whether you succeed or fail, providing feedback for improvement.

## Key Controls Reference

See [Controls Reference](02-controls.md) for the complete keyboard controls listing.

| Key | Action |
|---|---|
| W / S | Rod Group 1 raise / lower |
| E / D | Rod Group 2 raise / lower |
| R / F | Throttle open / close (5% per press) |
| T | Cycle time warp (1x / 10x / 100x) |
| G | Start/abort go-critical automation |
| P | Start/abort power ascension to 50% |
| SPACE | SCRAM (emergency shutdown) |

---

*Previous: [Modes and Scenarios](04-modes.md) | Next: [Scenario 2: Xenon Transient](06-xenon-transient.md)*
