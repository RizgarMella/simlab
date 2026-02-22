# Chapter 1: Installation and Quick Start

This chapter gets SimLab running on your system and walks you through your first two minutes with the reactor. By the end, you will have seen neutron counts climbing, gauges responding to your input, and the reactor approaching criticality.

## Prerequisites

- **Python 3.10 or later** -- SimLab uses modern Python features (`from __future__ import annotations`, dataclasses, type hints)
- **Terminal emulator with ANSI color support** -- Any modern terminal works (Windows Terminal, iTerm2, GNOME Terminal, etc.)
- **Minimum terminal size: 80 columns x 24 rows** -- SimLab will display an error and exit if the terminal is too small
- **`windows-curses` package** (Windows only) -- The standard `curses` module ships with Python on macOS and Linux but must be installed separately on Windows

## Installation

SimLab is pure Python with zero external dependencies beyond the standard library. No `pip install`, `setup.py`, or `requirements.txt` is needed for the simulator itself.

### Step 1: Clone the Repository

```
git clone <repository-url>
cd simlab
```

### Step 2: Install windows-curses (Windows Only)

On Windows, Python does not include the `curses` module. Install the binding:

```
pip install windows-curses
```

On macOS and Linux, skip this step -- `curses` is built into the Python standard library.

### Step 3: Verify

There are no other dependencies to install. You are ready to run.

## Quick Start Walkthrough

This walkthrough takes about two minutes and gets you from a cold reactor to seeing power gauges respond.

### Launch the Simulator

```
python -m simlab
```

This starts **sandbox mode**: a cold reactor at shutdown with all controls available and no mission objectives. You have complete freedom to experiment.

The terminal fills with the reactor control display. You will see:

- **SIMLAB REACTOR CONTROL** title at the top with a simulation clock
- **REACTOR POWER** gauge showing near-zero power (the reactor is shut down)
- **TEMPERATURES** showing cold standby values (~280 C)
- **CONTROL RODS** showing both groups fully inserted (0/228 steps)
- **THROTTLE** at 0% (closed -- you must open it manually)
- **EVENT LOG** showing "SIMLAB REACTOR CONTROL ONLINE"

### Raise Control Rods

Press **W** to begin withdrawing Rod Group 1. Each press (or key hold) raises the rods by one step, rate-limited to 72 steps per minute. Watch the SOURCE RANGE detector -- the neutron count (CPS) will climb as you add reactivity.

### Use Go-Critical Automation

Instead of manually withdrawing rods, press **G** to activate the go-critical automation. The header will show `[AUTO: GO CRITICAL]` and the automation will:

1. Withdraw Rod Group 1 in adaptive bursts (15 steps, then 5, then 1 as it gets close)
2. Pause 3 sim-seconds between bursts to monitor the neutron response
3. Declare criticality when reactivity is near zero and the neutron population is rising

The event log will show "AUTO: CRITICALITY ACHIEVED" when done.

### Open the Steam Throttle

Once the reactor is critical and power is rising, press **R** to open the steam throttle. Each press increases heat removal by 5% (from 0% to 100% in 20 presses). The throttle controls how much heat the steam generator removes from the primary coolant loop.

Without the throttle open, temperatures will rise unchecked. With the throttle open, the reactor reaches a thermal equilibrium where fission heat production balances steam heat removal.

### Speed Up Time

Press **T** to cycle the time warp factor:

- **1x** -- real-time simulation (default)
- **10x** -- ten times faster
- **100x** -- one hundred times faster

At 100x, one real second equals 100 simulated seconds. This is useful for watching long transients like xenon buildup or cooldown after a SCRAM.

### Quit

Press **Q** to exit the simulator.

## Command-Line Options

SimLab supports three invocation modes:

### Sandbox Mode (Default)

```
python -m simlab
```

Starts at cold shutdown with all controls available. No objectives, no win/lose conditions. The throttle starts closed at 0% -- you must open it manually with the **R** key.

### Scenario Mode

```
python -m simlab --scenario N
```

Where `N` is a scenario number (1, 2, or 3):

| Scenario | Name | Starting Conditions |
|----------|------|-------------------|
| 1 | Startup to Power | Cold shutdown, throttle closed |
| 2 | Xenon Transient | 100% power, equilibrium xenon |
| 3 | Emergency Shutdown | 100% power, throttle open |

Each scenario has a specific objective displayed in the header. Success and failure conditions are checked every frame. See [Chapter 4: Operating Modes](04-modes.md) for details.

If you provide an invalid scenario number, the simulator prints the available scenarios and exits.

### Physics Test Harness

```
python -m simlab --test
```

Runs automated physics validation scenarios with assertions. This exercises the neutronics, thermal-hydraulics, control rods, xenon transients, decay heat, and detector models without launching the terminal interface. Useful for verifying the physics engine after making changes.

## Platform Notes

| Platform | curses Module | Notes |
|----------|--------------|-------|
| **Windows** | `pip install windows-curses` | Requires Windows Terminal or another ANSI-capable terminal. The legacy `cmd.exe` may have limited color support. |
| **macOS** | Built-in | Works out of the box in Terminal.app or iTerm2. |
| **Linux** | Built-in | Works out of the box in any modern terminal emulator. |

All platforms require a terminal at least **80 columns wide and 24 rows tall**. If the terminal is too small, SimLab displays an error message and exits:

```
Error: Terminal too small: 60x20 (minimum 80x24)
Please resize your terminal to at least 80x24 and try again.
```

Resize your terminal and try again.

## Navigation

- **Previous:** [User Manual Index](README.md)
- **Next:** [Chapter 2: Keyboard Controls Reference](02-controls.md)

---

*SimLab User Manual -- Chapter 1: Installation and Quick Start*
