# Experiment 1: Cold Startup to Full Power -- Instructor Lesson Plan

## 1. Overview

This is the introductory experiment in the SimLab reactor lab series. Students bring a pressurized water reactor from cold shutdown to stable power operation, learning the fundamental concepts of subcritical multiplication, criticality, and power ascension with temperature feedback.

## 2. Experiment Summary

| Field | Detail |
|-------|--------|
| **Duration** | 45-60 minutes (including pre-lab review and post-lab discussion) |
| **Difficulty** | Introductory -- no prior reactor experience required |
| **Simulator command** | `python -m simlab --scenario 1` |
| **Prerequisites** | None -- this is the first experiment in the series |
| **Success criteria** | Achieve 45-55% power and hold stable for 30 continuous sim-seconds |
| **Failure conditions** | None -- there is no fail state in Scenario 1 |

## 3. Learning Objectives

By the end of this experiment, students will be able to:

1. **Explain how subcritical multiplication increases the neutron count as rods withdraw**, demonstrating understanding of the M = 1/(1 - k_eff) relationship and the 1/M criticality approach method.
2. **Identify the criticality transition and describe what makes the chain reaction self-sustaining**, distinguishing between the source-driven subcritical regime and the self-sustaining critical regime.
3. **Demonstrate power ascension using rod withdrawal and throttle control**, showing competence with the simulator's control interface and understanding of the operator's role.
4. **Explain how Doppler (FTC) and moderator (MTC) temperature feedback regulate power**, articulating the "natural thermostat" mechanism that makes PWRs inherently stable.
5. **Describe the function of shutdown (Group 1) vs. regulating (Group 2) control rods**, explaining why two groups with different worths are needed for both safety and operational flexibility.

## 4. Theory Background

This section provides the instructor with the key physics concepts for this experiment. These are reference summaries -- not full derivations. Direct students to the Theory Manual chapters for the complete mathematical treatment.

### 4.1 Subcritical Multiplication

When the reactor is subcritical (k_eff < 1), a neutron source produces a small, steady neutron population that is amplified by the subcritical core. The multiplication factor is:

> M = 1 / (1 - k_eff)

As control rods withdraw, k_eff increases toward 1.0, and M grows rapidly. The CPS reading on the Source Range detector directly reflects this multiplication. Students will observe the accelerating count rate increase during rod withdrawal -- this IS subcritical multiplication in action.

**Key values from the simulator:**
- Core excess reactivity (all rods in): -1000 pcm (-0.01 dk/k)
- At cold shutdown, M_physical = 1/|rho| = 1/0.01 = 100

See: [Theory Manual -- Chapter 4: Subcritical Multiplication](../theory/04-subcritical-multiplication.md)

### 4.2 Point Kinetics and Delayed Neutrons

The point kinetics equations govern neutron population dynamics. The critical concept for this experiment is the role of delayed neutrons in making the reactor controllable:

- **Total delayed neutron fraction**: beta_total = 0.0065 (6502 pcm in dk/k, or approximately 0.65%)
- **6 delayed neutron groups** (Keepin U-235 parameters): half-lives ranging from 0.23 s (Group 6) to 55.9 s (Group 1)
- **Prompt neutron generation time**: Lambda = 1e-4 s (100 microseconds)

Without delayed neutrons, the reactor period at 100 pcm reactivity would be ~0.1 s -- far too fast for human control. With delayed neutrons, the effective period is ~80 s, well within operator response time. Emphasize to students that delayed neutrons are the reason nuclear reactors can be controlled by human operators.

See: [Theory Manual -- Chapter 2: Point Kinetics](../theory/02-point-kinetics.md)

### 4.3 Reactivity Feedback

Two temperature feedback mechanisms create the PWR's "natural thermostat":

- **Fuel Temperature Coefficient (FTC / Doppler)**: alpha_fuel = -3 pcm/degC. As fuel temperature rises, Doppler broadening of U-238 resonances increases parasitic neutron absorption, reducing reactivity. This is a prompt feedback (acts on millisecond timescale).
- **Moderator Temperature Coefficient (MTC)**: alpha_mod = -20 pcm/degC. As coolant temperature rises, water density decreases, reducing moderation effectiveness in this undermoderated core. This feedback is slower (acts on coolant transit timescale).

Both coefficients are negative, meaning any power increase produces temperature increases that oppose further power rise. This is the fundamental self-regulating behavior of a PWR.

**Reference temperature**: T_ref = 290 degC for both fuel and coolant (the cold standby equilibrium).

See: [Theory Manual -- Chapter 3: Reactivity Feedback](../theory/03-reactivity-feedback.md)

### 4.4 Control Rod Worth

The simulator has two independent control rod groups:

| Parameter | Group 1 (Shutdown) | Group 2 (Regulating) |
|-----------|-------------------|---------------------|
| Total integral worth | 8000 pcm (0.08 dk/k) | 1000 pcm (0.01 dk/k) |
| Keys | W (raise) / S (lower) | E (raise) / D (lower) |
| Purpose | Coarse reactivity control, startup/shutdown | Fine power adjustment during operation |
| Rod steps | 228 total (0 = fully inserted) | 228 total (0 = fully inserted) |

Both groups follow a sin^2 differential worth profile (S-curve): rods have the most reactivity effect in the middle of their travel and the least at the extremes.

**Rod step rate**: 72 steps/min (1.2 steps/s), a realistic mechanical speed constraint.

### 4.5 Key Simulator Parameters

These values are sourced directly from the simulator's source code (`src/simlab/models/parameters.py`) and should be used when verifying student calculations:

| Parameter | Value | Units |
|-----------|-------|-------|
| Rated thermal power | 3400 MW | MW_thermal |
| Core excess reactivity | -1000 | pcm |
| Rod Group 1 total worth | 8000 | pcm |
| Rod Group 2 total worth | 1000 | pcm |
| Rod steps per group | 228 | steps |
| Rod step rate | 72 | steps/min |
| alpha_fuel (FTC) | -3 | pcm/degC |
| alpha_mod (MTC) | -20 | pcm/degC |
| T_ref (fuel and coolant) | 290 | degC |
| beta_total | 0.0065 | dk/k |
| Lambda (generation time) | 1e-4 | s |
| Scenario 1 target band | 45-55 | % power |
| Stability hold time | 30 | sim-seconds |
| Xenon speed multiplier | 60x | -- |

## 5. Expected Results

Use these benchmarks to guide students through the experiment and verify that the simulator is producing correct behavior.

### 5.1 Cold Shutdown (Initial State)

| Parameter | Expected Value |
|-----------|---------------|
| Power (n) | ~1e-8 fractional (near zero) |
| Detector | Source Range, very low CPS |
| T_fuel | ~280 degC |
| T_hot | ~280 degC |
| T_cold | ~280 degC |
| Rod Group 1 | 0/228 (fully inserted) |
| Rod Group 2 | 0/228 (fully inserted) |
| Throttle | 0% (closed) |
| Total reactivity | ~ -1000 pcm (core excess) |

### 5.2 Approaching Criticality (During Rod Withdrawal)

As Rod Group 1 is withdrawn, students should observe:
- CPS climbing on the Source Range detector, slowly at first, then accelerating
- Total reactivity becoming less negative (approaching zero from below)
- Detector range transitions: Source Range through Intermediate Range
- Temperatures remaining near 280 degC (subcritical power is negligible)

### 5.3 Just Critical (Criticality Transition)

- Criticality typically occurs at Rod Group 1 position ~160-180 steps (depending on exact feedback conditions)
- Intermediate Range detector active, transitioning to Power Range
- Power begins a self-sustaining rise (no longer source-driven)
- Total reactivity near zero

### 5.4 At 50% Power (Target State)

| Parameter | Expected Value |
|-----------|---------------|
| Power | 45-55% (target band) |
| T_fuel | ~500-600 degC |
| T_hot | ~305-315 degC |
| T_cold | ~280-285 degC |
| Detector | Power Range |
| Rod Group 1 | ~200-228/228 (near fully withdrawn) |
| Rod Group 2 | Varies (used for fine adjustment) |
| Throttle | ~50% |

### 5.5 Timing

- **Time to criticality via go-critical automation at 10x warp**: approximately 3-5 minutes of wall-clock time
- **Time from criticality to 50% power**: varies with rod manipulation, typically 2-5 minutes at 10x warp
- **Stability timer behavior**: the timer resets to zero if power exits the 45-55% band; the student must hold power continuously within the band for 30 sim-seconds

## 6. Discussion Prompts

Use these open-ended questions for post-lab discussion. Each prompt is designed to probe deeper understanding beyond the procedural steps.

1. **"What would happen if the reactor had no delayed neutrons -- only prompt neutrons? Why are delayed neutrons important for control?"**
   *Target answer: Without delayed neutrons, the reactor period would be on the order of milliseconds (Lambda/rho), making human control impossible. Delayed neutrons slow the effective response time to seconds-minutes, giving operators time to react.*

2. **"Why do we open the throttle before raising power? What would happen if we started power ascension with the throttle closed?"**
   *Target answer: The throttle controls heat removal via the steam generator. Without heat removal, fission power would heat the fuel and coolant with no way to reject heat, causing temperatures to rise continuously. The MTC feedback would eventually limit power, but temperatures would be unnecessarily high.*

3. **"The reactor naturally stabilizes when you stop withdrawing rods. What physics causes this self-regulation?"**
   *Target answer: Negative temperature feedback. As power rises, fuel and coolant temperatures increase. The negative FTC (-3 pcm/degC) and MTC (-20 pcm/degC) reduce reactivity, opposing further power increase. The reactor settles where feedback reactivity exactly cancels the inserted rod reactivity.*

4. **"Why does Rod Group 1 have a much larger total worth than Group 2? How does this relate to safety?"**
   *Target answer: Group 1 (8000 pcm) is the shutdown group -- it must provide enough negative reactivity to bring the reactor subcritical from any operating condition. Group 2 (1000 pcm) is the regulating group -- its smaller worth provides finer control for power adjustments without the risk of large, abrupt reactivity changes.*

5. **"During the approach to criticality, why does the neutron count increase even before the reactor is critical? What is this phenomenon called?"**
   *Target answer: Subcritical multiplication. The external neutron source produces neutrons that are multiplied by the subcritical core. As k_eff approaches 1, the multiplication factor M = 1/(1-k_eff) increases, amplifying the count rate even though the chain reaction is not yet self-sustaining.*

6. **"If you had to shut down the reactor from 50% power, what steps would you take and in what order?"**
   *Target answer: SCRAM (press SPACE) to insert all rods immediately, dropping the reactor deeply subcritical. Then manage the cooldown: monitor decay heat, adjust throttle to control temperature decline rate. In a real plant, there would be extensive procedural checklists and cooldown rate limits.*

## 7. Common Student Difficulties

### 7.1 Forgetting to Open Throttle Before Power Ascension

**Symptom**: Student achieves criticality and begins raising power, but T_fuel and T_hot climb rapidly and power levels off below the target.

**Why it happens**: Without the steam generator removing heat (throttle at 0%), all fission energy stays in the primary loop. Temperatures rise quickly, and the strong negative MTC (-20 pcm/degC) acts as a brake on power.

**How to address**: Have the student open the throttle to ~50% before continuing. Discuss the heat balance: fission power (production) must be matched by steam generator heat removal (rejection). This is a good teaching moment for the concept of thermal equilibrium.

### 7.2 Over-Withdrawing Rods Past Criticality

**Symptom**: Student continues holding W after the reactor is clearly critical. Power rises faster than expected and may overshoot the target band.

**Why it happens**: The go-critical automation stops at criticality, but manual withdrawal does not. Students accustomed to the slow subcritical regime may not realize how quickly power can increase once critical.

**How to address**: Explain that Rod Group 1 is for coarse control. Once power is rising on its own, switch to Rod Group 2 (E/D keys) for fine adjustment. The smaller worth of Group 2 (1000 pcm vs. 8000 pcm) makes overshoots less likely.

### 7.3 Impatience with Approach to Criticality at 1x Warp

**Symptom**: Student gets frustrated waiting for the slow rod withdrawal and count rate increase at 1x real-time.

**Why it happens**: At 1x warp, the 72 steps/min rod rate means full withdrawal of Group 1 takes about 190 seconds. The subcritical approach feels slow because the count rate increase is gradual until very close to criticality.

**How to address**: Suggest using 10x time warp (press T) to accelerate the startup phase. Mention that in a real power plant, the startup process takes several hours, not minutes -- the simulator is already much faster than reality.

### 7.4 Not Understanding Why the Stability Timer Resets

**Symptom**: Student reaches 50% power but the stability timer keeps resetting, and they cannot complete the mission.

**Why it happens**: The success criterion requires power to stay continuously within the 45-55% band for 30 sim-seconds. Any excursion outside this band resets the timer to zero. Students making large rod or throttle adjustments create oscillations that keep triggering resets.

**How to address**: Emphasize small, deliberate adjustments. A single rod step or throttle press is often enough. If power is oscillating, stop adjusting and let the temperature feedback stabilize the reactor naturally. The self-regulating behavior will bring power back toward equilibrium if the student stops perturbing the system.

## 8. Assessment Rubric

| Criterion | Excellent | Satisfactory | Needs Improvement |
|-----------|-----------|--------------|-------------------|
| **Pre-lab questions** (20%) | All questions answered correctly with clear physical reasoning and correct numerical calculations | Most questions answered correctly; minor errors in reasoning or calculation | Significant errors or incomplete answers showing gaps in prerequisite understanding |
| **Data collection** (30%) | All 5 data tables complete with physically reasonable values at every checkpoint; units included | Most data tables complete; some missing entries or minor inconsistencies | Multiple incomplete tables or physically unreasonable recorded values |
| **Procedure execution** (20%) | Completed scenario successfully (MISSION COMPLETE) with efficient use of controls and time warp | Completed scenario with some difficulty; required multiple attempts at stabilization | Did not complete scenario or required extensive instructor assistance |
| **Analysis questions** (20%) | All analysis questions answered with quantitative reasoning tied to recorded data; calculations shown | Most questions answered; some reliance on qualitative rather than quantitative reasoning | Significant errors in analysis or failure to reference recorded data |
| **Post-lab discussion** (10%) | Thoughtful, physics-grounded responses demonstrating understanding beyond the procedure | Adequate responses showing basic comprehension | Superficial responses lacking physical reasoning |

## 9. References

- [Theory Manual -- Chapter 2: Point Kinetics](../theory/02-point-kinetics.md)
- [Theory Manual -- Chapter 3: Reactivity Feedback](../theory/03-reactivity-feedback.md)
- [Theory Manual -- Chapter 4: Subcritical Multiplication](../theory/04-subcritical-multiplication.md)
- [User Manual -- Chapter 2: Keyboard Controls Reference](../user/02-controls.md)
- [User Manual -- Chapter 5: Scenario 1 -- Startup to Power](../user/05-startup-to-power.md)

---

*Previous: [Lesson Plan Index](README.md) | Next: [Experiment 2: Xenon Transient -- Instructor Lesson Plan](lesson-02-xenon-transient.md)*
