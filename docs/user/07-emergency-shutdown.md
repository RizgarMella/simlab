# Scenario 3: Emergency Shutdown

## Mission Briefing

| Field | Detail |
|---|---|
| **Launch** | `python -m simlab --scenario 3` |
| **Starting conditions** | 100% power, equilibrium xenon and iodine, throttle fully open (100%) |
| **Objective** | SCRAM the reactor and reduce T_ave below 200 C |
| **Success criteria** | T_ave < 200 C AND reactor scrammed AND power < 1% |
| **Failure conditions** | T_fuel > 1200 C (fuel safety limit) OR SCRAM not initiated within 300 sim-seconds |

## What You Will Learn

- **Emergency shutdown procedures**: how and when to initiate a SCRAM
- **SCRAM behavior**: what happens physically when all rods drop into the core
- **Decay heat persistence**: why the reactor still produces heat after the chain reaction stops
- **Post-shutdown cooldown dynamics**: how the steam generator removes residual heat over time

## Background: What is a SCRAM?

A SCRAM is an emergency reactor shutdown. When initiated, all control rods drop into the core simultaneously, inserting maximum negative reactivity and rapidly terminating the fission chain reaction. In this simulator, both Rod Group 1 and Rod Group 2 drop together.

The rods are modeled as gravity-driven: they fall with a quadratic position profile (fast initial drop, fully inserted in approximately 2.5 seconds). Once the rods reach full insertion, the rod position gauges show 0/228 with a red "SCRAM" indicator.

After the SCRAM, power drops rapidly. The "prompt drop" brings power to approximately 25-30% of its initial value almost instantly (within a fraction of a second). The remaining power then decays exponentially, governed by the delayed neutron precursor groups (longest half-life approximately 56 seconds). Within 30-60 sim-seconds, power drops below 1%.

However, even with the neutron population at near-zero, the reactor continues producing heat. This is *decay heat* -- residual energy released by the radioactive decay of fission products that accumulated during operation. Immediately after shutdown, decay heat is approximately 6-7% of rated power. It decreases over time but persists for hours (with multiple decay time constants: fast ~10 seconds, medium ~250 seconds, slow ~11,000 seconds).

The average coolant temperature (T_ave) remains elevated until the steam generator removes enough decay heat to bring it below the target of 200 C.

## Step-by-Step Walkthrough

### 1. Observe Initial State

Review the display:

- **POWER**: 100% (Power Range active)
- **TEMPERATURES**: T_fuel approximately 700 C, T_hot approximately 320 C, T_cold approximately 280 C
- **CONTROL RODS**: Both groups positioned for full-power operation
- **THROTTLE**: 100% (fully open)
- **STATUS**: `TARGET: T_AVE < 200 C`

### 2. Initiate SCRAM

Press **SPACE** immediately. There is no reason to delay -- the scenario has a 300 sim-second time limit for SCRAM initiation.

What happens:

- The event log shows `*** SCRAM INITIATED ***`
- Both rod group gauges turn red with reverse-video and display a "SCRAM" suffix
- Rod positions drop from their operating positions to 0/228 within approximately 2.5 sim-seconds

### 3. Observe Power Drop

Power drops rapidly after SCRAM:

- The prompt drop brings power to approximately 25-30% almost instantly
- Power then decays exponentially as delayed neutron precursors die away
- Within 30-60 sim-seconds, power falls below 1%
- The POWER gauge drops through the log scale toward the bottom

### 4. Observe Decay Heat

Even with power near zero, the DECAY HEAT gauge shows approximately 6-7%. This is residual heat from fission product decay. It cannot be turned off -- it is an inherent property of fission products that accumulated during operation.

- T_fuel begins dropping as fission heat production ceases
- T_ave remains elevated because decay heat continues warming the coolant

### 5. Manage Cooldown

Keep the throttle at 100% (fully open) to maximize heat removal through the steam generator. The SG transfers heat from the primary coolant loop to the secondary side, gradually pulling T_ave down.

> **Important:** Do not close the throttle. With the throttle open, the steam generator removes heat as fast as possible. Closing it would trap heat in the primary loop and slow the cooldown.

### 6. Use Time Warp

Press **T** to engage 10x or 100x time warp. The cooldown process takes significant sim-time as decay heat slowly decreases. At 100x warp, the process accelerates considerably and you can watch temperatures drop in real time.

### 7. Monitor T_ave

Watch T AVE (displayed as a numeric value in the temperature region). It decreases gradually as the steam generator removes decay heat. The rate of decrease depends on:

- Current decay heat level (decreasing over time)
- Throttle position (higher = faster heat removal)
- Temperature difference between primary and secondary sides

### 8. Mission Complete

When T_ave drops below 200 C with the reactor scrammed and power below 1%, `*** MISSION COMPLETE ***` appears in the event log. The reactor is now in a safe cold shutdown state.

## Tips

- **SCRAM immediately** -- there is no benefit to waiting, and the 300 sim-second time limit for SCRAM initiation is enforced
- **Keep throttle at 100%** for the fastest possible cooldown rate
- **Use 100x time warp** freely -- the cooldown is a waiting game with no active control needed after SCRAM
- **No rod control needed** after SCRAM -- the rods are fully inserted and the reactor is deeply subcritical

## Why T_ave Stays Elevated

After fission stops, the accumulated fission products in the fuel continue releasing energy through radioactive decay. This decay heat follows a sum of exponentials with multiple time constants:

| Component | Time Constant | Contribution |
|---|---|---|
| Fast group | ~10 seconds | Short-lived fission products, decays quickly |
| Medium group | ~250 seconds | Intermediate fission products |
| Slow group | ~11,000 seconds | Long-lived fission products, persists for hours |

Immediately after shutdown, total decay heat is approximately 7% of rated power. It drops to about 5% within a few minutes, then continues a slow decline. The steam generator must remove this heat to bring T_ave below the 200 C target.

## Common Failure Modes

**SCRAM not initiated within 300 sim-seconds:**
This failure occurs only if you do not press SPACE within the time limit. The scenario requires prompt action. Solution: press SPACE as your first action.

**T_fuel exceeds 1200 C:**
This is essentially impossible if you SCRAM promptly. It would require sustained high power with no heat removal for an extended period. If you initiate SCRAM at the start, fuel temperature will only decrease.

## v2 Features During This Scenario

When running with v2 features enabled (the default), you will notice additional information on the display:

- **Pressurizer** pressure will drop as the coolant cools down after SCRAM. This is expected behavior -- as average coolant temperature decreases, thermal contraction causes pressure to fall. You can observe pressure trending downward in the SYSTEMS panel, but no manual pressurizer control is needed for this scenario.
- **ALARMS panel** may trigger during the shutdown and cooldown process. Pressure-related alarms may activate as pressure deviates from normal operating range during cooldown. These are informational -- press **K** to acknowledge them if desired.
- **Boron concentration** remains stable during this scenario (no dilution or boration is needed after a SCRAM).
- **Samarium** worth will begin increasing slowly after shutdown as promethium-149 decays into samarium-149. This is a long-term effect visible in the SYSTEMS panel.

## Performance Scoring

After completing the scenario (success or failure), a performance score is displayed in the event log. The Emergency Shutdown scenario evaluates three categories:

| Category | Weight | What Earns a High Score |
|----------|--------|------------------------|
| **SCRAM RESPONSE** | 40% | Pressing SPACE immediately (best under 5 seconds from scenario start) |
| **COOLDOWN RATE** | 30% | Achieving T_ave < 200 C quickly (keep throttle at 100% for fastest cooldown) |
| **FUEL TEMP MARGIN** | 30% | Keeping maximum fuel temperature well below the 1200 C safety limit |

A total score of 80+ indicates proficient emergency response. The SCRAM RESPONSE category carries the highest weight -- prompt action is the most important factor. The score report appears regardless of whether you succeed or fail, providing feedback for improvement.

---

*Previous: [Scenario 2: Xenon Transient](06-xenon-transient.md) | Next: [Troubleshooting](08-troubleshooting.md)*
