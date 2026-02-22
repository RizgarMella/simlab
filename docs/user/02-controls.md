# Chapter 2: Keyboard Controls Reference

This chapter documents every keyboard control in the SimLab reactor simulator. All controls use a left-hand ergonomic layout so you can operate the reactor with one hand while reading documentation or taking notes with the other.

Both uppercase and lowercase letter keys are accepted -- caps lock does not affect operation.

## Controls Summary

| Key | Action | Details |
|-----|--------|---------|
| **W** / **S** | Raise / Lower Rod Group 1 | Rate-limited to 72 steps/min. Larger reactivity worth -- used for startup and shutdown. |
| **E** / **D** | Raise / Lower Rod Group 2 | Rate-limited to 72 steps/min. Smaller reactivity worth -- used for fine power control. |
| **R** / **F** | Open / Close Steam Throttle | 5% steps (0-100%). Controls steam generator heat removal. |
| **T** | Cycle Time Warp | Cycles 1x -> 10x -> 100x -> 1x. Accelerates simulation time. |
| **G** | Go-Critical Automation | Toggle: starts automation if idle, aborts if active. |
| **SPACE** | SCRAM | Emergency rod insertion. Both groups drop immediately. No confirmation prompt. |
| **Q** | Quit | Exits the simulator immediately. |

## Control Rod Groups

The reactor has two independent control rod groups, each with **228 total steps** of travel from fully inserted (step 0) to fully withdrawn (step 228).

### Rod Group 1 (W/S Keys)

- **W** raises (withdraws) Rod Group 1 -- adds positive reactivity
- **S** lowers (inserts) Rod Group 1 -- adds negative reactivity
- Group 1 has the **larger reactivity worth** and is used for coarse control during startup and shutdown

### Rod Group 2 (E/D Keys)

- **E** raises (withdraws) Rod Group 2 -- adds positive reactivity
- **D** lowers (inserts) Rod Group 2 -- adds negative reactivity
- Group 2 has the **smaller reactivity worth** and is used for fine power adjustments during operation

### Rate Limiting

Rod movement is rate-limited to **72 steps per minute** (1.2 steps per second). This is a realistic constraint -- real reactor control rods have mechanical speed limits.

Holding a rod key down causes continuous stepping at the maximum rate. The rate limit is enforced by the physics engine regardless of how fast you press the key.

Rod position changes are logged in the event log only when the rod actually moves (the rate limiter may prevent movement on some keypresses).

### Rod Worth Profile

Each rod group follows an S-shaped (sine-squared) differential worth curve. Rods have the most reactivity effect in the middle of their travel and the least effect at the extremes (fully inserted or fully withdrawn). This means:

- Early in withdrawal, each step adds a small amount of reactivity
- In the middle of travel, each step adds the most reactivity
- Near full withdrawal, each step again adds less reactivity

The rod display shows position as a fraction of total steps (e.g., `150/228`).

## Steam Throttle

The steam throttle controls the **steam generator heat removal fraction** -- how much of the primary coolant's heat is transferred to the secondary (steam) side.

### Throttle Controls (R/F Keys)

- **R** opens the throttle by 5% (increases heat removal)
- **F** closes the throttle by 5% (decreases heat removal)
- Range: 0% (fully closed) to 100% (fully open)
- 20 keypresses from fully closed to fully open

### Throttle Behavior

- **Sandbox mode starts at 0%** (throttle closed). You must open it manually.
- At 0% throttle, no heat is removed. If the reactor is producing power, temperatures will rise continuously.
- At 100% throttle, maximum heat removal occurs. The reactor reaches thermal equilibrium where fission heat balances steam extraction.
- Adjusting the throttle changes the cold leg temperature, which feeds back through the moderator temperature coefficient to affect reactivity. Opening the throttle cools the moderator, adding positive reactivity. Closing it warms the moderator, adding negative reactivity.

Each throttle change is logged in the event log with the new percentage (e.g., "THROTTLE OPEN 50%").

## Time Warp

Press **T** to cycle through time acceleration factors:

- **1x** -- real-time simulation (default)
- **10x** -- ten times faster
- **100x** -- one hundred times faster
- Pressing T again returns to 1x

The current warp factor is displayed in the header as `WARP: 1X`, `WARP: 10X`, or `WARP: 100X`.

Each warp change is logged in the event log as "TIME WARP 10X" (or the appropriate factor).

**Caution at 100x:** At high warp, manual rod control is effectively 100 times faster -- a single held keypress may move multiple rod steps. Use lower warp factors for precise rod positioning.

See [Chapter 4: Operating Modes](04-modes.md) for detailed guidance on when to use each warp factor.

## Go-Critical Automation

The go-critical automation (G key) automates the startup procedure by withdrawing Rod Group 1 to achieve criticality. It uses the same rod controls you would use manually -- it does not bypass the physics.

### Starting and Stopping

- Press **G** to start the automation (when idle)
- Press **G** again to abort the automation (when active)
- Any manual rod key (**W**, **S**, **E**, **D**) aborts the automation (operator interlock)
- **SPACE** (SCRAM) also aborts the automation

When active, the header displays `[AUTO: GO CRITICAL]`.

### How It Works

The automation withdraws Rod Group 1 in adaptive bursts:

1. **Far from critical** (reactivity more negative than -1000 pcm): withdraws 15 steps per burst
2. **Getting closer** (reactivity between -1000 and -200 pcm): withdraws 5 steps per burst
3. **Very close** (reactivity within -200 pcm): withdraws 1 step at a time

Between each burst, the automation pauses for **3 sim-seconds** to monitor the neutron population response. This is the same "withdraw and wait" technique that real reactor operators use.

### Criticality Detection

The automation declares criticality achieved when both conditions are met:

- Total reactivity magnitude is less than 50 pcm (|rho| < 0.0005 dk/k)
- Neutron population exceeds the minimum threshold (n > 1e-6)

The event log shows "AUTO: CRITICALITY ACHIEVED" on success.

### Automation and Time Warp

The automation operates in simulation time, not wall-clock time. At higher warp factors, the automation runs proportionally faster. The 3 sim-second pause between bursts passes in 0.3 real seconds at 10x warp and 0.03 real seconds at 100x warp.

Rod stepping within the automation also scales with time warp, so the automation completes faster at higher warp settings.

## SCRAM (Emergency Shutdown)

Pressing **SPACE** initiates an emergency SCRAM -- immediate gravity-driven insertion of all control rods.

### SCRAM Behavior

- **Both rod groups** (Group 1 and Group 2) drop simultaneously
- Rod insertion takes approximately **2.5 simulated seconds** to complete (gravity-driven fall)
- The event log shows "*** SCRAM INITIATED ***"
- Rod gauges switch to **reverse-video red** with a "SCRAM" suffix
- There is **no confirmation prompt** -- SCRAM is immediate
- If go-critical automation is active, it is automatically aborted before the SCRAM executes

### After a SCRAM

There is no "undo" for a SCRAM. After the rods are fully inserted:

- Power drops rapidly due to the large negative reactivity insertion
- Delayed neutron precursors continue to produce neutrons briefly (prompt drop, then exponential decay)
- The reactor is deeply subcritical
- To restart, you must manually withdraw rods again using **W** and **E** keys
- Decay heat continues even after shutdown -- monitor temperatures

## Navigation

- **Previous:** [Chapter 1: Installation and Quick Start](01-installation.md)
- **Next:** [Chapter 3: Display Elements Reference](03-display.md)

---

*SimLab User Manual -- Chapter 2: Keyboard Controls Reference*
