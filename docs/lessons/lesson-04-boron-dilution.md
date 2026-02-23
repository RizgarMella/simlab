# Experiment 4: Boron Dilution and Reactivity Management -- Instructor Lesson Plan

## 1. Overview

Students will perform a controlled boron dilution to reduce primary coolant boron concentration while managing reactor power, pressurizer pressure, and alarm response. This experiment integrates multiple v2 systems (boron control, pressurizer, alarms) in a realistic scenario that mirrors actual PWR chemistry/reactivity management operations. It is the first experiment that requires v2-exclusive controls and would not work in v1 mode.

## 2. Experiment Summary

| Field | Detail |
|-------|--------|
| **Duration** | 30-45 minutes (including pre-lab review and post-lab discussion) |
| **Difficulty** | Intermediate -- requires familiarity with startup and power control |
| **Simulator command** | `python -m simlab` (sandbox mode, v2 features enabled) |
| **Prerequisites** | Experiment 1 (Startup to Power) completed |
| **Simulator Mode** | Sandbox (default v2, all features enabled) |
| **Starting Condition** | At power (~50%), use go-critical (G) then power ascension automation (P) |
| **Key Controls** | A (Borate), Z (Dilute), X (Stop Boration/Dilution), H (Heaters), J (Spray), K (Acknowledge Alarms) |

## 3. Learning Objectives

By the end of this experiment, students will be able to:

1. **Explain the role of soluble boron as a reactivity control mechanism in a PWR**, describing how boric acid dissolved in the primary coolant absorbs neutrons and reduces reactivity.
2. **Predict the reactivity effect of removing boron from the primary coolant**, using the boron worth coefficient to calculate the expected reactivity insertion from a given dilution.
3. **Perform a controlled boron dilution while maintaining reactor power within acceptable limits**, demonstrating competence with the boron control keys (A/Z/X) and understanding of the dilution transient.
4. **Observe and manage pressurizer pressure response during reactivity transients**, using heaters (H) and spray (J) to maintain pressure near the reference value of 2235 psi.
5. **Respond appropriately to alarm indications triggered by parameter excursions**, acknowledging alarms (K) and taking corrective action before escalation from WARNING to ALARM severity.
6. **Compare boron reactivity management with control rod reactivity management**, articulating the advantages and limitations of each method for different operational scenarios.

## 4. Theory Background

This section provides the instructor with the key physics concepts for this experiment. These are reference summaries -- not full derivations. Direct students to the Theory Manual chapters for the complete mathematical treatment.

### 4.1 Boron as a Reactivity Control Mechanism

Boron-10 is a strong neutron absorber (microscopic absorption cross-section ~3840 barns for thermal neutrons). In a PWR, boric acid (H3BO3) is dissolved in the primary coolant to provide a spatially uniform, slowly adjustable negative reactivity hold-down. Unlike control rods, which create localized flux distortions, dissolved boron affects the entire core uniformly.

**Boron reactivity worth:**

> rho_boron = boron_worth_coeff * boron_ppm

Where `boron_worth_coeff = -1.0e-4 dk/k per ppm` (equivalent to **-10 pcm/ppm**).

This means every 1 ppm of boron in the coolant holds down 10 pcm of reactivity. Removing boron (dilution) inserts positive reactivity; adding boron (boration) inserts negative reactivity.

See: [Theory Manual -- Chapter 3: Reactivity Feedback, Section 3.6](../theory/03-reactivity-feedback.md)

### 4.2 Dilution and Boration Rates

The simulator models asymmetric boron change rates as a deliberate safety feature:

| Operation | Rate | Key | Effect |
|-----------|------|-----|--------|
| **Boration** (adding boron) | 10 ppm/min | A | Inserts negative reactivity (safer direction) |
| **Dilution** (removing boron) | 5 ppm/min | Z | Inserts positive reactivity (requires caution) |
| **Stop** | Immediate | X | Halts boron change |

The dilution rate is intentionally half the boration rate. This safety asymmetry ensures that the operator can always add negative reactivity (shut down) faster than positive reactivity can be added. In real PWR operations, dilution rate is limited by the volume control tank capacity and procedural controls.

### 4.3 Pressurizer Response During Boron Dilution

When boron is diluted, positive reactivity is inserted, causing the following chain of effects:

1. **Positive reactivity** -> power increases
2. **Power increase** -> fuel and coolant temperatures rise
3. **Temperature rise** -> average coolant temperature (T_ave) increases
4. **T_ave increase** -> pressurizer pressure increases via thermal expansion

The pressure-temperature coupling coefficient is:

> K_p_T = 50 psi/degC

This means a 1 degC rise in T_ave produces a 50 psi rise in pressurizer pressure. The reference pressure is 2235 psi.

The pressurizer also has a self-regulating relaxation mechanism with time constant tau = 30 s, which models steam space compression without requiring full steam tables.

See: [Theory Manual -- Chapter 14: Pressurizer Model](../theory/14-pressurizer-model.md)

### 4.4 Alarm Setpoints

The alarm system monitors reactor parameters and triggers at defined setpoints with hysteresis deadbands to prevent chatter:

| Alarm | Parameter | Setpoint | Severity | Deadband |
|-------|-----------|----------|----------|----------|
| HIGH PRESS | Pressure | 2350 psi | WARNING (yellow) | 20 psi |
| HIGH-HIGH PRESS | Pressure | 2450 psi | ALARM (red) | 20 psi |
| LOW PRESS | Pressure | 2100 psi | WARNING (yellow) | 20 psi |
| HIGH POWER | Power | 107% | WARNING (yellow) | 2% |
| HIGH REACTIVITY | Total reactivity | +500 pcm | ALARM (red) | 50 pcm |

During a boron dilution, the most likely alarm is **HIGH PRESS** at 2350 psi, which triggers when pressure rises 115 psi above the 2235 psi reference. This corresponds to a T_ave increase of approximately 2.3 degC (115 psi / 50 psi/degC).

See: [Theory Manual -- Chapter 15: Alarm Annunciator System](../theory/15-alarm-annunciator.md)

### 4.5 Key Simulator Parameters

These values are sourced directly from the simulator's source code (`src/simlab/models/parameters.py`, `src/simlab/monitoring/alarms.py`) and should be used when verifying student calculations:

| Parameter | Value | Units | Source |
|-----------|-------|-------|--------|
| Boron worth coefficient | -1.0e-4 | dk/k per ppm | `parameters.py` |
| Boron worth (display) | -10 | pcm/ppm | derived |
| Boration rate | 10 | ppm/min | `parameters.py` |
| Dilution rate | 5 | ppm/min | `parameters.py` |
| Maximum boron | 2000 | ppm | `parameters.py` |
| Pressurizer reference pressure | 2235 | psi | `parameters.py` |
| Pressure-temperature coupling (K_p_T) | 50 | psi/degC | `parameters.py` |
| Heater rate | ~50 | psi/min | `parameters.py` |
| Spray rate | ~100 | psi/min | `parameters.py` |
| Pressure relaxation tau | 30 | s | `parameters.py` |
| HIGH PRESS alarm setpoint | 2350 | psi | `alarms.py` |
| HIGH-HIGH PRESS alarm setpoint | 2450 | psi | `alarms.py` |
| HIGH PRESS deadband | 20 | psi | `alarms.py` |

## 5. Expected Results

Use these benchmarks to guide students through the experiment and verify that the simulator is producing correct behavior.

### 5.1 Initial State (At ~50% Power)

| Parameter | Expected Value |
|-----------|---------------|
| Power | ~50% (from power ascension automation) |
| Boron (ppm) | ~80 ppm (equilibrium initialization, varies with rod positions) |
| Boron worth (pcm) | Displayed in SYSTEMS panel |
| Rod Group 1 | Near fully withdrawn (~200-228 steps) |
| Rod Group 2 | Partially inserted (varies) |
| Przr Pressure | ~2235 psi (near reference) |
| Przr Level | ~60% (near reference) |
| T_ave | ~305 degC (near nominal) |

### 5.2 During Dilution (~20 ppm Reduction)

When the student begins dilution (Z key), the following sequence is expected:

- **First minute:** Boron decreases by ~5 ppm (at 5 ppm/min). Reactivity increases by ~+50 pcm. Power begins rising slowly. Minimal pressure change initially.
- **Second minute:** Boron decreased by ~10 ppm total. Reactivity insertion ~+100 pcm. Power visibly rising. Temperature feedback partially compensates but power still increasing. Pressurizer pressure begins climbing.
- **Third minute:** Boron decreased by ~15 ppm total. Reactivity insertion ~+150 pcm. Power has risen noticeably (several percent above initial). Pressure may approach WARNING threshold.
- **Fourth minute:** Boron decreased by ~20 ppm total. Reactivity insertion ~+200 pcm. Without rod compensation, power would rise significantly. Pressure may exceed 2350 psi, triggering HIGH PRESS WARNING.

### 5.3 Numerical Benchmarks

These calculations should be verified against student observations:

- **Diluting 20 ppm** -> delta_rho = -1.0e-4 * (-20) = +2.0e-3 dk/k = **+200 pcm** positive reactivity insertion
- **Without compensation:** Power would rise significantly as +200 pcm exceeds the point where temperature feedback alone can stabilize (depends on operating point)
- **With rod compensation:** Student needs to insert ~200 pcm of rod worth to compensate. Using Rod Group 2 (1000 pcm total, sin^2 profile), this requires several steps of rod insertion depending on current position.
- **Pressure excursion:** If T_ave rises by 3 degC during the transient, pressure increases by ~150 psi (3 degC * 50 psi/degC), reaching ~2385 psi -- above the 2350 psi WARNING threshold.

### 5.4 Expected Final State

After the student stops dilution, compensates with rods, and stabilizes:

| Parameter | Expected Value |
|-----------|---------------|
| Power | ~50% (returned to target) |
| Boron | ~60 ppm (20 ppm lower than initial) |
| Rod Group 2 | More inserted than initial (compensating for dilution reactivity) |
| Przr Pressure | ~2235 psi (returned to reference after spray correction) |
| Alarms | All cleared or acknowledged |

### 5.5 Timing

- **Time to establish initial conditions (go-critical + power ascension):** 3-5 minutes wall-clock at 10x warp
- **Dilution transient (20 ppm at 5 ppm/min):** ~4 minutes sim-time
- **Stabilization after stopping dilution:** 1-2 minutes sim-time
- **Total experiment time:** 30-45 minutes including setup, transient, stabilization, and data recording

## 6. Discussion Prompts

Use these open-ended questions for post-lab discussion. Each prompt is designed to probe deeper understanding beyond the procedural steps.

1. **"Why is the dilution rate (5 ppm/min) slower than the boration rate (10 ppm/min)? What safety principle does this reflect?"**
   *Target answer: Dilution adds positive reactivity (potentially dangerous), while boration adds negative reactivity (safe direction). The asymmetry ensures the operator can always shut down faster than they can add reactivity. This is a defense-in-depth principle: the system is biased toward safety.*

2. **"What would happen if the operator diluted boron without compensating with control rods? How would the reactor respond?"**
   *Target answer: Power would rise as positive reactivity is inserted. Temperature feedback (Doppler at -3 pcm/degC and MTC at -20 pcm/degC) would partially compensate, but sustained dilution adds reactivity faster than feedback can offset. Eventually, power alarms would trigger, and if unchecked, the reactor could trip on high power.*

3. **"Compare controlling reactivity with boron vs. control rods: what are the advantages and disadvantages of each?"**
   *Target answer: Boron provides uniform, slow, large-magnitude reactivity control suitable for fuel depletion compensation and long-term reactivity management. Rods provide fast, localized reactivity control suitable for power maneuvering and emergency shutdown. Boron cannot be used for rapid transients (too slow); rods cannot compensate for months of fuel depletion (would run out of travel).*

4. **"Why does pressurizer pressure change during a boron dilution? Trace the chain of physical effects."**
   *Target answer: Boron dilution -> positive reactivity -> power increase -> fuel/coolant temperature increase -> T_ave rises -> water thermal expansion -> pressurizer level and pressure increase. The coupling is K_p_T = 50 psi/degC, so even a small temperature change causes a measurable pressure change.*

5. **"In a real PWR, operators dilute boron gradually over months as fuel depletes. Why can't they simply withdraw all rods to their maximum position instead?"**
   *Target answer: Control rod travel is finite (228 steps per group in the simulator, similar physical limits in real plants). Over an 18-month fuel cycle, thousands of pcm of reactivity must be compensated as fissile material is consumed. Rods cannot provide this magnitude of compensation. Boron concentration starts high (~1000-2000 ppm in a real plant) and is gradually diluted to near zero over the cycle.*

6. **"If you needed to shut down the reactor quickly, would you use boron or control rods? Why?"**
   *Target answer: Control rods (SCRAM). Rod insertion takes ~2.5 seconds for full insertion, providing immediate large negative reactivity. Boration at 10 ppm/min would take many minutes to insert equivalent reactivity. Rods are the "fast reactivity control"; boron is the "primary (slow) reactivity control."*

## 7. Common Student Difficulties

### 7.1 Forgetting to Stop Dilution (X Key)

**Symptom**: Boron continues decreasing indefinitely, power increases uncontrollably, multiple alarms trigger in rapid succession.

**Why it happens**: Students press Z to start dilution and then focus on watching parameters change, forgetting that dilution continues until explicitly stopped with X. Unlike rod movement (which requires holding the key), boron change is a toggle.

**How to address**: Emphasize the toggle behavior before starting: Z starts dilution, X stops it. Suggest students plan their target boron reduction in advance (e.g., "I will dilute 15 ppm, which at 5 ppm/min will take 3 minutes") and watch the boron readout.

### 7.2 Not Watching Pressurizer

**Symptom**: HIGH PRESS WARNING alarm triggers unexpectedly, escalating to HIGH-HIGH PRESS ALARM if not addressed.

**Why it happens**: Students focus on power and boron readings, neglecting the pressurizer panel. The temperature-pressure coupling (50 psi/degC) means even small temperature transients cause significant pressure changes.

**How to address**: Before starting the dilution, point out the pressurizer readings and explain the chain: dilution -> power -> temperature -> pressure. Have students designate the pressurizer pressure as a key parameter to monitor every 30 seconds during the transient.

### 7.3 Over-Compensating with Rods

**Symptom**: Student inserts too many rod steps to compensate for dilution reactivity, causing power to drop well below the target.

**Why it happens**: The student sees power rising and reacts by inserting rods aggressively. But the temperature feedback is also adding negative reactivity, so the combined effect of rods + feedback overshoots the compensation.

**How to address**: Emphasize small, incremental rod adjustments. Insert a few steps, wait 10-15 seconds for the system to respond, then adjust again. The reactor's self-regulating behavior (negative temperature feedback) will do much of the work.

### 7.4 Alarm Fatigue

**Symptom**: Multiple alarms triggering simultaneously during a poorly-managed dilution, student becomes overwhelmed and stops taking corrective action.

**Why it happens**: A rapid, uncontrolled dilution can trigger HIGH POWER, HIGH PRESS, and HIGH REACTIVITY alarms in quick succession. Students unfamiliar with alarm management may freeze or panic.

**How to address**: Teach the prioritization: (1) Stop the dilution (X), (2) Acknowledge alarms (K), (3) Address the highest-severity alarm first, (4) Stabilize power with rods, (5) Manage pressure with spray (J). This mirrors real plant emergency operating procedures: stop the initiating event, then manage consequences.

### 7.5 Confusing Borate (A) and Dilute (Z)

**Symptom**: Student presses A (borate) intending to dilute, inserting negative reactivity instead of positive, causing power to drop.

**Why it happens**: The A/Z/X key assignments are not intuitive to all students. A = Add boron (negative reactivity), Z = Zero-out boron / dilute (positive reactivity).

**How to address**: Before starting, have students verbally confirm: "A adds boron (power goes down), Z removes boron (power goes up), X stops both." Check the event log message after pressing the key to confirm the correct operation was initiated.

## 8. Assessment Rubric

| Criterion | Excellent | Satisfactory | Needs Improvement |
|-----------|-----------|--------------|-------------------|
| **Power control** (20%) | Power stays within +/-5% of target throughout dilution with smooth recovery | Power excursion <15% with eventual recovery to target range | Power exceeds +15% of target or reactor trips |
| **Boron management** (25%) | Smooth dilution with timely stop at planned target; final boron within 5 ppm of intended value | Dilution completed but with unnecessary starts/stops or overshoot | Dilution not completed, or excessive/insufficient boron change |
| **Pressure management** (20%) | Pressure stays below WARNING threshold, or WARNING triggered but cleared within 60 seconds using spray | WARNING alarm triggers and is cleared, but takes >60 seconds | ALARM-level pressure excursion (>2450 psi) or pressure left uncontrolled |
| **Alarm response** (15%) | Alarms acknowledged promptly (K key within 15 seconds), corrective action taken immediately | Alarms acknowledged but corrective response is slow or incomplete | Alarms not acknowledged or corrective action not taken |
| **Conceptual understanding** (20%) | Can explain the complete boron-reactivity-temperature-pressure causal chain with numerical values | Can describe most of the causal chain but with gaps in quantitative reasoning | Cannot connect boron change to downstream effects on power and pressure |

## 9. References

- [Theory Manual -- Chapter 3: Reactivity Feedback, Section 3.6 (Boron Reactivity Control)](../theory/03-reactivity-feedback.md)
- [Theory Manual -- Chapter 12: Reactivity Balance](../theory/12-reactivity-balance.md)
- [Theory Manual -- Chapter 14: Pressurizer Model](../theory/14-pressurizer-model.md)
- [Theory Manual -- Chapter 15: Alarm Annunciator System](../theory/15-alarm-annunciator.md)
- [User Manual -- Chapter 2: Keyboard Controls Reference](../user/02-controls.md)
- Previous Experiment: [Experiment 3: Emergency Shutdown and Decay Heat](lesson-03-emergency-shutdown.md)

---

*Previous: [Experiment 3: Emergency Shutdown and Decay Heat](lesson-03-emergency-shutdown.md)*

*This is the final instructor lesson plan in the series.*

*SimLab v2.0 Lab Curriculum*
