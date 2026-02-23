# Chapter 15: Alarm System and Hysteresis

This chapter documents the alarm annunciator system used in the SimLab reactor simulator, with a focus on the hysteresis deadband mathematics that prevent alarm chatter. This is a control-theory topic, distinct from the reactor physics covered in earlier chapters. The alarm system is a **pure observer** -- it evaluates reactor state but never modifies it.

## 15.1 Overview: Alarm Systems in Nuclear Facilities

Real nuclear power plants have hundreds of alarm setpoints monitoring safety and performance parameters across all plant systems. These alarms alert operators to abnormal conditions, prioritize their attention during transients, and provide defense-in-depth by detecting deviations before they become safety-significant.

The SimLab simulator implements a simplified alarm system with **11 configurable setpoints** monitoring five key parameters:

- **Power** (% of rated)
- **Fuel temperature** (degC)
- **Pressurizer pressure** (psi)
- **Pressurizer level** (%)
- **Total reactivity** (pcm)

The alarm system follows a strict **pure observer** design: it takes an immutable `ReactorSnapshot` (a Python `NamedTuple`) and evaluates conditions against setpoints, but it never imports or references the simulation engine, and it never modifies any reactor state variable. This architectural constraint (requirement ALRM-03) is enforced at the API level -- the `NamedTuple` snapshot is immutable by construction, making it impossible for the alarm evaluation code to accidentally write back to the simulator.

## 15.2 Threshold Alarms with Hysteresis

### 15.2.1 The Chattering Problem

The simplest alarm implementation is a threshold comparison: if a parameter exceeds a setpoint, the alarm is ACTIVE; otherwise, it is CLEAR. This works well when a parameter is well above or well below the setpoint, but fails when the parameter oscillates near the setpoint boundary.

Consider a power measurement fluctuating between 106.8% and 107.2% around a 107% high-power alarm setpoint. With a simple threshold:

- Frame 1: Power = 107.1% -- ACTIVE
- Frame 2: Power = 106.9% -- CLEAR
- Frame 3: Power = 107.0% -- ACTIVE
- Frame 4: Power = 106.8% -- CLEAR

The alarm toggles every frame -- a phenomenon called **alarm chatter**. This is worse than useless: it floods the operator with meaningless state changes, masks genuine alarms, and erodes confidence in the alarm system. In a real nuclear plant, chronic alarm chatter is a recognized human factors problem that has contributed to operator errors during transients.

### 15.2.2 Hysteresis Deadband Model

The solution is to use **asymmetric trip and reset thresholds** -- the alarm trips at one value but does not reset until the parameter has moved past the setpoint by a deadband amount. This creates a hysteresis band where the alarm state is "sticky" and cannot change.

**High alarm** (trips when parameter rises above setpoint):

$$\boxed{\text{CLEAR} \to \text{ACTIVE when } x \geq S}$$

$$\boxed{\text{ACTIVE} \to \text{CLEAR when } x < S - D}$$

**Low alarm** (trips when parameter falls below setpoint):

$$\boxed{\text{CLEAR} \to \text{ACTIVE when } x \leq S}$$

$$\boxed{\text{ACTIVE} \to \text{CLEAR when } x > S + D}$$

where:

| Symbol | Description |
|--------|-------------|
| $x$ | Measured parameter value |
| $S$ | Setpoint (trip threshold) |
| $D$ | Deadband width |

The key asymmetry: the **trip** condition uses the setpoint $S$, but the **reset** condition requires the parameter to move beyond $S$ by the deadband $D$. This means the parameter must move a total distance of $D$ past the setpoint before the alarm clears.

**Hysteresis diagram for a high alarm** (e.g., high power at $S = 107\%$, $D = 2\%$):

```
High alarm example (S=107%, D=2%):

     ACTIVE ─────────┐         ┌─── ACTIVE
                      │         │
107% ────── trip ─────┤         ├── trip ──────
                      │         │
105% ────── reset ────┘         └── reset ─────
                      │         │
     CLEAR ───────────┘         └─── CLEAR

      rising value         falling value
```

When the parameter rises through 107%, the alarm trips to ACTIVE. It remains ACTIVE even as the parameter fluctuates between 105% and 107%. The alarm only clears when the parameter drops below 105% (the setpoint minus the deadband). This eliminates chatter for any oscillation with amplitude less than the deadband width.

### 15.2.3 Why This Works

The deadband creates a **dead zone** where the alarm state is locked and cannot change. Within this zone ($S - D < x < S$ for a high alarm), the alarm remains in whatever state it was already in:

- If the alarm was CLEAR (parameter was well below setpoint and is now rising), it stays CLEAR until $x \geq S$.
- If the alarm was ACTIVE (parameter had exceeded setpoint and is now falling), it stays ACTIVE until $x < S - D$.

The parameter must move **past** the setpoint by the full deadband amount before the alarm transitions. This is the defining property of a hysteresis system: the output (alarm state) depends not only on the current input (parameter value) but also on the **history** of the input (whether the parameter was previously above or below the setpoint).

The deadband width $D$ is a design parameter that balances two competing concerns:

- **Too narrow** ($D \to 0$): Approaches the simple threshold case; chattering returns for small oscillations.
- **Too wide** ($D$ large): The alarm takes too long to clear after a genuine excursion, desensitizing the operator to the alarm system. The operator sees "stale" alarms that no longer reflect the current plant condition.

## 15.3 Alarm Lifecycle

Each alarm point has a three-state lifecycle:

```
         x >= S (high)           Operator
         x <= S (low)          acknowledges
  CLEAR ───────────────> ACTIVE ───────────> ACKNOWLEDGED
    ^                                             │
    │                                             │
    └─────────────────────────────────────────────┘
           x < S - D (high)
           x > S + D (low)
```

| State | Meaning | Display |
|-------|---------|---------|
| **CLEAR** | Condition does not exist. Parameter is within normal range (or has returned past the deadband). | No alarm shown |
| **ACTIVE** | Condition exists and has not been acknowledged by the operator. Requires attention. | Flashing indicator |
| **ACKNOWLEDGED** | Operator has acknowledged the alarm (K key). Condition still present. | Steady indicator |

**State transitions:**

1. **CLEAR to ACTIVE:** The monitored parameter crosses the trip setpoint ($x \geq S$ for high alarms, $x \leq S$ for low alarms). The alarm activates and demands operator attention.

2. **ACTIVE to ACKNOWLEDGED:** The operator presses the acknowledge key (K). This tells the system "I am aware of this condition." The alarm remains visible but changes from flashing to steady display.

3. **ACKNOWLEDGED to CLEAR:** The monitored parameter returns past the deadband ($x < S - D$ for high alarms, $x > S + D$ for low alarms). The alarm clears automatically. The same hysteresis logic applies to the ACKNOWLEDGED-to-CLEAR transition as to the ACTIVE-to-CLEAR transition.

Note that an ACTIVE alarm can also clear directly (ACTIVE to CLEAR) if the condition resolves before the operator acknowledges it.

## 15.4 Alarm Severity Levels

Each alarm definition includes a severity classification that determines its visual priority:

| Severity | Color | Meaning |
|----------|-------|---------|
| **WARNING** | Yellow | Parameter is approaching operational limits. Operator attention needed to prevent escalation. |
| **ALARM** | Red | Parameter is at or beyond safety-significant limits. Immediate operator action required. |

The severity levels form a defense-in-depth escalation:

1. Parameter begins rising (or falling) during a transient.
2. **WARNING** trips first at the lower (or higher) setpoint -- operator is alerted early.
3. If the operator does not correct the condition, **ALARM** trips at the more extreme setpoint -- immediate action is now required.

This two-tier structure is visible in the default alarm setpoints: for example, "HIGH POWER" at 107% is a WARNING, while "HIGH-HIGH POWER" at 112% is an ALARM. The WARNING gives the operator a chance to intervene before the condition reaches ALARM level.

## 15.5 Simulator Alarm Setpoints

The following table lists all 11 default alarms as defined in `DEFAULT_ALARMS` in `monitoring/alarms.py`. All values are sourced directly from the source code.

| Parameter | Name | Setpoint | Deadband | Type | Severity |
|-----------|------|----------|----------|------|----------|
| Power | HIGH POWER | 107% | 2% | High | WARNING |
| Power | HIGH-HIGH POWER | 112% | 2% | High | ALARM |
| Fuel Temperature | HIGH T-FUEL | 700 degC | 20 degC | High | WARNING |
| Fuel Temperature | HIGH-HIGH T-FUEL | 900 degC | 20 degC | High | ALARM |
| Pressure | HIGH PRESS | 2350 psi | 20 psi | High | WARNING |
| Pressure | LOW PRESS | 2100 psi | 20 psi | Low | WARNING |
| Pressure | HIGH-HIGH PRESS | 2450 psi | 20 psi | High | ALARM |
| Pressure | LOW-LOW PRESS | 1950 psi | 20 psi | Low | ALARM |
| Level | HIGH LEVEL | 80% | 3% | High | WARNING |
| Level | LOW LEVEL | 30% | 3% | Low | WARNING |
| Reactivity | HIGH REACTIVITY | 500 pcm | 50 pcm | High | ALARM |

**Design notes on the setpoint selection:**

- **Power alarms:** 107% WARNING gives the operator a 5% margin before the 112% ALARM. The 2% deadband means the WARNING clears at 105% and the ALARM at 110%.

- **Pressure alarms:** The four pressure alarms (HIGH/LOW WARNING and ALARM) bracket the operating range around $P_{ref} = 2235$ psi. The WARNING band (2100--2350 psi) gives early notice; the ALARM band (1950--2450 psi) marks the boundary of safe operation. All pressure deadbands are 20 psi.

- **Fuel temperature alarms:** 700 degC WARNING provides margin before the 900 degC ALARM. For context, steady-state fuel temperature at full power is approximately 651 degC (Chapter 9), so the WARNING has about 50 degC of margin above normal operation.

- **Reactivity alarm:** A single high alarm at 500 pcm with 50 pcm deadband. This monitors for uncontrolled reactivity insertion, which is a nuclear safety concern.

## 15.6 Numerical Example

Walk through a pressure high alarm scenario to illustrate the hysteresis behavior:

**Initial state:** Reactor at steady state, $P = 2235$ psi (normal operating pressure). All pressure alarms are CLEAR.

**Step 1: Operator toggles heaters on.** Pressure begins rising at $\dot{P}_{heater} \approx 0.833$ psi/s (Chapter 14).

**Step 2: Pressure reaches 2350 psi.** The HIGH PRESS alarm trips:

$$x = 2350 \geq S = 2350 \implies \text{CLEAR} \to \text{ACTIVE}$$

The operator sees a yellow "HIGH PRESS" warning appear.

**Step 3: Operator toggles spray on.** Pressure begins falling.

**Step 4: Pressure falls to 2340 psi.** Is the alarm still active?

$$S - D = 2350 - 20 = 2330$$

$$x = 2340 > 2330 \implies \text{alarm remains ACTIVE}$$

Yes -- 2340 psi is within the deadband (between 2330 and 2350). The alarm has not cleared yet, even though pressure is below the setpoint.

**Step 5: Operator acknowledges at 2340 psi.** The operator presses K:

$$\text{ACTIVE} \to \text{ACKNOWLEDGED}$$

The alarm indicator changes from flashing to steady. The condition is still present.

**Step 6: Pressure falls to 2329 psi.** Now we check the reset condition:

$$x = 2329 < S - D = 2330 \implies \text{ACKNOWLEDGED} \to \text{CLEAR}$$

The alarm clears. The pressure had to drop 21 psi below the 2350 setpoint (to 2329) before the alarm would clear. Without hysteresis, it would have cleared at 2349 psi -- just 1 psi of change -- making it vulnerable to chatter if pressure oscillated near 2350.

## 15.7 Physical Intuition

- **Think of hysteresis like a thermostat in your house.** A thermostat set to 70 degF does not turn the furnace on and off at exactly 70 degF. Instead, it has a deadband: the furnace turns on at 68 degF and off at 72 degF. This prevents the furnace from cycling every few seconds as the temperature fluctuates around 70 degF. The alarm hysteresis works identically -- the "trip" is the furnace turning on, and the "reset" is the furnace turning off, separated by a deadband.

- **The deadband width is a design choice balancing sensitivity against nuisance.** The simulator's deadband values are chosen to prevent chatter during normal power maneuvers (where parameters naturally oscillate slightly) while remaining sensitive to actual off-normal conditions. For example, the 2% power deadband means that power must drop from 107% to below 105% before the alarm clears -- a 2% swing that is large enough to filter out normal measurement noise but small enough to track genuine power excursions.

- **Alarm severity provides a layered defense.** The WARNING/ALARM two-tier structure gives operators time to respond. A WARNING says "something is trending toward a limit"; an ALARM says "you are at the limit, act now." This layered approach reduces the cognitive burden on operators during transients -- they can prioritize red (ALARM) indicators over yellow (WARNING) ones.

## 15.8 Code Traceability

| Concept | Class / Function | File |
|---|---|---|
| Alarm evaluation with hysteresis | `AlarmSystem.evaluate()` | `src/simlab/monitoring/alarms.py` |
| High/low alarm logic (inline) | `AlarmSystem.evaluate()` -- high/low branches | `src/simlab/monitoring/alarms.py` |
| Alarm definition dataclass | `AlarmDefinition` | `src/simlab/monitoring/alarms.py` |
| Alarm runtime state | `AlarmState` | `src/simlab/monitoring/alarms.py` |
| Default setpoints (11 alarms) | `DEFAULT_ALARMS` list | `src/simlab/monitoring/alarms.py` |
| Reactor state snapshot | `ReactorSnapshot` (NamedTuple) | `src/simlab/monitoring/alarms.py` |
| Operator acknowledge | `AlarmSystem.acknowledge_all()` | `src/simlab/monitoring/alarms.py` |
| Active alarm queries | `AlarmSystem.active_alarms()`, `active_count()` | `src/simlab/monitoring/alarms.py` |
| Feature toggle | `SimConfig.enable_alarms` | `src/simlab/config.py` |

---

*Previous: [Chapter 14: Pressurizer Model](14-pressurizer.md)*

*This is the final chapter in the theory manual.*

*SimLab v2.0 Theory Manual*
