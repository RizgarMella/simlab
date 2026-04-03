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
src/simlab/
  __main__.py          # Module entry: python -m simlab
  main.py              # CLI parsing and entry point
  constants.py         # Nuclear constants (Keepin 6-group, xenon, decay heat, etc.)
  config.py            # SimConfig feature toggle dataclass (v1/v2 modes)
  persistence.py       # Save/load reactor state to JSON

  models/              # Data layer
    parameters.py      #   ReactorParams dataclass (50+ fields)
    reactor_state.py   #   ReactorState (17-element ODE state vector)

  physics/             # Pure-function physics modules
    neutronics.py      #   Point kinetics (dn/dt, delayed neutron precursors)
    reactivity.py      #   Reactivity summation (rods + feedback + poisons)
    control_rods.py    #   Rod worth curves, SCRAM logic
    thermal.py         #   3-node thermal-hydraulics (fuel, hot leg, cold leg)
    steam_generator.py #   Primary-to-secondary heat transfer
    xenon.py           #   I-135 / Xe-135 dynamics with magic time scaler
    samarium.py        #   Pm-149 / Sm-149 fission product dynamics
    pressurizer.py     #   Pressurizer pressure and level
    decay_heat.py      #   3-group ANS-standard decay heat
    instruments.py     #   Neutron detector range readings

  engine/              # ODE solver and simulation loop
    integrator.py      #   RK4 single-step solver
    simulation.py      #   Coupled ODE system, Simulator class

  terminal/            # Curses terminal interface
    app.py             #   Main loop (~10 FPS), mode dispatch
    display.py         #   Screen layout manager (8 regions)
    gauges.py          #   ASCII bar gauge drawing
    input_handler.py   #   Keyboard mapping and command dispatch
    event_log.py       #   Circular buffer event log

  monitoring/          # Alarm and annunciator system
    alarms.py          #   Hysteresis-based alarm evaluation

  automation/          # Automated operating procedures
    manager.py         #   AutomationManager with mutual exclusion
    go_critical.py     #   Go-critical state machine
    power_ascension.py #   Power ascension ramp
    load_follow.py     #   Load-following tracker

  scenarios/           # Training missions and scoring
    base.py            #   ScenarioDefinition base class
    scoring.py         #   ScenarioScorer, ScoreReport
    startup_to_power.py
    xenon_transient.py
    emergency_shutdown.py
```

For detailed architecture documentation, see [docs/developer/01-architecture.md](docs/developer/01-architecture.md).
