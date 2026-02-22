# Chapter 5: Neutron Detector Ranges

## Overview

A nuclear reactor's neutron flux spans more than 10 decades -- from a few neutrons per second at startup to roughly $10^{14}$ neutrons per cm$^2$ per second at full power. No single detector technology can cover this entire range with acceptable accuracy and linearity. Real power plants (and this simulator) therefore use **three overlapping detector systems**, each optimized for a different portion of the flux spectrum.

In the simulator, neutron population $n$ is normalized so that $n = 1.0$ corresponds to 100% rated power. All detector readings are stateless mapping functions of $n$ -- the detectors carry no ODE state and simply measure the current neutron flux level.

## 5.1 Source Range (SR)

**Detector type:** BF$_3$ proportional counters in pulse counting mode.

**Physical basis:** At very low flux levels, individual neutron interactions with the boron-10 in the detector gas produce discrete electrical pulses. Each neutron capture reaction ($^{10}\text{B} + n \to ^{7}\text{Li} + \alpha$) generates a measurable charge pulse. The counting electronics tally these pulses per unit time.

**Operating range:** $\sim 1 \times 10^{-8}$ to $\sim 5 \times 10^{-4}$ fractional power (approximately 6 decades).

**Output:** Counts per second (CPS), linearly proportional to neutron population:

$$
\text{CPS} = n \cdot \frac{\text{sr\_cps\_at\_upper}}{\text{sr\_upper}}
$$

The reading is clamped to $[0,\; \text{sr\_cps\_at\_upper}]$.

**Default parameters:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `sr_lower` | $1 \times 10^{-8}$ | Fractional power where SR starts reading |
| `sr_upper` | $5 \times 10^{-4}$ | Fractional power where SR saturates |
| `sr_cps_at_upper` | $5 \times 10^{5}$ | CPS at the SR upper limit |

At $n = 1 \times 10^{-8}$ (deep startup), the source range reads $\sim 0.01$ CPS. At $n = 5 \times 10^{-4}$ (upper boundary), the reading reaches $5 \times 10^{5}$ CPS.

**Why pulse counting?** At low flux, the time between individual neutron events is long enough to distinguish each pulse. As flux increases, pulses begin to overlap (pulse pileup), and the counting electronics saturate. This is why source range has an upper limit and must hand off to the intermediate range.

## 5.2 Intermediate Range (IR)

**Detector type:** Compensated ion chambers in logarithmic current mode.

**Physical basis:** At intermediate flux levels, the neutron interaction rate is too high for individual pulse counting. Instead, the detector produces a continuous ionization current proportional to the flux. A "compensation" electrode subtracts the gamma-ray contribution to the current, isolating the neutron signal. The electronics measure the logarithm (base-10) of this current, giving a reading in decades of flux.

**Operating range:** $\sim 1 \times 10^{-5}$ to $\sim 0.5$ fractional power (approximately 8 decades).

**Output:** Decades of flux (log$_{10}$ of normalized neutron population):

$$
\text{decades} = \log_{10}(n)
$$

The reading is clamped to $[\log_{10}(\text{ir\_lower}),\; \log_{10}(\text{ir\_upper})]$.

**Default parameters:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `ir_lower` | $1 \times 10^{-5}$ | Fractional power where IR starts reading |
| `ir_upper` | $0.5$ | Fractional power at IR upper limit |

At $n = 1 \times 10^{-5}$, the intermediate range reads $-5.0$ decades. At $n = 0.5$, it reads $\approx -0.301$ decades.

**Why logarithmic?** The intermediate range covers 8 decades of flux. A linear readout would be useless -- a full-scale reading at $n = 0.5$ would show $n = 1 \times 10^{-5}$ as exactly zero. The logarithmic display compresses the entire range into a manageable scale, allowing operators to monitor approach to criticality and the reactor period.

**Gamma compensation:** Without compensation, the gamma radiation from fission products (especially after a shutdown) would produce a current indistinguishable from the neutron signal. The compensation voltage biases a second electrode to subtract the gamma current, leaving only the neutron-induced component.

## 5.3 Power Range (PR)

**Detector type:** Uncompensated ion chambers in linear current mode.

**Physical basis:** At high flux levels (above about 1% of rated power), the neutron flux so dominates the gamma flux that gamma compensation is unnecessary. The detector simply measures total ionization current, which is linearly proportional to the neutron flux.

**Operating range:** $\sim 0.01$ to $\sim 1.2$ fractional power (linear scale).

**Output:** Percent of rated power:

$$
\text{percent} = n \times 100
$$

The reading is clamped to $[0,\; \text{pr\_upper} \times 100]$.

**Default parameters:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `pr_lower` | $0.01$ | Fractional power (1%) where PR starts reading |
| `pr_upper` | $1.2$ | Fractional power (120%) upper range |

At $n = 0.01$ (1% power), the power range reads 1%. At $n = 1.0$ (full power), it reads 100%. The range extends to 120% to capture transient overshoots.

**Why uncompensated?** At high power, the neutron-induced current is thousands of times larger than the gamma current. Compensation would add complexity and noise for negligible improvement. The simplicity of uncompensated chambers also improves reliability in the safety-critical power range.

## 5.4 Overlap Bands and Continuous Coverage

The three detector ranges overlap deliberately to ensure no "blind spots" exist during power ascension or descent:

```
Fractional Power (n):
  1e-8    1e-5   5e-4  0.01    0.5    1.0   1.2
   |        |      |    |       |      |      |
   |<--- Source Range (SR) --->|
   |        |      |    |       |
            |<---------- Intermediate Range (IR) ---------->|
            |      |    |       |      |
                        |<------- Power Range (PR) ------->|
                        |       |
   |--------|------|----+-------+------+------+
   SR only  | SR+IR| IR | IR+PR |  PR  |  PR  |
            |overlap|only|overlap| only |      |

Decade scale:
   -8   -5  -3.3   -2   -0.3    0    0.08
```

**SR/IR overlap:** $1 \times 10^{-5}$ to $5 \times 10^{-4}$ (approximately 1.7 decades). Both source range and intermediate range provide readings simultaneously, allowing operators to cross-check and verify the transition.

**IR/PR overlap:** $0.01$ to $0.5$ (approximately 1.7 decades). Both intermediate range and power range provide readings simultaneously, again enabling cross-verification during the transition from logarithmic to linear instrumentation.

**No coverage gaps:** At every power level from $n = 1 \times 10^{-8}$ to $n = 1.2$, at least one detector range is active.

## 5.5 Transition Logic

The function `active_detector_ranges()` returns which detector ranges are providing valid readings at the current power level. The rules are:

| Condition | Range Active |
|-----------|-------------|
| $n \leq \text{sr\_upper}$ | SOURCE |
| $\text{ir\_lower} \leq n \leq \text{ir\_upper}$ | INTERMEDIATE |
| $n \geq \text{pr\_lower}$ | POWER |

Multiple ranges can be active simultaneously in the overlap bands. For example, at $n = 1 \times 10^{-4}$, both SOURCE and INTERMEDIATE are active. At $n = 0.05$, both INTERMEDIATE and POWER are active.

**Operational significance:** During a reactor startup, an operator watches the source range counting rate increase as control rods are withdrawn. As the count rate approaches the SR upper limit, they verify that the intermediate range is reading consistently. They then shift attention to the IR display. The same cross-check happens at the IR/PR transition. This overlapping handoff is a fundamental nuclear safety practice.

## 5.6 Code Traceability

Each detector function maps to a pure function in `src/simlab/physics/instruments.py`:

| Equation / Concept | Function | Description |
|----|----------|-------------|
| $\text{CPS} = n \cdot (\text{sr\_cps\_at\_upper} / \text{sr\_upper})$ | `source_range_reading(n, params)` | Source range CPS output |
| $\text{decades} = \log_{10}(n)$ | `intermediate_range_reading(n, params)` | Intermediate range decades output |
| $\text{percent} = n \times 100$ | `power_range_reading(n, params)` | Power range percent output |
| Overlap band logic | `active_detector_ranges(n, params)` | Returns list of active range names |

All detector parameters (`sr_upper`, `ir_lower`, `pr_lower`, etc.) are defined in `src/simlab/constants.py` and propagated through `ReactorParams` in `src/simlab/models/parameters.py`.

**Key design note:** These are stateless mapping functions. Unlike the xenon, decay heat, or point kinetics models, the detector system has no ODE state variables. Each call maps the current $n$ to an instrument reading with no memory of previous values. This reflects the physical reality that a neutron detector responds (essentially) instantaneously to the flux it is immersed in.
