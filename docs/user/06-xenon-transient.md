# Scenario 2: Xenon Transient

## Mission Briefing

| Field | Detail |
|---|---|
| **Launch** | `python -m simlab --scenario 2` |
| **Starting conditions** | 100% power, equilibrium xenon and iodine, throttle fully open (100%), xenon speed 120x (compresses real-world ~48-hour transient into minutes of sim-time) |
| **Objective** | Reduce power to 45-55% and hold stable for 60 continuous sim-seconds |
| **Success criteria** | Power remains in the 45-55% band for 60 uninterrupted sim-seconds |
| **Failure conditions** | Power exceeds 110% OR power drops below 5% |

## What You Will Learn

- **Xenon poisoning dynamics**: how Xe-135 absorbs neutrons and adds negative reactivity
- **Iodine-xenon transient behavior**: why xenon builds up *after* a power reduction, not during it
- **Xenon worth changes**: how the balance between xenon production and removal shifts when power changes
- **Compensating with rods**: the skill of balancing rod position against a moving xenon worth

## Background: What is Xenon Poisoning?

Xenon-135 is a fission product that is one of the strongest known neutron absorbers. In a running reactor, it adds significant negative reactivity (approximately -2500 pcm at full-power equilibrium). This negative reactivity is called "xenon poisoning."

At steady-state power, xenon reaches an equilibrium where production equals removal. Xenon is produced two ways: directly from fission, and indirectly from the decay of its precursor, Iodine-135. Xenon is removed two ways: it decays radioactively, and it is burned up by absorbing neutrons (which depends on power level).

The challenge arises after a power reduction. When power drops, the direct fission production of xenon decreases and -- critically -- neutron burnup of xenon decreases (fewer neutrons available to destroy it). However, the large inventory of I-135 that accumulated during high-power operation continues decaying into Xe-135 at the same rate. The result: xenon concentration *increases above its equilibrium value*, adding even more negative reactivity on top of whatever rod insertion caused the initial power drop. This is the "xenon transient."

The xenon transient peaks several hours after a power reduction in a real reactor. In this scenario, the 120x xenon speed compresses this timescale so the peak arrives within minutes of sim-time. After the peak, xenon gradually decays away and its worth returns toward the new equilibrium value.

## Step-by-Step Walkthrough

### 1. Observe Initial State

Review the starting conditions on the display:

- **POWER**: 100% (Power Range active)
- **XENON WORTH**: Showing equilibrium value (approximately -2500 pcm)
- **CONTROL RODS**: Both rod groups positioned for 100% power balance
- **THROTTLE**: 100% (fully open)
- **TEMPERATURES**: Normal operating values (T_fuel ~700 C, T_hot ~320 C, T_cold ~280 C)

### 2. Reduce Throttle

Press **F** to close the throttle to approximately 50% (10 presses, each reduces by 5%). Reducing heat removal causes temperatures to rise, which adds negative feedback from Doppler and moderator temperature coefficients. This helps reduce power.

### 3. Insert Rods

Press **D** to insert Rod Group 2 (regulating rods). This adds negative reactivity directly. Watch power begin decreasing. Insert enough rod steps to start pulling power down toward 50%.

### 4. Use Time Warp Carefully

Press **T** for 10x warp. The xenon transient takes several sim-minutes to develop at 120x xenon speed. At higher time warp, changes happen faster and you may overshoot. Start at 10x -- you can increase later once you are comfortable with the dynamics.

### 5. Watch Xenon Build

After power drops from 100%, observe XENON WORTH becoming progressively more negative:

- Equilibrium at 100% power: approximately -2500 pcm
- As xenon builds: -3000 pcm, -3500 pcm, and beyond

This is the xenon transient adding negative reactivity *on top of* your rod insertion. The extra xenon is being produced from I-135 decay while the reduced neutron population burns less xenon.

### 6. Compensate with Rods

As xenon builds, power will drop further than you intended. Withdraw Rod Group 2 by pressing **E** to compensate for the extra xenon negative reactivity. This is the key challenge of the scenario: balancing your rod position against a continuously changing xenon worth.

### 7. Avoid Over-correction

Do not withdraw too many rods. When xenon eventually peaks and starts decaying, the decreasing negative reactivity means the reactor will have *less* poisoning than before. If your rods are too far withdrawn at that point, the combination of decreasing xenon poison and excess positive rod reactivity will cause power to spike -- potentially above 110%, which is a failure condition.

### 8. Ride Through the Peak

Xenon worth reaches its maximum negative value, then begins returning toward the new equilibrium. As it does:

- Power tends to rise because xenon poison is decreasing (less negative reactivity)
- Be ready to insert rods (**D**) or reduce throttle (**F**) if power climbs above 55%
- The transition from "compensating for xenon buildup" to "compensating for xenon decay" is the most challenging moment

### 9. Stabilize at 45-55%

Once xenon worth begins stabilizing at the new lower-power equilibrium, fine-tune rods and throttle to hold power within 45-55%. The status bar shows `STABLE: X/60 SEC` while power remains in band.

### 10. Mission Complete

When the stability timer reaches 60 continuous sim-seconds, `*** MISSION COMPLETE ***` appears in the event log.

## Tips

- **Start at 10x warp** -- the xenon transient evolves over minutes of sim-time and needs monitoring, not racing through
- **Make small rod adjustments** (2-3 steps at a time) -- large changes cause oscillations
- **Watch the XENON WORTH trend** -- it tells you whether xenon is still building or has started to decay
- **Anticipate the xenon peak** -- begin slowly withdrawing rods before the xenon peak so you are not caught off guard when it reverses
- **Be ready to re-insert rods** as xenon decays past its peak -- the decreasing poison means your previously compensating rod position now provides excess positive reactivity

## Common Failure Modes

**Power exceeds 110% (over-compensation):**
You withdrew too many rods to compensate for xenon buildup. When xenon started decaying, the excess positive reactivity from withdrawn rods drove power above the safety limit. Solution: make smaller compensating rod withdrawals, and be ready to re-insert as xenon peaks.

**Power drops below 5% (under-compensation):**
You did not withdraw rods to compensate for xenon buildup, or the combined negative reactivity from rods and xenon overwhelmed the reactor. Solution: actively withdraw rods as xenon builds to maintain power in the target band.

## v2 Features During This Scenario

When running with v2 features enabled (the default), you will notice additional information on the display:

- **Boron concentration** is visible in the SYSTEMS panel. Boron provides an additional reactivity management tool, but for this scenario the primary challenge is xenon compensation with rods. Advanced operators can experiment with using dilution (Z key) to help compensate for xenon buildup, though rod control alone is sufficient.
- **Pressurizer** pressure and level will shift as power changes affect average coolant temperature. This is normal and does not require manual intervention during this scenario.
- **ALARMS panel** may trigger warnings if power approaches the 110% failure threshold or if pressure deviates significantly. Pay attention to alarms as early indicators of an approaching failure condition. Press **K** to acknowledge alarms.
- **Samarium worth** is visible but changes slowly and does not significantly affect this scenario's timescale.

## Performance Scoring

After completing the scenario (success or failure), a performance score is displayed in the event log. The Xenon Transient scenario evaluates three categories:

| Category | Weight | What Earns a High Score |
|----------|--------|------------------------|
| **POWER EXCURSION** | 35% | Keeping minimum power above 40% during the transient (avoiding deep power dips) |
| **ROD MANIPULATION** | 30% | Using fewer rod position changes (smooth, deliberate adjustments rather than constant tweaking) |
| **STABILITY** | 35% | Sustaining power within the 45-55% target band for the full 60 seconds without interruption |

A total score of 80+ indicates proficient xenon transient management. The score report appears regardless of whether you succeed or fail, providing feedback for improvement.

---

*Previous: [Scenario 1: Startup to Power](05-startup-to-power.md) | Next: [Scenario 3: Emergency Shutdown](07-emergency-shutdown.md)*
