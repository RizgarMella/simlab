# Chapter 9: Automation Reference

This chapter documents the automation features available in SimLab. The simulator provides three automation scripts for common reactor operations: go-critical, power ascension, and load follow. Automation handles rod movements and throttle adjustments automatically while maintaining all physics constraints.

## Overview

### Key Rules

- **Only one automation can be active at a time** (mutual exclusion). Starting a new automation while another is running will abort the active one first.
- **The operator can abort any automation at any time** by pressing the automation's toggle key again, pressing any manual rod key (W/S/E/D), or pressing SCRAM (SPACE).
- **Automation operates in simulation time**, not wall-clock time. Higher time warp settings make automation complete faster.
- **Automation uses the same physics** as manual control -- it does not bypass rod rate limits, reactivity constraints, or feedback mechanisms.

### Active Automation Display

When an automation is running, the header bar shows the active script name:

```
[AUTO: GO CRITICAL]
[AUTO: POWER ASCENSION]
[AUTO: LOAD FOLLOW]
```

## Go Critical (G Key)

The go-critical automation withdraws Rod Group 1 to achieve reactor criticality from cold shutdown.

### Controls

- Press **G** to start (when no automation is active)
- Press **G** again to abort (when go-critical is active)
- Any manual rod key (W/S/E/D) or SCRAM (SPACE) also aborts

### How It Works

The automation withdraws Rod Group 1 in adaptive bursts, pausing between each burst to monitor the neutron response:

1. **Far from critical** (reactivity more negative than -1000 pcm): Withdraws **15 steps** per burst
2. **Getting closer** (reactivity between -1000 and -200 pcm): Withdraws **5 steps** per burst
3. **Very close** (reactivity within -200 pcm): Withdraws **1 step** at a time

Between each burst, the automation pauses for **3 sim-seconds** to observe how the neutron population responds. This is the same "withdraw and wait" technique that real reactor operators use.

### Completion

Criticality is declared when:
- Total reactivity magnitude is less than 50 pcm (|rho| < 0.0005 dk/k)
- Neutron population exceeds the minimum threshold (n > 1e-6)

The event log shows `AUTO: CRITICALITY ACHIEVED` on success.

### Best Used From

Cold shutdown (the default starting condition in sandbox mode and Scenario 1).

## Power Ascension (P Key)

Power ascension automates ramping the reactor from its current power to a fixed target of **50%** power using rod groups and throttle control.

### Controls

- Press **P** to start (when no automation is active)
- Press **P** again to abort (when power ascension is active)
- Any manual rod key (W/S/E/D) or SCRAM (SPACE) also aborts

### How It Works

The automation uses a two-phase approach:

**Phase 1 -- RAMPING:**
Coarse control using Rod Group 1, Rod Group 2, and throttle to ramp power toward 50%. The automation coordinates rod withdrawal and throttle opening to manage the power ascent while keeping temperatures stable.

**Phase 2 -- STABILIZING:**
Once power approaches the target, the automation switches to fine control using Rod Group 2 only. Small rod adjustments hold power steady at 50%.

### Completion

The automation completes when power is stable at the target level.

### Best Used From

- Cold shutdown after achieving criticality (press G first, then P)
- Low power conditions where you want to reach 50% without manual intervention

## Load Follow (L Key)

Load follow automates adjusting reactor power to a fixed target of **75%** power using fine rod control only.

### Controls

- Press **L** to start (when no automation is active)
- Press **L** again to abort (when load follow is active)
- Any manual rod key (W/S/E/D) or SCRAM (SPACE) also aborts

### How It Works

Load follow uses **Rod Group 2 only** for fine control. This is appropriate because load follow operates from near-power conditions where only small adjustments are needed.

- Uses a **0.5% deadband** for target matching (power within 74.5-75.5% is considered on-target)
- Requires **15 seconds** of stability within the deadband before declaring completion
- Makes small, deliberate rod adjustments to avoid overshooting

### Completion

The automation completes when power has been stable within the 0.5% deadband for 15 continuous sim-seconds.

### Best Used From

- Near-power conditions (e.g., after power ascension to 50%)
- Any state where power is reasonably close to 75%

## Go Critical and AutomationManager

The existing go-critical automation (G key) now operates through the same AutomationManager as power ascension and load follow. This means the same mutual exclusion rules apply: starting go-critical will abort any active power ascension or load follow, and vice versa.

## Manual Interlock

Any manual rod movement (W/S/E/D) or SCRAM (SPACE) automatically aborts any active automation. This safety feature prevents conflicting control inputs between the operator and the automation system.

The interlock works as follows:
1. You press a manual rod key or SCRAM
2. The active automation (if any) is immediately aborted
3. Your manual command is then processed normally

The automation aborts silently -- the manual command takes priority. This ensures the operator always has immediate override authority.

## Tips

- **Use go-critical (G) first**, then power ascension (P) to reach 50%. This is the standard two-step automated startup sequence.
- **From 50%, use load follow (L) to reach 75%.** The three automations chain together for a complete cold-to-power startup.
- **Monitor SYSTEMS and ALARMS panels** during automated operations. The automation manages rods and throttle, but you should watch pressurizer pressure, boron levels, and alarm status.
- **Time warp (T) affects automation speed.** At 10x warp, go-critical completes much faster. At 100x, the entire startup sequence can finish in seconds of wall-clock time.
- **You can abort and take manual control at any time.** If the automation is not behaving as expected, press the automation's key again to abort, then manage the reactor manually.
- **Automation respects all physics constraints.** Rod rate limits, feedback mechanisms, and safety systems all operate normally during automated control.

## Navigation

- **Previous:** [Chapter 8: Troubleshooting](08-troubleshooting.md)

*This is the final chapter in the user manual.*

---

*SimLab v2.0 User Manual*
