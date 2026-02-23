# Chapter 2: Keyboard Controls Reference

This chapter documents every keyboard control in the SimLab reactor simulator. The simulator provides **17 key bindings** covering rod control, throttle, boron chemistry, pressurizer management, alarm acknowledgment, automation scripts, state persistence, time warp, SCRAM, and quit. All controls use a left-hand ergonomic layout so you can operate the reactor with one hand while reading documentation or taking notes with the other.

Both uppercase and lowercase letter keys are accepted -- caps lock does not affect operation.

## Controls Summary

| Key | Action | Details |
|-----|--------|---------|
| **W** / **S** | Raise / Lower Rod Group 1 | Rate-limited to 72 steps/min. Larger reactivity worth -- used for startup and shutdown. |
| **E** / **D** | Raise / Lower Rod Group 2 | Rate-limited to 72 steps/min. Smaller reactivity worth -- used for fine power control. |
| **R** / **F** | Open / Close Steam Throttle | 5% steps (0-100%). Controls steam generator heat removal. |
| **A** | Borate (Add Boron) | Starts continuous boration at 10 ppm/min. Adds negative reactivity. |
| **Z** | Dilute (Remove Boron) | Starts continuous dilution at 5 ppm/min. Adds positive reactivity. |
| **X** | Stop Boron Change | Stops any active boration or dilution immediately. |
| **H** | Toggle Pressurizer Heaters | Turns electric heaters on/off. Raises system pressure. |
| **J** | Toggle Pressurizer Spray | Turns spray on/off. Lowers system pressure. |
| **K** | Acknowledge Alarms | Acknowledges all active alarms. Does not clear them. |
| **T** | Cycle Time Warp | Cycles 1x -> 10x -> 100x -> 1x. Accelerates simulation time. |
| **G** | Go-Critical Automation | Toggle: starts automation if idle, aborts if active. |
| **P** | Power Ascension (50%) | Toggle: starts power ascension to 50%, or aborts if active. |
| **L** | Load Follow (75%) | Toggle: starts load follow to 75%, or aborts if active. |
| **F5** | Save State | Saves complete reactor state to a timestamped JSON file. |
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

### Manual Interlock

Pressing any rod key (**W**, **S**, **E**, **D**) or **SPACE** (SCRAM) while any automation is active (go-critical, power ascension, or load follow) will automatically abort the active automation before processing your command. This is a safety feature that prevents conflicting control inputs between the operator and the automation system. The abort is silent -- the manual command takes priority.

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

## Boron Chemistry Control

Boron-10 is a strong neutron absorber used for long-term reactivity management in pressurized water reactors. The primary coolant contains dissolved boric acid, measured in parts per million (ppm). Increasing boron concentration adds negative reactivity; decreasing it adds positive reactivity.

Boron controls are only available when the boron feature is enabled (not available in v1 mode or with `--no-boron`). When disabled, pressing these keys has no effect.

### Borate (A Key)

- **A** starts continuous boration at **10 ppm/min**
- Boration adds boron to the coolant, inserting negative reactivity
- The event log shows `BORATE START` with the current boron PPM
- Boration continues until you press **X** to stop or **Z** to switch to dilution
- Each ppm of boron is worth approximately -10 pcm of reactivity

### Dilute (Z Key)

- **Z** starts continuous dilution at **5 ppm/min**
- Dilution removes boron from the coolant, inserting positive reactivity
- The event log shows `DILUTE START` with the current boron PPM
- Dilution rate is intentionally slower than boration for safety -- removing neutron absorber (adding positive reactivity) should be done cautiously
- Dilution continues until you press **X** to stop or **A** to switch to boration

### Stop Boron Change (X Key)

- **X** stops any active boration or dilution immediately
- The event log shows `BORON STOP` with the current boron PPM
- Always safe to press at any time -- if no boron change is in progress, pressing X has no effect

### Boron Usage Tips

- Boron is used for **long-term** reactivity management (compensating for fuel burnup, xenon changes over hours)
- Control rods are used for **short-term** reactivity management (power changes, transient compensation)
- At higher power, equilibrium boron concentration is lower (less poison needed because rod positions provide compensation)
- The SYSTEMS panel shows current boron PPM and boron reactivity worth in real time

## Pressurizer Controls

The pressurizer maintains reactor coolant system pressure using electric heaters and a spray system. Heaters raise pressure by warming the steam space; spray lowers pressure by condensing steam. Proper pressure management keeps the primary coolant in a single liquid phase.

Pressurizer controls are only available when the pressurizer feature is enabled (not available in v1 mode or with `--no-pressurizer`). When disabled, the event log shows "PRESSURIZER DISABLED".

### Toggle Heaters (H Key)

- **H** toggles pressurizer heaters on or off
- Heaters raise system pressure at approximately **0.83 psi/s** (50 psi/min)
- The event log shows `PRZR HEATERS ON` or `PRZR HEATERS OFF`
- The SYSTEMS panel shows heater status (`HTRS: ON` or `HTRS: OFF`) next to the pressure gauge
- Use heaters when pressure is dropping below the normal operating band

### Toggle Spray (J Key)

- **J** toggles pressurizer spray on or off
- Spray lowers system pressure at approximately **1.67 psi/s** (100 psi/min)
- Spray acts faster than heaters for safety -- reducing pressure quickly prevents overpressure
- The event log shows `PRZR SPRAY ON` or `PRZR SPRAY OFF`
- The SYSTEMS panel shows spray status (`SPRAY: ON` or `SPRAY: OFF`) next to the level gauge
- Use spray when pressure is rising above the normal operating band

### Pressurizer Usage Tips

- Normal operating pressure is approximately **2235 psi**
- Pressure responds to average coolant temperature changes -- power changes cause pressure transients
- The pressurizer has a natural relaxation to its reference pressure (time constant ~30 seconds)
- Heaters and spray provide manual override for faster pressure control
- Monitor the ALARMS panel for pressure high/low warnings

## Alarm Acknowledgment

The alarm system monitors reactor parameters and annunciates when values exceed safety thresholds. Alarms have two severity levels (WARNING and ALARM) and three states (ACTIVE, ACKNOWLEDGED, CLEAR).

Alarm acknowledgment is only available when the alarm feature is enabled (not available in v1 mode or with `--no-alarms`). When disabled, the event log shows "ALARMS DISABLED".

### Acknowledge Alarms (K Key)

- **K** acknowledges all currently active alarms
- Acknowledged alarms change from ACTIVE (!) to ACKNOWLEDGED (*) in the ALARMS panel
- Acknowledgment does **not** clear alarms -- the underlying condition must resolve naturally (e.g., pressure returning to normal range)
- The event log shows `ALARMS ACKNOWLEDGED (N)` where N is the count of alarms acknowledged
- If no alarms are active, the event log shows `NO ACTIVE ALARMS`
- Alarms clear automatically when the triggering condition resolves (with hysteresis deadband to prevent chatter)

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

## Automation Scripts

SimLab provides three automation scripts that handle rod movements and throttle adjustments automatically. Only one automation can be active at a time (mutual exclusion). Pressing any manual rod key (W/S/E/D) or SCRAM (SPACE) while automation is active will abort it immediately (manual interlock).

### Go-Critical Automation (G Key)

The go-critical automation automates the startup procedure by withdrawing Rod Group 1 to achieve criticality. It uses the same rod controls you would use manually -- it does not bypass the physics.

- Press **G** to start the automation (when idle)
- Press **G** again to abort the automation (when active)
- When active, the header displays `[AUTO: GO CRITICAL]`

The automation withdraws Rod Group 1 in adaptive bursts:

1. **Far from critical** (reactivity more negative than -1000 pcm): withdraws 15 steps per burst
2. **Getting closer** (reactivity between -1000 and -200 pcm): withdraws 5 steps per burst
3. **Very close** (reactivity within -200 pcm): withdraws 1 step at a time

Between each burst, the automation pauses for **3 sim-seconds** to monitor the neutron population response. This is the same "withdraw and wait" technique that real reactor operators use.

The automation declares criticality achieved when total reactivity magnitude is less than 50 pcm and the neutron population exceeds the minimum threshold. The event log shows "AUTO: CRITICALITY ACHIEVED" on success.

### Power Ascension (P Key)

Power ascension automates ramping the reactor from its current power to **50%** using rod groups and throttle.

- Press **P** to start power ascension (when idle)
- Press **P** again to abort (when active)
- When active, the header displays `[AUTO: POWER ASCENSION]`

The automation uses a two-phase approach:

1. **RAMPING phase**: Coarse control using Rod Group 1, Rod Group 2, and throttle to ramp power toward 50%
2. **STABILIZING phase**: Fine control using Rod Group 2 only to hold power steady at the target

Best used from cold shutdown or low power after go-critical (G).

### Load Follow (L Key)

Load follow automates adjusting reactor power to **75%** using fine rod control.

- Press **L** to start load follow (when idle)
- Press **L** again to abort (when active)
- When active, the header displays `[AUTO: LOAD FOLLOW]`

Load follow uses Rod Group 2 only for fine control, with a 0.5% deadband for target matching and a 15-second stability threshold for completion. Best used from near-power conditions (e.g., after power ascension to 50%).

### Automation and Time Warp

All automation scripts operate in simulation time, not wall-clock time. At higher warp factors, the automation runs proportionally faster. Rod stepping within the automation uses simulation time deltas, so automation completes faster at higher warp settings.

## Save State (F5 Key)

Pressing **F5** saves the complete reactor state to a timestamped JSON file in the current directory. The save includes all mutable state fields (ODE vector, rod positions, boron concentration, pressurizer state, configuration flags, simulation clock, and more).

- The event log shows `STATE SAVED:` followed by the file name
- Can be pressed at any time during operation
- Save files can be loaded later with the `--load FILE` command-line flag

See [Chapter 4: Operating Modes](04-modes.md) for details on the save/load workflow.

## SCRAM (Emergency Shutdown)

Pressing **SPACE** initiates an emergency SCRAM -- immediate gravity-driven insertion of all control rods.

### SCRAM Behavior

- **Both rod groups** (Group 1 and Group 2) drop simultaneously
- Rod insertion takes approximately **2.5 simulated seconds** to complete (gravity-driven fall)
- The event log shows "*** SCRAM INITIATED ***"
- Rod gauges switch to **reverse-video red** with a "SCRAM" suffix
- There is **no confirmation prompt** -- SCRAM is immediate
- If any automation is active (go-critical, power ascension, or load follow), it is automatically aborted before the SCRAM executes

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
