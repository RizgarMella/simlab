# SimLab — Command-Line PWR Simulator

A retro 1970s-mainframe-style Pressurized Water Reactor simulator, controlled entirely from the command line.

## What Is This?

SimLab is a Python-based nuclear reactor simulator that models the essential physics of a PWR (Pressurized Water Reactor). You operate the reactor from a terminal interface styled after 1970s mainframe consoles — uppercase text, live ASCII bar gauges, and keyboard controls.

The physics are simplified but grounded: point kinetics for neutronics, lumped-parameter thermal-hydraulics, and a "magic xenon" system that compresses real-world timescales so you can experience xenon poisoning transients in minutes instead of hours.

## Features (In Development)

- **Neutronics**: Point kinetics with delayed neutrons, reactivity feedback, neutron source
- **Xenon Poisoning**: I-135/Xe-135 chain with adjustable time scaler ("magic xenon")
- **Thermal-Hydraulics**: Fuel temp, hot leg, cold leg, average coolant temperature
- **Steam Generator**: Primary-to-secondary heat transfer with operator-controlled throttle
- **Decay Heat**: Simplified ANS-standard decay heat after shutdown
- **Control Rods**: Two groups — Group 1 for startup/shutdown, Group 2 for partial control
- **Neutron Detectors**: Source range, intermediate range, power range instruments
- **Automated Scripts**: "Go critical" procedure that gently withdraws rods
- **Time Warp**: Real-time simulation with 10x/100x acceleration
- **Scenarios**: Startup, xenon transient handling, emergency shutdown missions

## Controls

| Key | Action |
|-----|--------|
| `W` / `S` | Raise / Lower Rod Group 1 |
| `E` / `D` | Raise / Lower Rod Group 2 |
| `O` / `L` | Open / Close Steam Throttle |
| `T` | Cycle time warp (1x → 10x → 100x) |
| `A` | Run automated script |
| `Q` | Quit |

*(Controls are preliminary and may change during development)*

## Requirements

- Python 3.10+
- Terminal emulator with ANSI support

## Project Status

This project is being incrementally developed. See `.planning/` for detailed specs, requirements, and roadmap.

## Architecture

```
simlab/
  core/           # Physics engine
    neutronics.py  # Point kinetics, delayed neutrons
    xenon.py       # I-135/Xe-135 with magic time scaler
    thermal.py     # Fuel/coolant heat transfer
    steam.py       # Steam generator and throttle
    decay_heat.py  # Post-shutdown decay heat
    rods.py        # Control rod groups and worth
  display/         # Terminal UI
    gauges.py      # ASCII bar gauges
    layout.py      # Screen layout
  sim/             # Simulation loop
    reactor.py     # Main reactor state machine
    scenarios.py   # Predefined missions
    scripts.py     # Automated procedures
  main.py          # Entry point
```

*(Architecture is preliminary and will evolve during development)*
