# Chapter 3: Display Elements Reference

This chapter explains every element on the SimLab reactor control display. The terminal uses a retro 1970s mainframe aesthetic with uppercase headers, ASCII bar gauges, and color-coded status indicators. The minimum terminal size is **80 columns by 32 rows**.

The display is divided into **eight screen regions** stacked vertically from top to bottom. Each region shows a specific category of reactor information.

## Screen Layout Overview

```
+---------------------------------------------------------------+
|                    HEADER REGION (3 rows)                      |
|  Title, simulation clock, time warp, scenario/auto status      |
+---------------------------------------------------------------+
|                    REACTOR POWER REGION (4 rows)               |
|  Log-scale power gauge, active detector readout                |
+---------------------------------------------------------------+
|                    TEMPERATURES REGION (5 rows)                |
|  T_fuel, T_hot_leg, T_cold_leg bar gauges, T_ave, steam temp  |
+---------------------------------------------------------------+
|                    CONTROL RODS REGION (4 rows)                |
|  Group 1 and Group 2 position gauges with step counts          |
+---------------------------------------------------------------+
|                    SYSTEMS REGION (9 rows)                     |
|  Throttle, xenon worth, decay heat, boron PPM + worth,         |
|  samarium worth, pressurizer pressure, pressurizer level       |
+---------------------------------------------------------------+
|                    ALARMS REGION (4 rows)                      |
|  Active alarm annunciator panel (up to 3 alarms)               |
+---------------------------------------------------------------+
|                    EVENT LOG REGION (variable height)           |
|  Scrolling timestamped operator and system messages             |
+---------------------------------------------------------------+
|                    KEY LEGEND REGION (2 rows)                  |
|  Two-line key bindings reference strip                         |
+---------------------------------------------------------------+
```

## Header Region

The header occupies the top 3 rows of the display.

**Row 0: Title**

```
                    SIMLAB REACTOR CONTROL
```

The title is centered and displayed in bold cyan.

**Row 1: Clock and Time Warp**

```
                                          CLOCK: 00:15:42    WARP: 10X
```

- **CLOCK: HH:MM:SS** -- Simulation time (not wall-clock time). This is the elapsed time within the simulated reactor, which advances faster or slower depending on the time warp factor.
- **WARP: Nx** -- Current time warp multiplier (1X, 10X, or 100X). See [Chapter 2: Controls](02-controls.md) for how to change this.

**Row 2: Mode and Status**

In **scenario mode**, this row shows the scenario name, objective, and current status:

```
  SCENARIO: STARTUP TO POWER  |  ACHIEVE 50% POWER AND HOLD STABLE FOR 30 SEC  |  TARGET: 45-55% POWER
```

When an **automation script** is active, this row (or a suffix to the scenario line) shows the active automation:

```
  [AUTO: GO CRITICAL]
  [AUTO: POWER ASCENSION]
  [AUTO: LOAD FOLLOW]
```

In **sandbox mode** with no automation active, this row is blank.

## Reactor Power Region

The power region shows the current reactor power level and the active neutron detector reading.

**Power Gauge (Row 1)**

```
 POWER (LOG)  [#########.....................]    0.0512 %
```

- **Log-scale bar gauge** mapping power from 1e-8 (0.000001%) to approximately 126% on a logarithmic scale
- The logarithmic scale means each unit of bar length represents a factor of 10 in power, making both very low startup power and full operating power visible on the same gauge
- **Numeric readout** shows power as a percentage with 4 decimal places

**Power Color Coding:**

| Condition | Color | Meaning |
|-----------|-------|---------|
| Power <= 100% | Green | Normal operating range |
| Power > 100% | Yellow | Above rated power -- caution |
| Power > 105% | Red + Bold | Overpower condition -- take corrective action |

**Detector Readout (Row 2)**

Below the power gauge, the display shows the reading from whichever neutron detector is active at the current power level. Only one detector type is shown at a time (though detectors have overlapping ranges for smooth handoff):

- **SOURCE RANGE** -- Active at very low power (startup). Displays counts per second (CPS).
  ```
                  SOURCE RANGE         125.3 CPS
  ```

- **INTERMEDIATE RANGE** -- Active at intermediate power levels. Displays decades of current on a logarithmic scale.
  ```
                  INTERM RANGE         +2.45 DEC
  ```

- **POWER RANGE** -- Active at operating power levels. Displays power as a percentage.
  ```
                  POWER RANGE          51.23 %
  ```

The detector transitions happen automatically as power changes. During startup, you will see the display switch from SOURCE to INTERMEDIATE to POWER range as the reactor climbs through each range.

## Temperatures Region

The temperature region shows four temperature gauges and one numeric readout.

**T FUEL -- Fuel Centerline Temperature (Row 1)**

```
      T FUEL  [###########...................]   487.3 C
```

- Bar gauge range: 0 to 1200 degrees C
- **Warning (yellow):** T_fuel >= 800 C
- **Alarm (red + bold):** T_fuel >= 1000 C
- This is the hottest point in the reactor -- the center of the fuel pellet
- At cold shutdown, fuel temperature is near the cold standby value (~280 C)

**T HOT LEG -- Hot Leg Coolant Temperature (Row 2)**

```
   T HOT LEG  [##############..............]   312.5 C
```

- Bar gauge range: 0 to 400 degrees C
- Color: green (normal)
- Temperature of the primary coolant leaving the reactor core (hottest coolant in the primary loop)

**T COLD LEG -- Cold Leg Coolant Temperature (Row 3)**

```
  T COLD LEG  [############................]   289.1 C
```

- Bar gauge range: 0 to 400 degrees C
- Color: green (normal)
- Temperature of the primary coolant returning to the reactor core after passing through the steam generator (coolest coolant in the primary loop)

**T AVE and STEAM TEMP (Row 4)**

```
       T AVE    300.8 C                          STEAM TEMP    285.0 C
```

- **T AVE** -- Average of hot leg and cold leg temperatures. This is the key parameter for moderator temperature feedback. Changes in T_ave directly affect reactivity through the moderator temperature coefficient.
- **STEAM TEMP** -- Secondary (steam) side temperature. This is the heat sink temperature for the primary coolant loop. It remains constant in the current model.

## Control Rods Region

The control rods region shows the position of both rod groups.

**GROUP 1 -- Rod Group 1 Position (Row 1)**

```
     GROUP 1  [################............]  150/228
```

- Bar gauge shows rod position as a fraction of total travel
- **Numeric readout:** current step / total steps (e.g., 150/228)
- Step 0 = fully inserted (maximum negative reactivity)
- Step 228 = fully withdrawn (no rod reactivity contribution)
- Color: green (normal)

**GROUP 2 -- Rod Group 2 Position (Row 2)**

```
     GROUP 2  [##########..................]  100/228
```

Same format as Group 1.

**SCRAM Indicator**

When a SCRAM has been initiated, the rod gauges change dramatically:

```
     GROUP 1  [.............................]    0/228 SCRAM
     GROUP 2  [.............................]    0/228 SCRAM
```

- Gauge color switches to **reverse-video red** (red background with contrasting text)
- The suffix "SCRAM" appears after the step count
- This visual alarm persists until rods are manually withdrawn again

## Systems Region

The SYSTEMS region displays **9 rows** of operational parameters: throttle position, xenon worth, decay heat, boron concentration and reactivity, samarium reactivity, pressurizer pressure, and pressurizer level.

**SYSTEMS Header (Row 0)**

```
 SYSTEMS
```

**THROTTLE -- Steam Generator Heat Removal (Row 1)**

```
    THROTTLE  [###############.............]   75.0 %
```

- Bar gauge range: 0% to 100%
- Color: green (normal)
- Shows the current steam generator heat removal fraction
- 0% = no heat removal (throttle closed), 100% = maximum heat removal (throttle fully open)
- Controlled by the **R** (open) and **F** (close) keys in 5% increments

**XENON WORTH -- Xenon-135 Reactivity (Row 2)**

```
 XENON WORTH    -1523.4 PCM
```

- Numeric display showing the reactivity contribution of xenon-135 poison, in units of pcm (percent-milli, where 1 pcm = 0.00001 dk/k)
- Value is always negative (xenon absorbs neutrons, reducing reactivity)
- At equilibrium during full-power operation, xenon worth is typically around -2800 pcm

**Xenon Color Coding:**

| Condition | Color | Meaning |
|-----------|-------|---------|
| |Xe worth| < 2000 pcm | Green | Normal xenon levels |
| |Xe worth| >= 2000 pcm | Yellow | Significant xenon -- monitor during power changes |
| |Xe worth| >= 3000 pcm | Red + Bold | High xenon -- risk of xenon dead time (cannot restart) |

**DECAY HEAT -- Residual Heat After Shutdown (Row 3)**

```
  DECAY HEAT     6.52 %
```

- Numeric display showing decay heat as a percentage of rated power
- Decay heat is produced by radioactive decay of fission products and persists after shutdown
- At full power, decay heat is approximately 6-7% of rated power
- After SCRAM, decay heat decreases slowly over hours (roughly following ANS-5.1 standard curves)
- Even with the reactor shut down, decay heat keeps temperatures elevated -- this is why coolant circulation must continue after a trip

**BORON -- Boron Concentration and Reactivity (Row 4)**

```
       BORON     450 PPM       -4500 PCM
```

- Shows current boron concentration in parts per million (PPM) and reactivity contribution in pcm
- **Yellow highlight** when boron is actively changing (boration or dilution in progress)
- Green when boron is stable (no active change)
- Each ppm of boron contributes approximately -10 pcm of reactivity
- Only displays when the boron feature is enabled

**SAMARIUM -- Samarium-149 Reactivity (Row 5)**

```
    SAMARIUM      -700.0 PCM
```

- Numeric display showing the reactivity contribution of samarium-149 fission product
- Samarium-149 is a stable isotope (does not decay) that absorbs neutrons
- At equilibrium, samarium worth is approximately -700 pcm (independent of power level)
- After shutdown, samarium builds monotonically (unlike xenon which peaks then decays)
- Only displays when the samarium feature is enabled

**PRZR PRESS -- Pressurizer Pressure (Row 6)**

```
  PRZR PRESS  [##############..............]  2235 PSI    HTRS: OFF
```

- Bar gauge showing system pressure relative to the operating range
- Normal operating pressure: approximately 2235 psi
- The heater status indicator (`HTRS: ON` in yellow, `HTRS: OFF` in white) appears to the right of the gauge
- Pressure responds to average coolant temperature changes and heater/spray operation
- Only displays when the pressurizer feature is enabled

**PRZR LEVEL -- Pressurizer Level (Row 7)**

```
  PRZR LEVEL  [###########.................]   60.0 %     SPRAY: OFF
```

- Bar gauge showing pressurizer water level as a percentage
- Normal operating level: approximately 60%
- The spray status indicator (`SPRAY: ON` in yellow, `SPRAY: OFF` in white) appears to the right of the gauge
- Level responds to average coolant temperature changes (thermal expansion)
- Only displays when the pressurizer feature is enabled

## Alarms Region

The ALARMS region occupies **4 rows** and displays the alarm annunciator panel.

**ALARMS Header (Row 0)**

```
 ALARMS (2 ACTIVE)
```

The header shows "ALARMS" with the count of currently active alarms in parentheses. When no alarms are active, the count is omitted.

**Alarm Display (Rows 1-3)**

When alarms are active, up to 3 alarm entries are displayed:

```
   ! ALARM  HIGH POWER (107%)
   * WARN   PRESSURE HIGH
   +1 more
```

Each alarm entry shows:
- **Status character**: `!` for ACTIVE (unacknowledged), `*` for ACKNOWLEDGED (operator has pressed K)
- **Severity tag**: `ALARM` (red, critical threshold) or `WARN` (yellow, warning threshold)
- **Alarm name**: Description of the triggering condition

If more than 3 alarms are active, the third row shows an overflow indicator (e.g., `+2 more`).

**All Clear State**

When no alarms are active or acknowledged:

```
 ALARMS
   ALL CLEAR
```

**Disabled State**

When the alarm feature is disabled (v1 mode or `--no-alarms`):

```
 ALARMS
   DISABLED
```

**Alarm Color Coding:**

| Severity | Color | Meaning |
|----------|-------|---------|
| WARNING | Yellow | Parameter approaching operational limit |
| ALARM | Red + Bold | Parameter at or beyond safety threshold |

Alarms clear automatically when the triggering condition resolves. A hysteresis deadband prevents alarms from chattering on and off when a value is near the threshold.

## Event Log Region

The event log occupies the variable-height space between the Alarms region and the Key Legend.

```
EVENT LOG
  [00:00:00] SIMLAB REACTOR CONTROL ONLINE
  [00:00:12] ROD 1 RAISING  step 15
  [00:00:15] AUTO: GO CRITICAL INITIATED
  [00:01:42] AUTO: CRITICALITY ACHIEVED
  [00:02:10] THROTTLE OPEN  50%
  [00:03:05] TIME WARP 10X
  [00:05:30] ALARM: HIGH POWER (107%)
  [00:05:35] ALARMS ACKNOWLEDGED (1)
```

- **Scrolling timestamped messages** with the most recent at the bottom
- Timestamps use simulation time in `[HH:MM:SS]` format
- The log shows:
  - Operator actions (rod movements, throttle changes, boron changes, heater/spray toggles, SCRAM)
  - Automation events (go-critical, power ascension, load follow start/abort/complete)
  - Alarm events (alarm triggered, alarm cleared, alarms acknowledged)
  - Time warp changes
  - Scenario events (mission complete, mission failed, performance scores)
  - Save/load events (state saved, state loaded)
  - System messages (startup banner)
- The event log **expands vertically** to fill all available terminal space -- taller terminals show more history
- Messages scroll off the top as new messages arrive

## Key Legend Region

The bottom of the display shows a **two-line** reference strip of all key bindings:

```
 [W/S]ROD1 [E/D]ROD2 [R/F]THROT [A/Z]BORON [T]WARP [G]AUTO [SPC]SCRAM
 [H]HTRS [J]SPRAY [K]ACK [P]ASCEND [L]FOLLOW [F5]SAVE        [Q]QUIT
```

This is always visible as a quick reference so you do not need to memorize the controls. The first row covers primary reactor controls and the second row covers v2 system controls.

## Color Coding Summary

SimLab uses a consistent color scheme across all display elements:

| Color | Attribute | Meaning |
|-------|-----------|---------|
| **Green** | Normal | Value within normal operating range |
| **Yellow** | Warning | Approaching an operational limit, or active boron change, or heater/spray active |
| **Red** | Alarm | At or beyond an operational limit |
| **Red + Bold** | Critical | Requires immediate attention (overpower, high fuel temp, alarm severity) |
| **Red + Reverse** | SCRAM | Rod group has been scrammed (reverse video) |
| **Cyan** | Header | Section titles and header text |
| **White** | Default | General text, labels, and event log entries |

## Navigation

- **Previous:** [Chapter 2: Keyboard Controls Reference](02-controls.md)
- **Next:** [Chapter 4: Operating Modes](04-modes.md)

---

*SimLab User Manual -- Chapter 3: Display Elements Reference*
