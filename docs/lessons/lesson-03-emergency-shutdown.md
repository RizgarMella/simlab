# Experiment 3: Emergency Shutdown and Decay Heat -- Instructor Lesson Plan

## Experiment Summary

| Field | Detail |
|---|---|
| **Experiment** | 3 -- Emergency Shutdown and Decay Heat |
| **Duration** | 30-45 minutes (shortest experiment; most time is passive cooldown observation) |
| **Difficulty** | Introductory-Intermediate |
| **Simulator Command** | `python -m simlab --scenario 3` |
| **Prerequisites** | Experiment 1 (Reactor Startup) -- students should understand power operation and rod control |
| **Key Concepts** | SCRAM mechanics, prompt drop, delayed neutron decay, decay heat persistence, post-shutdown cooling |

## Learning Objectives

By the end of this experiment, students will be able to:

1. **Explain the purpose and mechanics of a reactor SCRAM** -- emergency rod insertion that terminates the fission chain reaction by inserting massive negative reactivity.
2. **Describe the two-phase power drop after SCRAM** -- the prompt drop (to approximately 25-30% in less than 1 second) followed by delayed neutron decay (exponential, longest group half-life approximately 56 seconds).
3. **Define decay heat and explain why the reactor continues producing heat after the fission chain reaction stops** -- radioactive fission products accumulated during operation continue to release energy through beta and gamma decay.
4. **Identify the three decay heat time constant groups and their contributions** -- fast (approximately 20 seconds), medium (approximately 43 minutes), and slow (approximately 10 hours), with total equilibrium decay heat at approximately 7% of rated power.
5. **Describe the role of the steam generator in post-shutdown heat removal** and explain why maintaining cooling is essential even hours after shutdown.

## Theory Background (Instructor Reference)

### SCRAM Mechanics

A SCRAM is an emergency reactor trip. Both rod groups drop simultaneously under gravity, inserting maximum negative reactivity:

- **Gravity-driven insertion**: Rod position follows a quadratic decay model:

  $$P(t) = P_{initial} \times \left(1 - \frac{t}{t_{scram}}\right)^2$$

- **SCRAM time**: $t_{scram} = 2.5$ seconds for full insertion (from `ReactorParams.scram_time`).
- **Rod positions**: Both groups drop from their operating positions to 0/228 (fully inserted).

### Total Rod Worth on SCRAM

Both rod groups insert simultaneously, providing massive negative reactivity:

| Rod Group | Total Worth (dk/k) | Total Worth (pcm) |
|---|---|---|
| Group 1 (Shutdown) | 0.08 | 8000 |
| Group 2 (Regulating) | 0.01 | 1000 |
| **Combined** | **0.09** | **9000** |

This combined worth of 9000 pcm far exceeds the delayed neutron fraction ($\beta \approx 650$ pcm), making the reactor deeply subcritical (approximately $-13.8$ dollars of reactivity).

### Prompt Drop

When large negative reactivity is inserted, the neutron population undergoes a "prompt drop" -- an almost instantaneous decrease governed by prompt neutron dynamics:

- **Theoretical prompt drop fraction**: $n_{prompt} / n_0 = \beta / (\beta + |\rho|) \approx 0.0065 / (0.0065 + 0.09) \approx 0.067$ (approximately 7%).
- **Practical observation**: Students will observe power dropping to approximately 25-30% within the first second, because delayed neutron precursors are still producing neutrons and the prompt drop and delayed decay occur on overlapping timescales.

### Delayed Neutron Decay

After the prompt drop, the remaining power decays exponentially as delayed neutron precursors die away:

- **Six precursor groups** with decay constants from $\lambda_1 = 0.0124$ /s (longest, $t_{1/2} \approx 56$ s) to $\lambda_6 = 3.01$ /s (shortest, $t_{1/2} \approx 0.23$ s).
- The longest-lived group dominates the tail of the decay curve.
- Power drops below 1% within approximately 60 seconds after SCRAM.

### Decay Heat Model

After the fission chain reaction stops, fission products continue to release energy through radioactive decay. The simulator uses a 3-group multi-exponential model derived from the ANS-5.1 standard:

| Group | Description | $\alpha_i$ | $\lambda_i$ (s$^{-1}$) | Time Constant ($1/\lambda$) | Half-Life |
|---|---|---|---|---|---|
| 1 | Short-lived | 0.0025 | 0.035 | approximately 29 s | approximately 20 s |
| 2 | Medium-lived | 0.023 | $3.85 \times 10^{-4}$ | approximately 43 min | approximately 30 min |
| 3 | Long-lived | 0.044 | $1.93 \times 10^{-5}$ | approximately 14.4 hr | approximately 10 hr |

**ODE model** for each group:

$$\frac{dD_i}{dt} = \alpha_i \cdot n - \lambda_i \cdot D_i$$

**Total decay heat fraction** (of rated power):

$$f_{decay} = \sum_{i=1}^{3} \lambda_i \cdot D_i$$

**Equilibrium decay heat** (after prolonged full-power operation):

$$f_{decay,eq} = \sum \alpha_i = 0.0025 + 0.023 + 0.044 = 0.0695 \approx 7\%$$

At full power ($P_{rated} = 3400$ MW$_t$), this is approximately 237 MW of thermal power immediately after shutdown.

### Key References

- [Decay Heat Model](../theory/07-decay-heat.md) -- full derivation of the 3-group model, equilibrium analysis, and post-shutdown timeline
- [Control Rod Worth Curves](../theory/08-control-rods.md) -- rod worth functions, SCRAM quadratic model, and S-curve derivation
- [Emergency Shutdown Walkthrough](../user/07-emergency-shutdown.md) -- user manual scenario guide with step-by-step instructions

## Expected Results

### Initial State (100% Power)

| Parameter | Expected Value |
|---|---|
| Power | 100% (Power Range) |
| T_fuel | approximately 700 C |
| T_hot | approximately 320 C |
| T_cold | approximately 280 C |
| T_ave | approximately 300 C |
| Rod Group 1 | Full-power operating position |
| Rod Group 2 | Full-power operating position |
| Throttle | 100% (fully open) |
| Decay Heat | approximately 7% (equilibrium) |

### SCRAM Event (First 2.5 Seconds)

- Event log displays `*** SCRAM INITIATED ***`
- Both rod group gauges turn red with reverse-video and display "SCRAM" suffix
- Rod positions drop from operating positions to 0/228 within approximately 2.5 sim-seconds
- Power prompt-drops to approximately 25-30%

### Power Decay (2.5 s -- 60 s After SCRAM)

| Time After SCRAM | Expected Power | Notes |
|---|---|---|
| 1 s | approximately 25-30% | Prompt drop in progress |
| 5 s | approximately 10-15% | Delayed groups decaying |
| 10 s | approximately 5-8% | Shorter-lived groups depleting |
| 30 s | approximately 1-2% | Approaching delayed neutron tail |
| 60 s | < 1% | Reactor deeply subcritical |

### Decay Heat and Cooldown

- Decay heat starts at approximately 7% of rated power immediately after shutdown
- Drops to approximately 5% within a few minutes (fast group decays away)
- Then slow decline dominated by medium and long-lived groups
- T_fuel drops relatively quickly (small thermal mass of fuel, no fission heating)
- T_ave drops slowly -- dominated by coolant thermal mass and ongoing decay heat
- Time to T_ave < 200 C: several hundred sim-seconds with throttle at 100% (use 100x warp)

### Mission Complete Conditions

The scenario succeeds when all three conditions are simultaneously met:

1. T_ave < 200 C (average coolant temperature below cold shutdown threshold)
2. Reactor is scrammed (rods fully inserted)
3. Neutron population $n < 0.01$ (power below 1%)

## Discussion Prompts

Use these questions to guide class discussion after students complete the experiment. They progress from direct observation to deeper conceptual understanding and real-world application.

1. **"After the fission chain reaction stops, why does the reactor still produce significant heat? What is the source of this energy?"**
   *Expected answer: Fission products accumulated during operation are radioactive. Their beta and gamma decay releases energy as heat. This decay heat is an inherent property of the fission product inventory and cannot be turned off by inserting control rods.*

2. **"The decay heat model uses three time constant groups. If you could only protect against one, which group poses the greatest long-term safety risk and why?"**
   *Expected answer: The long-lived group (approximately 10-hour half-life, 63% of total contribution at equilibrium) poses the greatest long-term risk because it persists for hours after shutdown and dominates the heat load that cooling systems must handle over extended periods.*

3. **"In the Fukushima Daiichi accident (2011), the reactors successfully scrammed but lost cooling water. Using what you learned about decay heat, explain why loss of cooling after shutdown is a critical safety concern."**
   *Expected answer: Even though the fission chain reaction stopped within seconds, decay heat continued at several percent of rated power. Without cooling water to remove this heat, fuel temperatures rose until the fuel was damaged. The decay heat at Fukushima persisted for days, requiring continuous cooling that the damaged plant could not provide.*

4. **"Why are the SCRAM rods designed to be gravity-driven rather than motor-driven? What advantage does this provide in an emergency?"**
   *Expected answer: Gravity-driven insertion is a passive safety feature -- it requires no electrical power, no motors, no operator action beyond releasing the drive mechanism. Even in a total station blackout (loss of all electrical power), gravity still works. This is an example of defense-in-depth and fail-safe design.*

5. **"Compare the prompt drop fraction with the total delayed neutron fraction beta. Why is beta the key parameter determining how far power drops immediately?"**
   *Expected answer: The prompt drop fraction is approximately $\beta / (\beta + |\rho|)$. Beta represents the fraction of neutrons that are "delayed" -- they come from precursor decay rather than directly from fission. After a large negative reactivity insertion, only the delayed neutrons (fraction beta of the total) sustain any remaining neutron population, so power drops to approximately this fraction.*

6. **"If the throttle were closed (0%) after SCRAM instead of fully open, what would happen to temperatures? Why is maintaining heat removal essential even after shutdown?"**
   *Expected answer: With the throttle closed, the steam generator would not remove heat. Decay heat would continue warming the primary coolant, and T_ave would remain elevated or even rise. Eventually, fuel temperature could increase if decay heat production exceeds the minimal natural convection losses. This demonstrates why cooling must be actively maintained after shutdown.*

## Common Student Difficulties

### 1. Not Understanding Why T_ave Stays Elevated

**Problem:** Students observe power dropping to near zero within a minute but see T_ave remaining at 250-300 C for a long time afterward. They expect temperature to drop as fast as power.

**Resolution:** Emphasize the distinction between fission power (which drops with the neutron population) and decay heat (which persists from fission product inventory). The coolant has large thermal mass and decay heat continues to add energy. Draw attention to the DECAY HEAT gauge, which shows a nonzero value long after power reaches zero.

### 2. Wanting to "Do Something" During Cooldown

**Problem:** Students feel like they should be actively controlling the reactor during the cooldown phase. They may try adjusting the throttle or other controls.

**Resolution:** The key lesson of this experiment is that after SCRAM, the operator's job is to maintain cooling (throttle open) and wait. There is no way to speed up fission product decay. This is the reality of post-shutdown reactor management -- patience and maintaining cooling systems are the only requirements.

### 3. Confusion Between Power and Decay Heat

**Problem:** Students conflate the POWER gauge reading (fission rate, drops quickly) with total heat production (fission power plus decay heat, drops slowly). They may not understand why temperatures remain high when "power is zero."

**Resolution:** Explain that the POWER gauge measures the fission chain reaction intensity (neutron population). The DECAY HEAT gauge shows the additional heat from fission product decay. Total heat production is the sum of both. After SCRAM, fission power drops to near zero, but decay heat provides approximately 7% of rated power -- still a significant heat source.

### 4. Not Using Time Warp for Cooldown

**Problem:** At 1x simulation speed, the cooldown takes too long for a lab session. Students may not realize they can accelerate time.

**Resolution:** Remind students to press T twice to engage 100x time warp after recording the immediate post-SCRAM data. The cooldown is a passive process with no active control needed, making it ideal for time warp. All physics continue accurately at accelerated speed.

## Assessment Rubric

| Criterion | Proficient (3) | Developing (2) | Beginning (1) |
|---|---|---|---|
| **SCRAM Execution** | SCRAM initiated promptly, all data tables completed with accurate readings, mission complete achieved | SCRAM initiated within time limit, most data tables completed, mission complete achieved | SCRAM delayed or data tables incomplete |
| **Decay Heat Understanding** | Correctly explains decay heat origin (fission product decay), identifies all three time constant groups and their roles, connects to real-world safety implications | Explains decay heat concept but incomplete on time constants or safety connections | Cannot clearly distinguish between fission power and decay heat |
| **Cooldown Analysis** | Quantitative analysis of cooldown curve with correct identification of multi-exponential shape, accurate cooling rate calculations, meaningful comparison across data tables | Qualitative description of cooldown with some quantitative analysis | Minimal analysis beyond recording data |
| **Post-Lab Discussion** | Demonstrates understanding of why cooling is essential after shutdown, connects experiment to real reactor safety (Fukushima, ECCS), articulates passive safety concepts | Shows basic understanding of post-shutdown safety concerns | Cannot explain why a "shut down" reactor still requires cooling |

## Navigation

---

*Previous: [Experiment 2: Xenon Transient -- Instructor Lesson Plan](lesson-02-xenon-transient.md) | This is the final instructor lesson plan in the series*
