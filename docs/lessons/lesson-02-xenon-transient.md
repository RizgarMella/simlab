# Experiment 2: Xenon Transient and Power Recovery -- Instructor Lesson Plan

## Experiment Summary

| Field | Detail |
|---|---|
| **Duration** | 60-75 minutes |
| **Difficulty** | Intermediate |
| **Simulator Command** | `python -m simlab --scenario 2` |
| **Prerequisites** | Experiment 1 completed (students should already understand criticality, rod control, and temperature feedback) |

## Learning Objectives

By the end of this experiment, students will be able to:

1. **Describe the Xe-135/I-135 fission product chain** and the two production paths for xenon (direct fission yield and iodine-135 decay).
2. **Explain why xenon concentration increases after a power reduction** (iodine inventory continues decaying into xenon while reduced neutron flux burns less xenon).
3. **Predict the qualitative shape of a xenon transient** (buildup to a peak, then decay to a new equilibrium at the lower power level).
4. **Demonstrate rod compensation technique**: withdrawing rods to counter xenon buildup, then re-inserting rods as xenon decays past the peak.
5. **Identify the failure modes** of over-compensation (power spike above 110%) and under-compensation (power collapse below 5%).
6. **Explain the role of the xenon speed factor** (120x in this scenario) in compressing real-world timescales for interactive training.

## Theory Background

This section provides the instructor-level physics background. Full derivations are in the [Theory Manual: Xenon-Iodine Chapter](../theory/06-xenon-iodine.md).

### The Iodine-Xenon Decay Chain

Xenon-135 is the most potent neutron absorber among all fission products, with a thermal absorption cross section of approximately 2.65 million barns. It is produced through a two-step chain:

**Iodine-135:**
- Half-life: 6.57 hours
- Decay constant: lambda_I = ln(2) / (6.57 hr) = 2.93e-5 /s
- Cumulative fission yield: gamma_I = 0.0639

**Xenon-135:**
- Half-life: 9.14 hours
- Decay constant: lambda_Xe = ln(2) / (9.14 hr) = 2.11e-5 /s
- Direct fission yield: gamma_Xe = 0.0023 (small -- iodine decay is the dominant production path)

The ratio of direct-to-indirect xenon production is gamma_Xe / gamma_I = 0.0023 / 0.0639 = 0.036, meaning about 96% of xenon-135 comes from iodine-135 decay rather than directly from fission.

### Equilibrium Xenon

At steady-state power, xenon production (from fission and iodine decay) equals xenon removal (radioactive decay plus neutron absorption). The simulator uses normalized units where both I-135 and Xe-135 equal 1.0 at full-power equilibrium.

- Equilibrium xenon worth at 100% power: **-2500 pcm** (xe_worth_coefficient = 0.025 dk/k)
- For context: beta_total (total delayed neutron fraction) is only ~650 pcm -- xenon worth exceeds the delayed neutron margin by nearly a factor of 4

### The Xenon Transient Mechanism

At equilibrium, production = removal. After a power reduction:

1. **Immediate effect:** Neutron flux drops, so neutron burnup of xenon drops immediately. Direct fission production of xenon also drops.
2. **Delayed effect:** The large inventory of I-135 that accumulated during high-power operation continues decaying into Xe-135 at nearly the same rate (I-135 half-life is 6.57 hours -- the inventory barely changes in the first minutes).
3. **Net result:** Xenon production (dominated by I-135 decay) exceeds xenon removal (reduced by lower neutron flux). Xenon concentration rises above equilibrium.
4. **Peak:** Xenon peaks when the iodine inventory has decayed enough that its production contribution drops below xenon's own removal rate at the new power level.
5. **Recovery:** After the peak, xenon decays toward the new lower-power equilibrium.

### Xenon Speed in This Scenario

This scenario uses a xenon speed factor of **120x**, which compresses all xenon/iodine rate constants by the same factor. This is mathematically equivalent to a change of time variable (tau = 120 * t) and preserves equilibrium concentrations exactly.

- Real-world xenon peak: approximately 11 hours after a power change
- At 120x speed: peak arrives in approximately 5-6 minutes of sim-time
- The proof that equilibrium is speed-independent is in the [Theory Manual, Section 6.5](../theory/06-xenon-iodine.md).

## Expected Results

The instructor should observe the following sequence during a well-executed experiment:

### Initial State (100% Power Equilibrium)

| Parameter | Expected Value |
|---|---|
| Power | 100% |
| Xenon Worth | ~-2500 pcm (equilibrium) |
| T_fuel | ~700 C |
| T_hot | ~320 C |
| T_cold | ~280 C |
| Throttle | 100% (fully open) |
| Rod Group 1 | Withdrawn (high position) |
| Rod Group 2 | Withdrawn (high position) |

### Power Reduction Phase

After inserting rods and reducing throttle, power drops toward 50%. Students should:
- Reduce throttle to approximately 50% (press F ten times)
- Insert Rod Group 2 (press D) in small increments to begin reducing power
- Engage 10x time warp (press T) for the xenon evolution

### Xenon Buildup Phase (First Few Sim-Minutes at 120x Speed)

- Xenon worth grows progressively more negative: -3000, -3500 pcm and beyond
- Power tends to drop further than intended as the extra xenon adds negative reactivity
- Students must withdraw Rod Group 2 (press E) to compensate for the building xenon
- Small adjustments (2-3 steps at a time) work best

### Xenon Peak

- Xenon worth reaches its maximum negative value, typically -3500 to -4500 pcm depending on how rapidly the initial power reduction was executed
- A rapid power drop produces a sharper transient with a higher peak
- This is the inflection point -- the most critical moment for operator awareness

### Post-Peak Recovery

- Xenon worth begins returning toward the new equilibrium (~-1800 to -2000 pcm at 50% power)
- Power tends to rise as xenon poison decreases (less negative reactivity)
- Students must re-insert Rod Group 2 (press D) to prevent power from climbing above 55%
- **The transition from "compensating for xenon buildup" to "compensating for xenon decay" is where most students fail**

### Stability

- The stability timer requires **60 continuous sim-seconds** at 45-55% power
- This is twice the requirement of Experiment 1 (30 seconds) and is harder because xenon is still evolving
- `MISSION COMPLETE` appears when the timer is satisfied

## Discussion Prompts

Use these questions to guide post-lab discussion:

1. **"After a power reduction, why does xenon build up even though less is being produced by fission? What dominates the production rate during a transient?"**
   *Key point: I-135 decay dominates -- the iodine inventory from high-power operation decays into xenon faster than the reduced neutron flux can burn it out.*

2. **"The scenario uses 120x xenon speed. In a real reactor, how long would this transient take? What operational constraints does this impose on power maneuvering?"**
   *Key point: The real transient peaks at ~11 hours and lasts 24-48 hours. This means power changes in a PWR must be planned far in advance and coordinated with the load dispatcher.*

3. **"Why is over-compensation (withdrawing too many rods) dangerous? What happens when xenon starts decaying with rods too far withdrawn?"**
   *Key point: When xenon decays, the negative reactivity decreases. If rods are already too far withdrawn, the combined effect is a power spike that can exceed safety limits.*

4. **"Could a reactor become 'stuck' at low power due to xenon buildup? What is a 'xenon precluded startup' and when might it occur?"**
   *Key point: After a trip from full power, xenon peaks so high that even fully withdrawing all rods may not provide enough positive reactivity to overcome the xenon poison. The reactor is stuck until xenon decays sufficiently -- this "dead time" can last many hours.*

5. **"How does the xenon transient affect load-following operations in commercial PWRs? Why do some utilities keep their reactors at constant 100% power?"**
   *Key point: Load-following requires managing xenon transients on every power change. Many utilities run baseload (constant 100%) to avoid this complexity, using other generation sources for load following.*

6. **"Compare the equilibrium xenon worth at 100% power (-2500 pcm) to Rod Group 2's total worth (1000 pcm). What does this tell you about the magnitude of xenon as an operational concern?"**
   *Key point: Xenon worth is 2.5x larger than the entire regulating rod group. This illustrates why xenon is the dominant operational reactivity effect in a PWR.*

## Common Student Difficulties

### 1. Reducing Power Too Quickly

**Problem:** A large rod insertion or rapid throttle reduction causes a sharp initial power drop, which produces a steeper xenon transient with a higher peak.

**Resolution:** Coach students to make incremental adjustments. Insert rods 2-3 steps at a time and allow power to settle before inserting more.

### 2. Not Recognizing the Transition from Buildup to Decay

**Problem:** This is the biggest failure point. Students continue compensating for xenon buildup (withdrawing rods) even after the xenon peak has passed and xenon is decaying. The result is a power spike when the decreasing xenon poison combines with the excess positive rod reactivity.

**Resolution:** Direct students to watch the XENON WORTH display closely. When the value stops becoming more negative and begins moving back toward zero, the peak has passed and the compensation strategy must reverse.

### 3. Over-Compensating During Buildup

**Problem:** Students withdraw too many rod steps to fight the xenon buildup. When xenon peaks and begins decaying, the excess withdrawn rods cause a rapid power increase, often exceeding the 110% failure threshold.

**Resolution:** Emphasize that the goal during buildup is to maintain power near 50%, not to return xenon worth to its original value. Small, frequent adjustments are better than large corrections.

### 4. Using 100x Warp Too Aggressively

**Problem:** At 100x warp, the xenon dynamics (already accelerated 120x) evolve extremely fast, leaving students no time to react. Changes that span minutes at 10x happen in seconds at 100x.

**Resolution:** Recommend using 10x warp for the entire transient. Students can use 100x warp only after the transient has settled and they are waiting for the 60-second stability timer.

### 5. Not Adjusting Throttle During the Transient

**Problem:** Students focus entirely on rod position and forget that throttle also affects power balance. Temperature excursions during the transient can be managed with throttle adjustments.

**Resolution:** Remind students that both rods and throttle are available tools. If temperatures are rising during xenon decay (power increasing), closing the throttle slightly can help until rods are re-inserted.

## Assessment Rubric

| Criterion | Excellent | Satisfactory | Needs Improvement |
|---|---|---|---|
| **Pre-Lab** | All questions answered correctly with quantitative calculations | Most questions answered with minor errors | Incomplete or incorrect answers |
| **Procedure Execution** | Completed scenario on first attempt; smooth rod compensation throughout transient | Completed scenario within 2 attempts; some oscillation during transient | Required 3+ attempts or did not complete; significant control difficulties |
| **Data Quality** | All data tables complete with consistent time intervals; xenon peak clearly identified | Most data tables complete; some gaps in time-series data | Incomplete tables; xenon peak not identified |
| **Analysis** | Xenon transient plotted accurately; quantitative comparison of buildup vs. decay phases; insightful discussion of compensation strategy | Xenon trend described qualitatively; basic analysis of rod adjustments | Minimal analysis; did not connect observations to xenon physics |
| **Post-Lab** | Connects experiment to real-world PWR operations; discusses limitations and extensions | Provides reasonable answers to discussion prompts | Does not engage with broader implications |

## References

- [Theory Manual -- Chapter 6: Xenon-Iodine Dynamics](../theory/06-xenon-iodine.md)
- [User Manual -- Chapter 2: Keyboard Controls Reference](../user/02-controls.md)
- [User Manual -- Chapter 6: Scenario 2 -- Xenon Transient](../user/06-xenon-transient.md)

## Navigation

*Previous: [Experiment 1: Cold Startup to Full Power](lesson-01-startup-to-power.md) | Next: [Experiment 3: Emergency Shutdown and Decay Heat](lesson-03-emergency-shutdown.md)*

---

*SimLab Reactor Lab Experiments -- Experiment 2 Instructor Lesson Plan*
